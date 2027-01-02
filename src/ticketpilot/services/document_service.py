# Document upload use cases
from uuid import UUID

from sqlalchemy.orm import Session

from ticketpilot.core.constants import Document, ErrorCode, Role
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import DocumentChunk, User
from ticketpilot.repositories import document_repository
from ticketpilot.services import access, embedding_service, text_extractor


# Quick checks inside the request
def validate(db: Session, user: User, filename: str, data: bytes,
             ticket_id: UUID | None = None) -> None:
    if ticket_id:
        access.require_handler(user, access.visible_ticket(db, user, ticket_id))
    elif user.role == Role.AGENT:
        raise AppError(ErrorCode.TICKET_REQUIRED)
    allowed = filename.lower().endswith(Document.ALLOWED_TYPES)
    if not allowed or not data or len(data) > Document.MAX_BYTES:
        raise AppError(ErrorCode.BAD_DOCUMENT)


# Overlapping pieces of text
def split_text(text: str) -> list[str]:
    step = Document.CHUNK_SIZE - Document.CHUNK_OVERLAP
    return [text[i:i + Document.CHUNK_SIZE] for i in range(0, len(text), step)]


# Slow work for the worker
def process(db: Session, tenant_id: UUID, filename: str, data: bytes,
            uploaded_by_id: UUID, ticket_id: UUID | None = None) -> int:
    try:
        text = text_extractor.extract_text(filename, data).strip()
    except Exception as exc:
        raise AppError(ErrorCode.BAD_DOCUMENT) from exc
    if not text:
        raise AppError(ErrorCode.BAD_DOCUMENT)

    parts = split_text(text)
    chunks = [
        DocumentChunk(tenant_id=tenant_id, filename=filename, position=i, content=part,
                      embedding=vector, uploaded_by_id=uploaded_by_id, ticket_id=ticket_id)
        for i, (part, vector) in enumerate(zip(parts, embedding_service.embed_texts(parts)))
    ]
    document_repository.replace(db, tenant_id, filename, chunks, ticket_id)
    db.commit()
    return len(chunks)


# The tenant's uploaded files (the API allows admins only)
def list_documents(db: Session, user: User, limit: int, offset: int):
    items, total = document_repository.list_files(db, user.tenant_id, limit, offset)
    return {"items": items, "total": total, "limit": limit, "offset": offset}
