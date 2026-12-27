# Login and role checks
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode, Role
from ticketpilot.core.database import get_db
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import User
from ticketpilot.services import auth_service

bearer = HTTPBearer(auto_error=False)


# Logged-in user
def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None:
        raise AppError(ErrorCode.INVALID_TOKEN)
    return auth_service.get_user_from_token(db, creds.credentials)


# Only these roles may pass
def require_role(*roles: Role):
    def check(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise AppError(ErrorCode.FORBIDDEN)
        return user
    return check


superadmin_only = require_role(Role.SUPERADMIN)
admin_only = require_role(Role.ADMIN)
staff = require_role(Role.ADMIN, Role.AGENT)
requesters = require_role(Role.ADMIN, Role.USER)
tenant_member = require_role(Role.ADMIN, Role.AGENT, Role.USER)
user_managers = require_role(Role.SUPERADMIN, Role.ADMIN)