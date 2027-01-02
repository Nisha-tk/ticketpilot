# Ticket use cases
import logging
from uuid import UUID, uuid4

from kombu.exceptions import OperationalError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ticketpilot import tasks
from ticketpilot.core.constants import (
    FINISHED_STATUSES, ErrorCode, Role, Suggestion, TicketGroupBy, TicketStatus,
)
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Ticket, User
from ticketpilot.repositories import ticket_repository, user_repository
from ticketpilot.repositories.ticket_repository import Scope
from ticketpilot.schemas.ticket import TicketCreate, TicketFilter
from ticketpilot.services import access, assignment_service

logger = logging.getLogger(__name__)


# Is this external ID already used?
def _exists(db: Session, tenant_id: UUID, external_id: str | None) -> bool:
    if external_id is None:
        return False
    return ticket_repository.get_by_external_id(db, tenant_id, external_id) is not None


# Creates a ticket and queues its embedding
def create_ticket(db: Session, user: User, data: TicketCreate) -> Ticket:
    if _exists(db, user.tenant_id, data.external_id):
        raise AppError(ErrorCode.TICKET_EXISTS, external_id=data.external_id)

    ticket = Ticket(id=uuid4(), tenant_id=user.tenant_id, created_by_id=user.id,
                    status=TicketStatus.OPEN, **data.model_dump())
    try:
        ticket_repository.add(db, ticket)
        db.commit()
    except IntegrityError:
        db.rollback()
        if _exists(db, user.tenant_id, data.external_id):
            raise AppError(ErrorCode.TICKET_EXISTS, external_id=data.external_id)
        raise

    db.refresh(ticket)
    try:
        tasks.embed_ticket.delay(str(ticket.id))
    except OperationalError:
        logger.exception("Could not queue embedding for ticket %s", ticket.id)
    return ticket


# One visible ticket
def get_ticket(db: Session, user: User, ticket_id: UUID) -> Ticket:
    return access.visible_ticket(db, user, ticket_id)


# The role's limits, narrowed to the caller's own tickets when asked
def _scope(user: User, f: TicketFilter) -> Scope:
    allowed = access.scope_for(user)  # always checked, so roles without access are refused
    # Only an admin may pick whose work to look at
    if f.assigned_to and user.role != Role.ADMIN:
        raise AppError(ErrorCode.FORBIDDEN)
    return Scope(created_by_id=user.id) if f.mine else allowed


# Filtered page of visible tickets
def list_tickets(db: Session, user: User, f: TicketFilter, limit: int, offset: int):
    items, total = ticket_repository.list_by_tenant(
        db, user.tenant_id, f, limit, offset, _scope(user, f))
    return {"items": items, "total": total, "limit": limit, "offset": offset}


# Counts of visible tickets per group
def group_tickets(db: Session, user: User, f: TicketFilter, group_by: TicketGroupBy):
    rows = ticket_repository.count_by_group(
        db, user.tenant_id, f, group_by, _scope(user, f))
    return [{"key": None if k is None else str(k), "count": c} for k, c in rows]


# Organisation totals and per-agent numbers (the API allows admins only)
def summarize_tickets(db: Session, user: User):
    by_status = dict.fromkeys(TicketStatus, 0)  # a status with no tickets shows 0
    solved_by_ai = 0
    for status, count, by_ai in ticket_repository.count_by_status(db, user.tenant_id):
        by_status[status] = count
        solved_by_ai += by_ai
    return {"total": sum(by_status.values()), "by_status": by_status,
            "solved_by_ai": solved_by_ai,
            "agents": user_repository.count_agent_tickets(db, user.tenant_id)}


# Close matches only
def find_similar_tickets(db: Session, user: User, ticket_id: UUID, limit: int):
    ticket = access.visible_ticket(db, user, ticket_id)
    if ticket.embedding is None:
        return []
    rows = ticket_repository.find_similar(db, ticket, limit)
    return [{"ticket": t, "score": round(1 - d, 3)}
            for t, d in rows if 1 - d >= Suggestion.MIN_SCORE]


# "Not solved": send to support
def escalate_ticket(db: Session, user: User, ticket_id: UUID) -> Ticket:
    return assignment_service.escalate(db, access.visible_ticket(db, user, ticket_id))


# Admin changes the agent
def reassign_ticket(db: Session, user: User, ticket_id: UUID, agent_id: UUID) -> Ticket:
    ticket = access.visible_ticket(db, user, ticket_id)
    return assignment_service.reassign(db, ticket, agent_id)


# Records the fix, once
def resolve_ticket(db: Session, user: User, ticket_id: UUID, resolution: str) -> Ticket:
    ticket = access.visible_ticket(db, user, ticket_id)
    access.require_handler(user, ticket)
    # A finished ticket keeps the fix it already has
    if ticket.status in FINISHED_STATUSES:
        raise AppError(ErrorCode.TICKET_CLOSED)
    ticket_repository.resolve(db, ticket, resolution)
    db.commit()
    db.refresh(ticket)
    return ticket

# "This solved it": the raiser accepts the saved AI answer as the fix
def confirm_fix(db: Session, user: User, ticket_id: UUID) -> Ticket:
    ticket = access.visible_ticket(db, user, ticket_id)
    if user.id != ticket.created_by_id:
        raise AppError(ErrorCode.FORBIDDEN)
    if ticket.status in FINISHED_STATUSES:
        raise AppError(ErrorCode.TICKET_CLOSED)
    if ticket.ai_answer is None:
        raise AppError(ErrorCode.NO_AI_ANSWER)
    # Someone may have finished it since the checks above
    if not ticket_repository.confirm_ai_answer(db, ticket):
        raise AppError(ErrorCode.TICKET_CLOSED)
    db.commit()
    db.refresh(ticket)
    return ticket
