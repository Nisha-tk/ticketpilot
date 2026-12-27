# Imports: ID type, FastAPI tools and app layers
from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile, status
from sqlalchemy.orm import Session

from ticketpilot.core.database import get_db
from ticketpilot.services import document_service
import base64

from kombu.exceptions import OperationalError

from ticketpilot import tasks
from ticketpilot.core.constants import ErrorCode
from ticketpilot.core.exceptions import AppError
# Groups document endpoints
router = APIRouter(prefix="/documents", tags=["documents"])


# POST /documents: checks the file and queues it (202 = accepted, not finished)
@router.post("", status_code=status.HTTP_202_ACCEPTED)
def upload_document(tenant_id: UUID, file: UploadFile, db: Session = Depends(get_db)):
    data = file.file.read()
    document_service.validate(db, tenant_id, file.filename, data)
    try:
        tasks.process_document.delay(
            str(tenant_id), file.filename, base64.b64encode(data).decode()
        )
    except OperationalError as exc:
        raise AppError(ErrorCode.QUEUE_UNAVAILABLE) from exc
    return {"filename": file.filename, "status": "processing"}


# Imports: ID type, FastAPI tools and app layers
