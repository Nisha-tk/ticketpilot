# User endpoints
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ticketpilot.api.deps import user_managers
from ticketpilot.core.constants import Message , Role
from ticketpilot.core.database import get_db
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.models import User
from ticketpilot.schemas.user import UserCreate, UserRead
from ticketpilot.services import user_service
# Extra imports
from fastapi import Query

from ticketpilot.api.deps import admin_only
from ticketpilot.core.constants import Pagination
router = APIRouter(prefix="/users", tags=["users"])


# Add a user
@router.post("", response_model=ApiResponse[UserRead], status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, creator: User = Depends(user_managers),
                db: Session = Depends(get_db)):
    return ok(Message.CREATED, user_service.create_user(db, creator, data))





# GET /users: the admin's users and agents
@router.get("", response_model=ApiResponse[list[UserRead]])
def list_users(
    role: Role | None = None,
    limit: int = Query(Pagination.DEFAULT_SIZE, ge=1, le=Pagination.MAX_SIZE),
    offset: int = Query(0, ge=0),
    admin: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    return ok(Message.LOADED, user_service.list_users(db, admin, role, limit, offset))