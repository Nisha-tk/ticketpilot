# Imports: FastAPI tools and app layers
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from ticketpilot.core.constants import Pagination 
from ticketpilot.core.database import get_db
from ticketpilot.schemas.tenant import TenantCreate, TenantRead
from src.ticketpilot.services import tenant_service

# Groups tenant endpoints
router = APIRouter(prefix="/tenants", tags=["tenants"])


# POST /tenants: creates a tenant
@router.post("", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
def create_tenant(data: TenantCreate, db: Session = Depends(get_db)):
    return tenant_service.create_tenant(db, data)


# GET /tenants: lists tenants
@router.get("", response_model=list[TenantRead])
def list_tenants(
    limit: int = Query(Pagination.DEFAULT_SIZE, ge=1, le=Pagination.MAX_SIZE),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return tenant_service.list_tenants(db, limit, offset)