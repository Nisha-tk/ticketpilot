# Document list response shapes
from uuid import UUID

from pydantic import BaseModel, ConfigDict


# One uploaded file; the contents are never returned
class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    filename: str
    ticket_id: UUID | None  # empty for a general document
    ticket_title: str | None
    uploaded_by: str | None  # first name; empty for older uploads


# One page of documents
class DocumentPage(BaseModel):
    items: list[DocumentRead]
    total: int
    limit: int
    offset: int
