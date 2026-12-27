# Tenant queries only
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from ticketpilot.models import Tenant


# Finds a tenant by ID
def get_by_id(db: Session, tenant_id: UUID) -> Tenant | None:
    return db.get(Tenant, tenant_id)


# Finds a tenant by name
def get_by_name(db: Session, name: str) -> Tenant | None:
    return db.scalar(select(Tenant).where(Tenant.name == name))


# One page of tenants
def list_all(db: Session, limit: int, offset: int) -> list[Tenant]:
    stmt = select(Tenant).order_by(Tenant.name).limit(limit).offset(offset)
    return list(db.scalars(stmt))


# Inserts a tenant
def add(db: Session, tenant: Tenant) -> Tenant:
    db.add(tenant)
    db.flush()
    return tenant


# Marks a tenant inactive
def deactivate(db: Session, tenant: Tenant) -> None:
    tenant.is_active = False
    db.flush()