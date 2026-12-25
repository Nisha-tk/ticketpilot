# Imports: ID type and Pydantic tools
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# Data needed to create a tenant
class TenantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


# Data returned for a tenant
class TenantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str