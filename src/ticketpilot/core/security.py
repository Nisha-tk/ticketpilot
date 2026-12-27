# Password hashing and login tokens
import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from ticketpilot.core.config import settings
from ticketpilot.core.constants import Auth

# Argon2 password hasher
hasher = PasswordHash.recommended()


# Changes when the password changes, so old tokens stop working
def fingerprint(hashed_password: str) -> str:
    return hashlib.sha256(hashed_password.encode()).hexdigest()[:16]


# Creates a signed token tied to the current password
def create_token(user_id: str, hashed_password: str) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": user_id,                             # who the user is
        "jti": str(uuid4()),                        # token ID, used for logout
        "pwd": fingerprint(hashed_password),        # password version
        "iat": now,                                 # issued at
        "exp": now + timedelta(minutes=Auth.TOKEN_MINUTES),  # expires at
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=Auth.ALGORITHM)


# Verifies the signature and expiry, then returns the contents
def read_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=[Auth.ALGORITHM])