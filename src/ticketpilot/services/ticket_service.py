from uuid import uuid4 , UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ticketpilot.services import embedding_service
import logging
from kombu.exceptions import OperationalError
from ticketpilot import tasks
from ticketpilot.core.constants import ErrorCode ,  TicketStatus , TicketGroupBy , Suggestion
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Tenant, Ticket
from ticketpilot.repositories import ticket_repository
from ticketpilot.schemas.ticket import TicketCreate , TicketFilter
logger = logging.getLogger(__name__)

def _exists(db: Session, data: TicketCreate) -> bool:
    if data.external_id is None:
        return False
    found = ticket_repository.get_by_external_id(db, data.tenant_id, data.external_id)
    return found is not None


def create_ticket(db: Session, data: TicketCreate) -> Ticket:
    if db.get(Tenant, data.tenant_id) is None:
        raise AppError(ErrorCode.TENANT_NOT_FOUND, tenant_id=data.tenant_id)
    if _exists(db, data):
        raise AppError(ErrorCode.TICKET_EXISTS, external_id=data.external_id)


    ticket = Ticket(id=uuid4(), status=TicketStatus.OPEN, **data.model_dump())

    try:
        ticket_repository.add(db, ticket)
        db.commit()
    except IntegrityError:
        db.rollback()
        if _exists(db, data):
            raise AppError(ErrorCode.TICKET_EXISTS, external_id=data.external_id)
        raise

    db.refresh(ticket)
    try:
        tasks.embed_ticket.delay(str(ticket.id))
    except OperationalError:
        logger.exception("Could not queue embedding for ticket %s", ticket.id)
    return ticket

# Returns one ticket or a 404
def get_ticket(db: Session, tenant_id: UUID, ticket_id: UUID) -> Ticket:
    ticket = ticket_repository.get_by_id(db, tenant_id, ticket_id)
    if ticket is None:
        raise AppError(ErrorCode.TICKET_NOT_FOUND, ticket_id=ticket_id)
    return ticket


# Returns a page of filtered tickets
def list_tickets(db: Session, tenant_id: UUID, f: TicketFilter, limit: int, offset: int):
    items, total = ticket_repository.list_by_tenant(db, tenant_id, f, limit, offset)
    return {"items": items, "total": total, "limit": limit, "offset": offset}


# Returns ticket counts per group
def group_tickets(db: Session, tenant_id: UUID, f: TicketFilter, group_by: TicketGroupBy):
    rows = ticket_repository.count_by_group(db, tenant_id, f, group_by)
    return [
        {"key": None if key is None else str(key), "count": count} 
        for key, count in rows
    ]

# Returns similar tickets with scores
def find_similar_tickets(db: Session, tenant_id: UUID, ticket_id: UUID, limit: int):
    # Raises 404 if the ticket is not found for this tenant
    ticket = get_ticket(db, tenant_id, ticket_id)
    if ticket.embedding is None:
        return []
    rows = ticket_repository.find_similar(db, ticket, limit)
    # Keep only matches that are close enough (score = 1 - cosine distance)
    return [
        {"ticket": t, "score": round(1 - d, 3)}
        for t, d in rows
        if 1 - d >= Suggestion.MIN_SCORE
    ]


# Saves the fix and marks the ticket resolved
def resolve_ticket(db: Session, tenant_id: UUID, ticket_id: UUID, resolution: str) -> Ticket:
    ticket = get_ticket(db, tenant_id, ticket_id)  # raises 404
    ticket.resolution = resolution
    ticket.status = TicketStatus.RESOLVED
    db.commit()
    db.refresh(ticket)
    return ticket