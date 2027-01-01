# Decides which agent gets a ticket
from collections.abc import Callable
from uuid import UUID

from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode, Role, TicketStatus
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Ticket, User
from ticketpilot.repositories import ticket_repository, user_repository

# Any function like this can replace the assignment strategy:
# (db, tenant_id, id of the person to skip)
AgentPicker = Callable[[Session, UUID, UUID | None], User | None]


# Assigns to the picked agent; with no agent the ticket stays in the pool
def _auto_assign(db: Session, ticket: Ticket, pick: AgentPicker) -> None:
    # Nobody handles their own ticket
    agent = pick(db, ticket.tenant_id, ticket.created_by_id)
    if agent:
        ticket_repository.assign(db, ticket, agent.id)


# Sends an open ticket to support
def escalate(db: Session, ticket: Ticket,
             pick: AgentPicker = user_repository.find_least_busy_agent) -> Ticket:
    if ticket.status != TicketStatus.OPEN:
        raise AppError(ErrorCode.CANNOT_ESCALATE)
    ticket_repository.escalate(db, ticket)
    _auto_assign(db, ticket, pick)
    db.commit()
    db.refresh(ticket)
    return ticket


# Hands out waiting tickets, for example after a new agent joins
def assign_pool(db: Session, tenant_id: UUID,
                pick: AgentPicker = user_repository.find_least_busy_agent) -> None:
    for ticket in ticket_repository.list_pool(db, tenant_id):
        _auto_assign(db, ticket, pick)
    db.commit()


# Admin moves a ticket to another agent of the same tenant
def reassign(db: Session, ticket: Ticket, agent_id: UUID) -> Ticket:
    if ticket.status in (TicketStatus.RESOLVED, TicketStatus.CLOSED):
        raise AppError(ErrorCode.TICKET_CLOSED)
    agent = user_repository.get_by_id(db, agent_id)
    if (agent is None or agent.role != Role.AGENT or agent.tenant_id != ticket.tenant_id
            or agent.id == ticket.created_by_id):
        raise AppError(ErrorCode.INVALID_ASSIGNEE)
    ticket_repository.assign(db, ticket, agent_id)
    db.commit()
    db.refresh(ticket)
    return ticket