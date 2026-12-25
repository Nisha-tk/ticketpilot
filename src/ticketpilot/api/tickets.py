# Imports: FastAPI tools, DB session, ticket schemas and service
from fastapi import APIRouter, Depends, status , Query
from sqlalchemy.orm import Session
from uuid import UUID
from ticketpilot.core.constants import Pagination

from ticketpilot.core.database import get_db
from ticketpilot.schemas.ticket import TicketCreate, TicketRead
from ticketpilot.services import ticket_service

# Groups all ticket endpoints under /tickets
router = APIRouter(prefix="/tickets", tags=["tickets"])


# POST /tickets: creates a ticket and returns it with status 201
@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, db: Session = Depends(get_db)):
    return ticket_service.create_ticket(db, data)

# GET /tickets: lists a tenant's tickets
@router.get("", response_model=list[TicketRead])
def list_tickets(
    tenant_id: UUID,
    limit: int = Query(Pagination.DEFAULT_PAGE_SIZE, ge=1, le=Pagination.MAX_PAGE_SIZE),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return ticket_service.list_tickets(db, tenant_id, limit, offset)


# GET /tickets/{ticket_id}: returns one ticket
@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: UUID, tenant_id: UUID, db: Session = Depends(get_db)):
    return ticket_service.get_ticket(db, tenant_id, ticket_id)