# Tenant endpoints, superadmin only
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from ticketpilot.api.deps import superadmin_only
from ticketpilot.core.constants import Message, Pagination
from ticketpilot.core.database import get_db
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.schemas.tenant import TenantCreate, TenantRead
from ticketpilot.services import tenant_service

router = APIRouter(prefix="/tenants", tags=["tenants"],
                   dependencies=[Depends(superadmin_only)])


# Create
@router.post("", response_model=ApiResponse[TenantRead], status_code=status.HTTP_201_CREATED)
def create_tenant(data: TenantCreate, db: Session = Depends(get_db)):
    return ok(Message.CREATED, tenant_service.create_tenant(db, data))


# List
@router.get("", response_model=ApiResponse[list[TenantRead]])
def list_tenants(
    limit: int = Query(Pagination.DEFAULT_SIZE, ge=1, le=Pagination.MAX_SIZE),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return ok(Message.LOADED, tenant_service.list_tenants(db, limit, offset))


# Deactivate
@router.delete("/{tenant_id}", response_model=ApiResponse[None])
def deactivate_tenant(tenant_id: UUID, db: Session = Depends(get_db)):
    tenant_service.deactivate_tenant(db, tenant_id)
    return ok(Message.DEACTIVATED)