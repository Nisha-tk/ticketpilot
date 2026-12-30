# Document chunk queries only
from uuid import UUID

from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session

from ticketpilot.models import DocumentChunk


# Replaces one file's chunks for the same tenant and ticket
def replace(db: Session, tenant_id: UUID, filename: str,
            chunks: list[DocumentChunk], ticket_id: UUID | None = None) -> None:
    db.execute(delete(DocumentChunk).where(
        DocumentChunk.tenant_id == tenant_id, DocumentChunk.filename == filename,
        DocumentChunk.ticket_id == ticket_id))
    db.add_all(chunks)
    db.flush()


# Closest chunks of general files and this ticket's own files, with their distance
def find_similar(db: Session, tenant_id: UUID, ticket_id: UUID, vector, limit: int):
    distance = DocumentChunk.embedding.cosine_distance(vector)
    stmt = (select(DocumentChunk, distance)
            .where(DocumentChunk.tenant_id == tenant_id,
                   or_(DocumentChunk.ticket_id.is_(None),
                       DocumentChunk.ticket_id == ticket_id))
            .order_by(distance).limit(limit))
    return db.execute(stmt).all()