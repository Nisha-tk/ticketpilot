import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ticketpilot.core.constants import Embedding, TicketStatus
from ticketpilot.models.base import Base


# A support ticket raised inside one tenant
class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (UniqueConstraint("tenant_id", "external_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)

    # User who raised the ticket
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), index=True)

    # Agent responsible for it; empty until assigned
    assigned_to_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), index=True)

    external_id: Mapped[str | None] = mapped_column(String(100))
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default=TicketStatus.OPEN)
    resolution: Mapped[str | None] = mapped_column(Text)

    # Last real AI answer shown to the raiser; empty when there is none
    ai_answer: Mapped[str | None] = mapped_column(Text)

    # Did that answer use files uploaded for this ticket only?
    ai_answer_used_files: Mapped[bool] = mapped_column(default=False, server_default=false())

    # Did the raiser confirm the AI answer as the fix?
    solved_by_ai: Mapped[bool] = mapped_column(default=False, server_default=false())

    # Meaning of the ticket text, used for similar-ticket search
    embedding: Mapped[list[float] | None] = mapped_column(Vector(Embedding.DIMENSIONS))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    tenant: Mapped["Tenant"] = relationship(back_populates="tickets")
    created_by: Mapped["User | None"] = relationship(
        back_populates="tickets", foreign_keys=[created_by_id]
    )