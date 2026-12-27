# Imports: ID type, column types and vector type
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ticketpilot.core.constants import Embedding
from ticketpilot.models.base import Base


# One searchable piece of an uploaded document
class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    position: Mapped[int]  # order of the chunk in the document
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(Vector(Embedding.DIMENSIONS))
    ticket_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("tickets.id"), index=True
    )
        # User who uploaded the document; empty for older rows
    uploaded_by_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id"), index=True
    )