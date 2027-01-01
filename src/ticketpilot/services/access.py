# Ticket visibility rules
from uuid import UUID

from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode, Role
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Ticket, User
from ticketpilot.repositories import ticket_repository
from ticketpilot.repositories.ticket_repository import Scope

# A new role needs only a new line here
SCOPES = {
    Role.ADMIN: lambda user: Scope(),
    Role.AGENT: lambda user: Scope(assigned_to_id=user.id, created_by_id=user.id),
    Role.USER: lambda user: Scope(created_by_id=user.id),
}


# The user's limits; roles without ticket access are refused
def scope_for(user: User) -> Scope:
    if user.role not in SCOPES:
        raise AppError(ErrorCode.FORBIDDEN)
    return SCOPES[user.role](user)


# A ticket the user may see, else 404
def visible_ticket(db: Session, user: User, ticket_id: UUID) -> Ticket:
    ticket = ticket_repository.get_by_id(db, user.tenant_id, ticket_id, scope_for(user))
    if ticket is None:
        raise AppError(ErrorCode.TICKET_NOT_FOUND, ticket_id=ticket_id)
    return ticket


# Staff work on a ticket: an agent must be the one assigned to it
def require_handler(user: User, ticket: Ticket) -> None:
    if user.role == Role.AGENT and ticket.assigned_to_id != user.id:
        raise AppError(ErrorCode.FORBIDDEN)
