from sqlalchemy import String
import uuid
from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped , mapped_column , relationship 
from sqlalchemy import String, true

from ticketpilot.models.base import Base




class Tenant(Base):
    __tablename__ ="tenants"

    id : Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name : Mapped[str] = mapped_column(String(100),unique= True)

    users : Mapped[list["User"]] = relationship(back_populates="tenant")
    tickets : Mapped[list["Ticket"]] = relationship(back_populates="tenant")
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

