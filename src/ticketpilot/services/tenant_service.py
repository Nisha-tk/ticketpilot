# Imports: ID generator, DB errors and app layers
from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Tenant
from ticketpilot.repositories import tenant_repository
from ticketpilot.schemas.tenant import TenantCreate


# Creates a tenant with a unique name
def create_tenant(db: Session, data: TenantCreate) -> Tenant:
    if tenant_repository.get_by_name(db, data.name):
        raise AppError(ErrorCode.TENANT_EXISTS, name=data.name)

    # Save; the unique constraint catches simultaneous duplicates
    try:
        tenant = tenant_repository.add(db, Tenant(id=uuid4(), name=data.name))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError(ErrorCode.TENANT_EXISTS, name=data.name)

    return tenant


# Lists tenants page by page
def list_tenants(db: Session, limit: int, offset: int) -> list[Tenant]:
    return tenant_repository.list_all(db, limit, offset)