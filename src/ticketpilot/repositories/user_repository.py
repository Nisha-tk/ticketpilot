# User queries only
from uuid import UUID

from sqlalchemy import and_, func, not_, select
from sqlalchemy.orm import Session

from ticketpilot.core.constants import FINISHED_STATUSES, Role, TicketStatus
from ticketpilot.models import Ticket, User


# Finds a user by ID
def get_by_id(db: Session, user_id: UUID) -> User | None:
    return db.get(User, user_id)


# Finds a user by email
def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


# Agent of this tenant with the fewest tickets in progress, skipping one person
def find_least_busy_agent(db: Session, tenant_id: UUID,
                          skip_id: UUID | None = None) -> User | None:
    active = and_(Ticket.assigned_to_id == User.id,
                  Ticket.status == TicketStatus.IN_PROGRESS)
    stmt = (select(User)
            .outerjoin(Ticket, active)  # keeps agents with zero tickets
            .where(User.tenant_id == tenant_id, User.role == Role.AGENT,
                   User.id != skip_id)  # with no skip_id this keeps everyone
            .group_by(User.id)
            .order_by(func.count(Ticket.id), User.created_at)
            .limit(1))
    return db.scalar(stmt)


# Inserts a user
def add(db: Session, user: User) -> None:
    db.add(user)
    db.flush()


# Saves a new password hash
def set_password(db: Session, user: User, hashed_password: str) -> None:
    user.hashed_password = hashed_password
    db.flush()

    # One page of a tenant's users, optionally of one role
def list_by_tenant(db: Session, tenant_id: UUID, role: Role | None,
                   limit: int, offset: int) -> list[User]:
    stmt = select(User).where(User.tenant_id == tenant_id)
    if role:
        stmt = stmt.where(User.role == role)
    stmt = stmt.order_by(User.first_name, User.id).limit(limit).offset(offset)
    return list(db.scalars(stmt))


# Every agent of the tenant with their open and solved ticket counts
def count_agent_tickets(db: Session, tenant_id: UUID):
    assigned = and_(Ticket.assigned_to_id == User.id, Ticket.tenant_id == tenant_id)
    finished = Ticket.status.in_(FINISHED_STATUSES)
    stmt = (select(User.id, User.first_name,
                   func.count(Ticket.id).filter(not_(finished)).label("open"),
                   # A fix the AI answer made is not the agent's work
                   func.count(Ticket.id).filter(finished, not_(Ticket.solved_by_ai))
                   .label("solved"))
            .outerjoin(Ticket, assigned)  # keeps agents with zero tickets
            .where(User.tenant_id == tenant_id, User.role == Role.AGENT)
            .group_by(User.id)
            .order_by(User.first_name, User.id))
    return db.execute(stmt).all()
