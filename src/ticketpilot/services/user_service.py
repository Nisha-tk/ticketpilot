# User creation rules
from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode, Role
from ticketpilot.core.exceptions import AppError
from ticketpilot.core.security import hasher
from ticketpilot.models import User
from ticketpilot.repositories import tenant_repository, user_repository
from ticketpilot.schemas.user import UserCreate
from ticketpilot.services import assignment_service

# Which roles each role may create
CAN_CREATE = {Role.SUPERADMIN: {Role.ADMIN}, Role.ADMIN: {Role.AGENT, Role.USER}}


# Creates a user within the creator's limits
def create_user(db: Session, creator: User, data: UserCreate) -> User:
    if data.role not in CAN_CREATE.get(creator.role, set()):
        raise AppError(ErrorCode.FORBIDDEN)
    tenant_id = data.tenant_id if creator.role == Role.SUPERADMIN else creator.tenant_id
    if tenant_id is None:
        raise AppError(ErrorCode.TENANT_REQUIRED)
    if tenant_repository.get_by_id(db, tenant_id) is None:
        raise AppError(ErrorCode.TENANT_NOT_FOUND, tenant_id=tenant_id)
    email = data.email.lower()
    if user_repository.get_by_email(db, email):
        raise AppError(ErrorCode.EMAIL_EXISTS)

    user = User(email=email, first_name=data.first_name, tenant_id=tenant_id,
                role=data.role, hashed_password=hasher.hash(data.password))
    user_repository.add(db, user)
    db.commit()

    # A new agent can take waiting tickets
    if user.role == Role.AGENT:
        assignment_service.assign_pool(db, tenant_id)
    db.refresh(user)
    return user


# An admin sees only their own tenant's users
def list_users(db: Session, admin: User, role: Role | None, limit: int, offset: int) -> list[User]:
    return user_repository.list_by_tenant(db, admin.tenant_id, role, limit, offset)