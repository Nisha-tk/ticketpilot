# Query builder, DB session, model and embedder
from sqlalchemy import select

from ticketpilot.core.database import SessionLocal
from ticketpilot.models import Ticket
from ticketpilot.services import embedding_service

# Embed every ticket that has no vector yet, then save
with SessionLocal() as db:
    tickets = db.scalars(select(Ticket).where(Ticket.embedding.is_(None))).all()
    for ticket in tickets:
        ticket.embedding = embedding_service.embed_ticket(ticket.title, ticket.description)
    db.commit()
    print(f"Embedded {len(tickets)} tickets")
