# Background jobs run by the Celery worker
from uuid import UUID

from ticketpilot.core.database import SessionLocal
from ticketpilot.models import Ticket
from ticketpilot.services import embedding_service
from ticketpilot.worker import celery_app
from ticketpilot.services import document_service
import base64

# Generates and saves one ticket's vector
@celery_app.task
def embed_ticket(ticket_id: str) -> None:
    with SessionLocal() as db:
        ticket = db.get(Ticket, UUID(ticket_id))
        if ticket is None:
            return
        ticket.embedding = embedding_service.embed_ticket(ticket.title, ticket.description)
        db.commit()

# Processes an uploaded file in the background
@celery_app.task
def process_document(tenant_id: str, filename: str, encoded: str,
                     uploaded_by_id: str, ticket_id: str | None = None) -> int:
    with SessionLocal() as db:
        return document_service.process(
            db, UUID(tenant_id), filename, base64.b64decode(encoded),
            UUID(uploaded_by_id), UUID(ticket_id) if ticket_id else None)