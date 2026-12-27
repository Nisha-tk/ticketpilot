# Auth endpoints
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ticketpilot.api.deps import bearer, current_user
from ticketpilot.core.constants import Message
from ticketpilot.core.database import get_db
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.models import User
from ticketpilot.schemas.auth import ChangePasswordRequest, LoginRequest
from ticketpilot.schemas.user import UserRead
from ticketpilot.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


# Log in
@router.post("/login", response_model=ApiResponse[dict])
def login(data: LoginRequest, db: Session = Depends(get_db)):
    token = auth_service.login(db, data.email, data.password)
    return ok(Message.LOGGED_IN, {"access_token": token, "token_type": "bearer"})


# Who am I
@router.get("/me", response_model=ApiResponse[UserRead])
def me(user: User = Depends(current_user)):
    return ok(Message.LOADED, user)


# Log out
@router.post("/logout", response_model=ApiResponse[None], dependencies=[Depends(current_user)])
def logout(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    auth_service.logout(creds.credentials)
    return ok(Message.LOGGED_OUT)


# Change password
@router.post("/change-password", response_model=ApiResponse[None])
def change_password(data: ChangePasswordRequest, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    auth_service.change_password(db, user, data.current_password, data.new_password)
    return ok(Message.PASSWORD_CHANGED)