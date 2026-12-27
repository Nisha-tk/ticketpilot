# User endpoints
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ticketpilot.api.deps import user_managers
from ticketpilot.core.constants import Message
from ticketpilot.core.database import get_db
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.models import User
from ticketpilot.schemas.user import UserCreate, UserRead
from ticketpilot.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


# Add a user
@router.post("", response_model=ApiResponse[UserRead], status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, creator: User = Depends(user_managers),
                db: Session = Depends(get_db)):
    return ok(Message.CREATED, user_service.create_user(db, creator, data))