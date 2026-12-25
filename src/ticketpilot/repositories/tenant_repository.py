# Imports: query builder, session and model
from sqlalchemy import select
from sqlalchemy.orm import Session

from ticketpilot.models import Tenant


# Finds a tenant by name
def get_by_name(db: Session, name: str) -> Tenant | None:
    return db.scalar(select(Tenant).where(Tenant.name == name))


# Returns one page of tenants, sorted by name
def list_all(db: Session, limit: int, offset: int) -> list[Tenant]:
    stmt = select(Tenant).order_by(Tenant.name).limit(limit).offset(offset)
    return list(db.scalars(stmt))


# Inserts a tenant without committing
def add(db: Session, tenant: Tenant) -> Tenant:
    db.add(tenant)
    db.flush()
    return tenant