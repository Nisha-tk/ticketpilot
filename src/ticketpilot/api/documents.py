# Document upload (admin and agents)
import base64
from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile, status
from kombu.exceptions import OperationalError
from sqlalchemy.orm import Session

from ticketpilot import tasks
from ticketpilot.api.deps import staff
from ticketpilot.core.constants import ErrorCode, Message
from ticketpilot.core.database import get_db
from ticketpilot.core.exceptions import AppError
from ticketpilot.core.responses import ApiResponse, ok
from ticketpilot.models import User
from ticketpilot.services import document_service

router = APIRouter(prefix="/documents", tags=["documents"])


# Validate, then queue
@router.post("", response_model=ApiResponse[dict], status_code=status.HTTP_202_ACCEPTED)
def upload_document(file: UploadFile, ticket_id: UUID | None = None,
                    user: User = Depends(staff), db: Session = Depends(get_db)):
    data = file.file.read()
    document_service.validate(db, user, file.filename, data, ticket_id)
    try:
        tasks.process_document.delay(
            str(user.tenant_id), file.filename, base64.b64encode(data).decode(),
            str(user.id), str(ticket_id) if ticket_id else None)
    except OperationalError as exc:
        raise AppError(ErrorCode.QUEUE_UNAVAILABLE) from exc
    return ok(Message.UPLOADED, {"filename": file.filename, "status": "processing"})