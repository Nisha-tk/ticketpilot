import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ticketpilot.core.constants import ErrorCode

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(self, error: ErrorCode, **values):
        self.status_code = error.status
        self.message = error.message.format(**values)
        super().__init__(self.message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def handle_app_error(request: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @app.exception_handler(Exception)
    def handle_unexpected(request: Request, exc: Exception):
        logger.error("Unhandled error", exc_info=exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})