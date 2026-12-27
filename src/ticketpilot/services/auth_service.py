# Login, logout and passwords
import time
from uuid import UUID

import jwt
from sqlalchemy.orm import Session

from ticketpilot.core.constants import ErrorCode, Role
from ticketpilot.core.exceptions import AppError
from ticketpilot.core.security import create_token, fingerprint, hasher, read_token
from ticketpilot.models import User
from ticketpilot.repositories import tenant_repository, token_repository, user_repository


# Returns a token for correct credentials
def login(db: Session, email: str, password: str) -> str:
    user = user_repository.get_by_email(db, email.lower())
    if user is None or not hasher.verify(password, user.hashed_password):
        raise AppError(ErrorCode.INVALID_CREDENTIALS)
    return create_token(str(user.id), user.hashed_password)


# Validates a token and returns its user
def get_user_from_token(db: Session, token: str) -> User:
    try:
        claims = read_token(token)
        user_id = UUID(claims["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError) as exc:
        raise AppError(ErrorCode.INVALID_TOKEN) from exc

    user = user_repository.get_by_id(db, user_id)
    if (user is None or claims.get("pwd") != fingerprint(user.hashed_password)
            or token_repository.is_blocked(claims["jti"])):
        raise AppError(ErrorCode.INVALID_TOKEN)
    if user.tenant_id and not tenant_repository.get_by_id(db, user.tenant_id).is_active:
        raise AppError(ErrorCode.FORBIDDEN)
    return user


# Blocks the token until it would expire
def logout(token: str) -> None:
    claims = read_token(token)
    token_repository.block(claims["jti"], max(1, claims["exp"] - int(time.time())))


# Changes the password after checking the old one
def change_password(db: Session, user: User, current: str, new: str) -> None:
    if not hasher.verify(current, user.hashed_password):
        raise AppError(ErrorCode.WRONG_PASSWORD)
    user_repository.set_password(db, user, hasher.hash(new))
    db.commit()


# Used by the create_superadmin script
def create_superadmin(db: Session, email: str, first_name: str, password: str) -> None:
    user_repository.add(db, User(
        email=email.lower(), first_name=first_name, tenant_id=None,
        role=Role.SUPERADMIN, hashed_password=hasher.hash(password)))
    db.commit()