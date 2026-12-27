import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ticketpilot.models.base import Base
from ticketpilot.core.constants import Role




class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tenants.id"), index=True
    )
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str | None] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    contact_no: Mapped[str | None] = mapped_column(String(15))
        # New users get the least powerful role
    role: Mapped[str] = mapped_column(String(20), default=Role.USER)

    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()


    )
    # Tickets this user raised
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="created_by", foreign_keys="Ticket.created_by_id")
    tenant: Mapped["Tenant | None"] = relationship(back_populates="users")
    