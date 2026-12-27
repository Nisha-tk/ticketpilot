# Turns every error into the standard shape
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from ticketpilot.core.constants import ErrorCode
from ticketpilot.core.responses import build

logger = logging.getLogger(__name__)


# Expected business error
class AppError(Exception):
    def __init__(self, error: ErrorCode, **values):
        self.code = error.name
        self.status_code = error.status
        self.message = error.message.format(**values)
        super().__init__(self.message)


# Error response
def fail(status: int, code: str, message: str, details=None) -> JSONResponse:
    return JSONResponse(status_code=status, content=build(message, code=code, details=details))


# Connects the handlers to the app
def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def app_error(request: Request, exc: AppError):
        return fail(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    def bad_input(request: Request, exc: RequestValidationError):
        details = [f"{e['loc'][-1]}: {e['msg']}" for e in exc.errors()]
        return fail(422, "VALIDATION_ERROR", "Please check your input", details)

    @app.exception_handler(HTTPException)
    def http_error(request: Request, exc: HTTPException):
        return fail(exc.status_code, "HTTP_ERROR", str(exc.detail))

    @app.exception_handler(Exception)
    def unexpected(request: Request, exc: Exception):
        logger.error("Unhandled error", exc_info=exc)
        return fail(500, "INTERNAL_ERROR", "Something went wrong")