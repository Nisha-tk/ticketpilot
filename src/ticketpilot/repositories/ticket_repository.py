# Ticket queries only: no business rules and no commits
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import and_, func, not_, or_, select, update
from sqlalchemy.orm import Session

from ticketpilot.core.constants import FINISHED_STATUSES, TicketGroupBy, TicketStatus
from ticketpilot.models import Ticket
from ticketpilot.schemas.ticket import TicketFilter


# Limits which tickets a query may return; empty means all in the tenant.
# With both ids set, a ticket matching either one is returned
@dataclass(frozen=True)
class Scope:
    created_by_id: UUID | None = None   # set for a user and an agent
    assigned_to_id: UUID | None = None  # set for an agent


# Turns a scope into WHERE conditions
def _scope_conditions(scope: Scope) -> list:
    conditions = []
    if scope.created_by_id:
        conditions.append(Ticket.created_by_id == scope.created_by_id)
    if scope.assigned_to_id:
        conditions.append(Ticket.assigned_to_id == scope.assigned_to_id)
    # One grouped OR, so it can never widen past the tenant condition
    return [or_(*conditions)] if conditions else []


# Tenant, scope and filter conditions shared by list and stats
def _conditions(tenant_id: UUID, f: TicketFilter, scope: Scope) -> list:
    conditions = [Ticket.tenant_id == tenant_id, *_scope_conditions(scope)]
    if f.assigned_to:
        conditions.append(Ticket.assigned_to_id == f.assigned_to)
    if f.status:
        conditions.append(Ticket.status == f.status)
    if f.search:
        conditions.append(or_(
            Ticket.title.icontains(f.search, autoescape=True),
            Ticket.description.icontains(f.search, autoescape=True),
        ))
    if f.created_from:
        conditions.append(Ticket.created_at >= f.created_from)
    if f.created_to:
        conditions.append(Ticket.created_at <= f.created_to)
    return conditions


# One ticket, only if it is inside the scope
def get_by_id(db: Session, tenant_id: UUID, ticket_id: UUID,
              scope: Scope = Scope()) -> Ticket | None:
    stmt = select(Ticket).where(
        Ticket.tenant_id == tenant_id, Ticket.id == ticket_id, *_scope_conditions(scope))
    return db.scalar(stmt)


# Used to detect duplicates
def get_by_external_id(db: Session, tenant_id: UUID, external_id: str) -> Ticket | None:
    stmt = select(Ticket).where(
        Ticket.tenant_id == tenant_id, Ticket.external_id == external_id)
    return db.scalar(stmt)


# One page of tickets and the total count
def list_by_tenant(db: Session, tenant_id: UUID, f: TicketFilter,
                   limit: int, offset: int, scope: Scope = Scope()):
    where = _conditions(tenant_id, f, scope)
    total = db.scalar(select(func.count()).select_from(Ticket).where(*where))
    order = [Ticket.created_at.desc(), Ticket.id]
    if f.assigned_to:  # one agent's work: unfinished first (False sorts before True)
        order.insert(0, Ticket.status.in_(FINISHED_STATUSES))
    stmt = (select(Ticket).where(*where)
            .order_by(*order)
            .limit(limit).offset(offset))
    return list(db.scalars(stmt)), total


# Ticket counts per group
def count_by_group(db: Session, tenant_id: UUID, f: TicketFilter,
                   group_by: TicketGroupBy, scope: Scope = Scope()):
    column = {
        TicketGroupBy.STATUS: Ticket.status,
        TicketGroupBy.CREATOR: Ticket.created_by_id,
        TicketGroupBy.DAY: func.date(Ticket.created_at),
    }[group_by]
    stmt = (select(column, func.count())
            .where(*_conditions(tenant_id, f, scope)).group_by(column))
    return db.execute(stmt).all()


# Per status: all tickets, and how many of them the AI answer solved
def count_by_status(db: Session, tenant_id: UUID):
    stmt = (select(Ticket.status, func.count(), func.count().filter(Ticket.solved_by_ai))
            .where(Ticket.tenant_id == tenant_id)
            .group_by(Ticket.status))
    return db.execute(stmt).all()


# Closest tickets by meaning; can be limited to resolved ones
def find_similar(db: Session, ticket: Ticket, limit: int, resolved_only: bool = False):
    distance = Ticket.embedding.cosine_distance(ticket.embedding)
    conditions = [Ticket.tenant_id == ticket.tenant_id, Ticket.id != ticket.id,
                  Ticket.embedding.is_not(None)]
    if resolved_only:
        conditions.append(Ticket.resolution.is_not(None))
        # A confirmed AI fix built from one ticket's files stays with that ticket
        conditions.append(not_(and_(Ticket.solved_by_ai, Ticket.ai_answer_used_files)))
    stmt = select(Ticket, distance).where(*conditions).order_by(distance).limit(limit)
    return db.execute(stmt).all()


# Pool: escalated tickets with no agent, oldest first
def list_pool(db: Session, tenant_id: UUID) -> list[Ticket]:
    stmt = (select(Ticket).where(
        Ticket.tenant_id == tenant_id,
        Ticket.status == TicketStatus.ESCALATED,
        Ticket.assigned_to_id.is_(None),
    ).order_by(Ticket.created_at))
    return list(db.scalars(stmt))


# Inserts a ticket
def add(db: Session, ticket: Ticket) -> Ticket:
    db.add(ticket)
    db.flush()
    return ticket


# Puts a ticket in the pool
def escalate(db: Session, ticket: Ticket) -> None:
    ticket.status = TicketStatus.ESCALATED
    db.flush()


# Gives a ticket to an agent
def assign(db: Session, ticket: Ticket, agent_id: UUID) -> None:
    ticket.assigned_to_id = agent_id
    ticket.status = TicketStatus.IN_PROGRESS
    db.flush()


# Changes a ticket only while it is unfinished; False means nothing changed
def _update_unfinished(db: Session, ticket: Ticket, *conditions, **values) -> bool:
    stmt = (update(Ticket)
            .where(Ticket.tenant_id == ticket.tenant_id, Ticket.id == ticket.id,
                   Ticket.status.not_in(FINISHED_STATUSES), *conditions)
            .values(**values))
    return db.execute(stmt).rowcount == 1


# Keeps the AI answer the raiser saw; None clears it
def save_ai_answer(db: Session, ticket: Ticket, answer: str | None, used_files: bool) -> bool:
    return _update_unfinished(db, ticket, ai_answer=answer, ai_answer_used_files=used_files)


# Resolves with the saved AI answer; False if it is gone or the ticket is finished
def confirm_ai_answer(db: Session, ticket: Ticket) -> bool:
    return _update_unfinished(db, ticket, Ticket.ai_answer.is_not(None),
                              resolution=Ticket.ai_answer, status=TicketStatus.RESOLVED,
                              solved_by_ai=True)


# Records the fix
def resolve(db: Session, ticket: Ticket, resolution: str) -> None:
    ticket.resolution = resolution
    ticket.status = TicketStatus.RESOLVED
    db.flush()