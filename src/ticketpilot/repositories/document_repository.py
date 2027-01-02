# Document chunk queries only
from uuid import UUID

from sqlalchemy import and_, delete, func, or_, select
from sqlalchemy.orm import Session

from ticketpilot.models import DocumentChunk, Ticket, User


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


# One page of a tenant's files (one row per file and ticket) and the total
def list_files(db: Session, tenant_id: UUID, limit: int, offset: int):
    ticket = and_(Ticket.id == DocumentChunk.ticket_id, Ticket.tenant_id == tenant_id)
    uploader = and_(User.id == DocumentChunk.uploaded_by_id, User.tenant_id == tenant_id)
    files = (select(DocumentChunk.filename, DocumentChunk.ticket_id,
                    Ticket.title.label("ticket_title"),
                    func.min(User.first_name).label("uploaded_by"))
             .outerjoin(Ticket, ticket).outerjoin(User, uploader)
             .where(DocumentChunk.tenant_id == tenant_id)
             # Grouping turns a file's many pieces into one row
             .group_by(DocumentChunk.filename, DocumentChunk.ticket_id, Ticket.title))
    total = db.scalar(select(func.count()).select_from(files.subquery()))
    page = (files.order_by(DocumentChunk.filename, DocumentChunk.ticket_id)
            .limit(limit).offset(offset))
    return db.execute(page).all(), total
