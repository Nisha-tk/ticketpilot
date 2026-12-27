# The one standard response shape
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


# Error part; null on success
class ErrorDetail(BaseModel):
    code: str
    details: list[str] | None = None


# Every response looks like this
class ApiResponse(BaseModel, Generic[T]):
    message: str
    data: T | None = None
    error: ErrorDetail | None = None


# The only place that builds the shape
def build(message: str, data=None, code: str | None = None, details=None) -> dict:
    error = {"code": code, "details": details} if code else None
    return {"message": message, "data": data, "error": error}


# Success response used by routes
def ok(message: str, data=None) -> dict:
    return build(message, data=data)