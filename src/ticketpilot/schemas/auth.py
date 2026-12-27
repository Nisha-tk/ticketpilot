# Auth request bodies
from pydantic import BaseModel, Field

from ticketpilot.core.constants import Auth


# Login details
class LoginRequest(BaseModel):
    email: str
    password: str


# Old and new password
class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=Auth.MIN_PASSWORD_LENGTH)