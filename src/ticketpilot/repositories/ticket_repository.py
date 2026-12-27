
#Imports
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, select
from ticketpilot.core.constants import TicketGroupBy
from ticketpilot.schemas.ticket import TicketFilter
from ticketpilot.models import Ticket


def get_by_external_id(db: Session, tenant_id: UUID, external_id: str) -> Ticket | None:
    stmt = select(Ticket).where(
        Ticket.tenant_id == tenant_id,
        Ticket.external_id == external_id,
    )
    return db.scalar(stmt)


def add(db: Session, ticket: Ticket) -> Ticket:
    db.add(ticket)
    db.flush()
    return ticket


# Finds one ticket belonging to a tenant
def get_by_id(db: Session, tenant_id: UUID, ticket_id: UUID) -> Ticket | None:
    stmt = select(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.id == ticket_id)
    return db.scalar(stmt)





# Builds the WHERE conditions, always limited to one tenant
def _conditions(tenant_id: UUID, f: TicketFilter) -> list:
    conditions = [Ticket.tenant_id == tenant_id]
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


# Returns one page of matching tickets and the total count
def list_by_tenant(db: Session, tenant_id: UUID, f: TicketFilter, limit: int, offset: int):
    where = _conditions(tenant_id, f)
    total = db.scalar(select(func.count()).select_from(Ticket).where(*where))
    stmt = (
        select(Ticket)
        .where(*where)
        .order_by(Ticket.created_at.desc(), Ticket.id)
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt)), total


# Counts matching tickets per group
def count_by_group(db: Session, tenant_id: UUID, f: TicketFilter, group_by: TicketGroupBy):
    columns = {
        TicketGroupBy.STATUS: Ticket.status,
        TicketGroupBy.CREATOR: Ticket.created_by_id,
        TicketGroupBy.DAY: func.date(Ticket.created_at),
    }
    column = columns[group_by]
    stmt = select(column, func.count()).where(*_conditions(tenant_id, f)).group_by(column)
    return db.execute(stmt).all()



# Finds the closest tickets; can be limited to resolved ones
def find_similar(db: Session, ticket: Ticket, limit: int, resolved_only: bool = False):
    distance = Ticket.embedding.cosine_distance(ticket.embedding)
    conditions = [
        Ticket.tenant_id == ticket.tenant_id,
        Ticket.id != ticket.id,
        Ticket.embedding.is_not(None),
    ]
    if resolved_only:
        conditions.append(Ticket.resolution.is_not(None))
    stmt = select(Ticket, distance).where(*conditions).order_by(distance).limit(limit)
    return db.execute(stmt).all()