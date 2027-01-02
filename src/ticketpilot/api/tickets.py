# Ticket endpoints
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from ticketpilot.api.deps import admin_only, agent_only, tenant_member
from ticketpilot.core.constants import Message, Pagination, SimilarSearch, TicketGroupBy
from ticketpilot.core.database import get_db
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.models import User
from ticketpilot.schemas.ticket import (
    SimilarTicket, TicketCreate, TicketFilter, TicketGroupCount, TicketPage,
    TicketRead, TicketReassign, TicketResolve, TicketSuggestion, TicketSummary,
)
from ticketpilot.services import suggestion_service, ticket_service

router = APIRouter(prefix="/tickets", tags=["tickets"])


# Create
@router.post("", response_model=ApiResponse[TicketRead], status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, user: User = Depends(tenant_member),
                  db: Session = Depends(get_db)):
    return ok(Message.CREATED, ticket_service.create_ticket(db, user, data))


# List visible tickets
@router.get("", response_model=ApiResponse[TicketPage])
def list_tickets(
    filters: TicketFilter = Depends(),
    limit: int = Query(Pagination.DEFAULT_SIZE, ge=1, le=Pagination.MAX_SIZE),
    offset: int = Query(0, ge=0),
    user: User = Depends(tenant_member),
    db: Session = Depends(get_db),
):
    return ok(Message.LOADED, ticket_service.list_tickets(db, user, filters, limit, offset))


# Counts per group
@router.get("/stats", response_model=ApiResponse[list[TicketGroupCount]])
def stats(group_by: TicketGroupBy = TicketGroupBy.STATUS, filters: TicketFilter = Depends(),
          user: User = Depends(tenant_member), db: Session = Depends(get_db)):
    return ok(Message.LOADED, ticket_service.group_tickets(db, user, filters, group_by))


# Admin numbers; must stay above /{ticket_id}
@router.get("/summary", response_model=ApiResponse[TicketSummary])
def summary(user: User = Depends(admin_only), db: Session = Depends(get_db)):
    return ok(Message.LOADED, ticket_service.summarize_tickets(db, user))


# One ticket
@router.get("/{ticket_id}", response_model=ApiResponse[TicketRead])
def get_ticket(ticket_id: UUID, user: User = Depends(tenant_member),
               db: Session = Depends(get_db)):
    return ok(Message.LOADED, ticket_service.get_ticket(db, user, ticket_id))


# Similar tickets (admin only: results come from the whole tenant)
@router.get("/{ticket_id}/similar", response_model=ApiResponse[list[SimilarTicket]])
def similar(
    ticket_id: UUID,
    limit: int = Query(SimilarSearch.DEFAULT_LIMIT, ge=1, le=SimilarSearch.MAX_LIMIT),
    user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    return ok(Message.LOADED, ticket_service.find_similar_tickets(db, user, ticket_id, limit))


# AI suggestion
@router.post("/{ticket_id}/suggest", response_model=ApiResponse[TicketSuggestion])
def suggest(ticket_id: UUID, user: User = Depends(tenant_member),
            db: Session = Depends(get_db)):
    return ok(Message.LOADED, suggestion_service.suggest_fix(db, user, ticket_id))


# "Not solved": send to support
@router.post("/{ticket_id}/escalate", response_model=ApiResponse[TicketRead])
def escalate(ticket_id: UUID, user: User = Depends(tenant_member), db: Session = Depends(get_db)):
    return ok(Message.ESCALATED, ticket_service.escalate_ticket(db, user, ticket_id))


# "This solved it": no body, the server uses its own saved answer
@router.post("/{ticket_id}/confirm-fix", response_model=ApiResponse[TicketRead])
def confirm_fix(ticket_id: UUID, user: User = Depends(tenant_member),
                db: Session = Depends(get_db)):
    return ok(Message.UPDATED, ticket_service.confirm_fix(db, user, ticket_id))


# Move to another agent (admin)
@router.patch("/{ticket_id}/assign", response_model=ApiResponse[TicketRead])
def reassign(ticket_id: UUID, data: TicketReassign, user: User = Depends(admin_only),
             db: Session = Depends(get_db)):
    ticket = ticket_service.reassign_ticket(db, user, ticket_id, data.agent_id)
    return ok(Message.ASSIGNED, ticket)


# Record the fix (assigned agent only; an admin manages but does not resolve)
@router.patch("/{ticket_id}/resolve", response_model=ApiResponse[TicketRead])
def resolve(ticket_id: UUID, data: TicketResolve, user: User = Depends(agent_only),
            db: Session = Depends(get_db)):
    ticket = ticket_service.resolve_ticket(db, user, ticket_id, data.resolution)
    return ok(Message.UPDATED, ticket)