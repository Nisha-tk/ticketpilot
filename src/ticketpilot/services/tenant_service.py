# Tenant use cases
from uuid import UUID, uuid4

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
    try:
        tenant = tenant_repository.add(db, Tenant(id=uuid4(), name=data.name))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(ErrorCode.TENANT_EXISTS, name=data.name) from exc
    return tenant


# One page of tenants
def list_tenants(db: Session, limit: int, offset: int) -> list[Tenant]:
    return tenant_repository.list_all(db, limit, offset)


# Turns a tenant off, keeping its data
def deactivate_tenant(db: Session, tenant_id: UUID) -> None:
    tenant = tenant_repository.get_by_id(db, tenant_id)
    if tenant is None:
        raise AppError(ErrorCode.TENANT_NOT_FOUND, tenant_id=tenant_id)
    tenant_repository.deactivate(db, tenant)
    db.commit()