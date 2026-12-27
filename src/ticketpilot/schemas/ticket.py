from datetime import datetime
from uuid import UUID
from ticketpilot.core.constants import TicketStatus




from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    tenant_id: UUID
    external_id: str | None = Field(default=None, max_length=100)
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    external_id: str | None
    title: str
    description: str
    status: str
    created_at: datetime
    status: TicketStatus
    resolution: str | None

# Optional filters for listing and grouping tickets
class TicketFilter(BaseModel):
    status: TicketStatus | None = None
    search: str | None = Field(default=None, max_length=100)
    created_from: datetime | None = None
    created_to: datetime | None = None


# A matching ticket with its similarity score (higher = closer in meaning)
class SimilarTicket(BaseModel):
    ticket: TicketRead
    score: float

# Data needed to resolve a ticket
class TicketResolve(BaseModel):
    resolution: str = Field(min_length=1)

# AI suggestion and the tickets it was based on
class TicketSuggestion(BaseModel):
    suggestion: str
    based_on: list[UUID]


# One page of tickets plus the total matches
class TicketPage(BaseModel):
    items: list[TicketRead]
    total: int
    limit: int
    offset: int


# Ticket count for one group
class TicketGroupCount(BaseModel):
    key: str | None
    count: int