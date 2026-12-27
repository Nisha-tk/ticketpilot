# User request and response
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from ticketpilot.core.constants import Auth, Role


# New user
class UserCreate(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    first_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=Auth.MIN_PASSWORD_LENGTH)
    role: Role = Role.USER
    tenant_id: UUID | None = None  # used only by the superadmin


# User without the password
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    first_name: str
    role: str
    tenant_id: UUID | None