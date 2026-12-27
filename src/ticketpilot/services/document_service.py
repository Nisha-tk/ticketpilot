# Imports: ID type, session and app layers
from uuid import UUID

from sqlalchemy.orm import Session

from ticketpilot.core.constants import Document, ErrorCode
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import DocumentChunk, Tenant
from ticketpilot.repositories import document_repository
from ticketpilot.services import embedding_service
from ticketpilot.services import text_extractor

# Splits text into overlapping pieces
def split_text(text: str) -> list[str]:
    step = Document.CHUNK_SIZE - Document.CHUNK_OVERLAP
    return [text[i:i + Document.CHUNK_SIZE] for i in range(0, len(text), step)]


# Validates, chunks, embeds and saves a document; returns the chunk count
def validate(db: Session, tenant_id: UUID, filename: str, data: bytes) -> None:
    if db.get(Tenant, tenant_id) is None:
        raise AppError(ErrorCode.TENANT_NOT_FOUND, tenant_id=tenant_id)
    allowed = filename.lower().endswith(Document.ALLOWED_TYPES)
    if not allowed or not data or len(data) > Document.MAX_BYTES:
        raise AppError(ErrorCode.BAD_DOCUMENT)


# Slow work done by the worker: extract, chunk, embed and save
def process(db: Session, tenant_id: UUID, filename: str, data: bytes) -> int:
    try:
        text = text_extractor.extract_text(filename, data).strip()
    except Exception as exc:
        raise AppError(ErrorCode.BAD_DOCUMENT) from exc
    if not text:
        raise AppError(ErrorCode.BAD_DOCUMENT)

    parts = split_text(text)
    vectors = embedding_service.embed_texts(parts)
    chunks = [
        DocumentChunk(tenant_id=tenant_id, filename=filename, position=i,
                      content=part, embedding=vector)
        for i, (part, vector) in enumerate(zip(parts, vectors))
    ]
    document_repository.replace(db, tenant_id, filename, chunks)
    db.commit()
    return len(chunks)