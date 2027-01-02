# Ticket request and response shapes
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from ticketpilot.core.constants import TicketStatus


# New ticket; tenant and creator come from the token
class TicketCreate(BaseModel):
    external_id: str | None = Field(default=None, max_length=100)
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


# Ticket returned to the client
class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    created_by_id: UUID | None
    assigned_to_id: UUID | None
    external_id: str | None
    title: str
    description: str
    status: TicketStatus
    resolution: str | None
    solved_by_ai: bool
    created_at: datetime


# Fix for a ticket
class TicketResolve(BaseModel):
    resolution: str = Field(min_length=1)


# New agent for a ticket
class TicketReassign(BaseModel):
    agent_id: UUID


# List filters
class TicketFilter(BaseModel):
    status: TicketStatus | None = None
    search: str | None = Field(default=None, max_length=100)
    created_from: datetime | None = None
    created_to: datetime | None = None
    mine: bool = False  # only tickets the caller raised
    assigned_to: UUID | None = None  # one agent's tickets (admin only)


# One page of tickets
class TicketPage(BaseModel):
    items: list[TicketRead]
    total: int
    limit: int
    offset: int


# Count per group
class TicketGroupCount(BaseModel):
    key: str | None
    count: int


# A similar ticket and its score
class SimilarTicket(BaseModel):
    ticket: TicketRead
    score: float


# AI suggestion
class TicketSuggestion(BaseModel):
    suggestion: str
    based_on: list[UUID]
    can_confirm: bool  # may the caller press "This solved it"?


# One agent's numbers
class AgentNumbers(BaseModel):
    id: UUID
    first_name: str
    open: int
    solved: int


# The admin's numbers for their organisation
class TicketSummary(BaseModel):
    total: int
    by_status: dict[TicketStatus, int]
    solved_by_ai: int
    agents: list[AgentNumbers]
