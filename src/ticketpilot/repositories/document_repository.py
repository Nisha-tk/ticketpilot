# Imports: ID type, delete query, session and model
from uuid import UUID

from sqlalchemy import delete , select
from sqlalchemy.orm import Session

from ticketpilot.models import DocumentChunk


# Replaces a tenant's chunks for one file, without committing
def replace(db: Session, tenant_id: UUID, filename: str, chunks: list[DocumentChunk]):
    db.execute(delete(DocumentChunk).where(
        DocumentChunk.tenant_id == tenant_id, DocumentChunk.filename == filename
    ))
    db.add_all(chunks)

# Returns a tenant's closest chunks with their distance (import select)
def find_similar(db: Session, tenant_id: UUID, vector, limit: int):
    distance = DocumentChunk.embedding.cosine_distance(vector)
    stmt = (select(DocumentChunk, distance)
            .where(DocumentChunk.tenant_id == tenant_id)
            .order_by(distance).limit(limit))
    return db.execute(stmt).all()