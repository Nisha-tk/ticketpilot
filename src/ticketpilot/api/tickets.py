# Imports: FastAPI tools, DB session, ticket schemas and service
from fastapi import APIRouter, Depends, status , Query
from sqlalchemy.orm import Session
from ticketpilot.schemas.ticket import TicketSuggestion
from ticketpilot.services import suggestion_service
from uuid import UUID
from ticketpilot.core.constants import Pagination , SimilarSearch
from ticketpilot.schemas.ticket import TicketFilter, TicketPage
from ticketpilot.schemas.ticket import TicketResolve

from ticketpilot.core.database import get_db
from ticketpilot.schemas.ticket import TicketCreate, TicketRead , SimilarTicket
from ticketpilot.services import ticket_service

# Groups all ticket endpoints under /tickets
router = APIRouter(prefix="/tickets", tags=["tickets"])


# POST /tickets: creates a ticket and returns it with status 201
@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, db: Session = Depends(get_db)):
    return ticket_service.create_ticket(db, data)

# GET /tickets: filtered, paginated list of a tenant's tickets
@router.get("", response_model=TicketPage)
def list_tickets(
    tenant_id: UUID,
    filters: TicketFilter = Depends(),
    limit: int = Query(Pagination.DEFAULT_SIZE, ge=1, le=Pagination.MAX_SIZE),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return ticket_service.list_tickets(db, tenant_id, filters, limit, offset)


# GET /tickets/{ticket_id}: returns one ticket
@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: UUID, tenant_id: UUID, db: Session = Depends(get_db)):
    return ticket_service.get_ticket(db, tenant_id, ticket_id)


# GET /tickets/{ticket_id}/similar: tickets close in meaning
@router.get("/{ticket_id}/similar", response_model=list[SimilarTicket])
def similar_tickets(
    ticket_id: UUID,
    tenant_id: UUID,
    limit: int = Query(SimilarSearch.DEFAULT_LIMIT, ge=1, le=SimilarSearch.MAX_LIMIT),
    db: Session = Depends(get_db),
):
    return ticket_service.find_similar_tickets(db, tenant_id, ticket_id, limit)




# PATCH /tickets/{ticket_id}/resolve: records how a ticket was fixed
@router.patch("/{ticket_id}/resolve", response_model=TicketRead)
def resolve_ticket(
    ticket_id: UUID, tenant_id: UUID, data: TicketResolve, db: Session = Depends(get_db)
):
    return ticket_service.resolve_ticket(db, tenant_id, ticket_id, data.resolution)


# POST /tickets/{ticket_id}/suggest: AI-suggested fix for a human to review
@router.post("/{ticket_id}/suggest", response_model=TicketSuggestion)
def suggest_fix(ticket_id: UUID, tenant_id: UUID, db: Session = Depends(get_db)):
    return suggestion_service.suggest_fix(db, tenant_id, ticket_id)