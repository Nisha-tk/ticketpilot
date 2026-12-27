# Standard library: CSV reading, command-line arguments, IDs
import csv
import sys
from uuid import UUID, uuid4

from sqlalchemy import select

from ticketpilot.core.constants import TicketStatus
from ticketpilot.core.database import SessionLocal
from ticketpilot.models import Ticket
from ticketpilot.services import embedding_service

# Import a small sample first
LIMIT = 300


# Turns the file's literal "\n" text into real line breaks
def clean(text: str) -> str:
    return text.replace("\\n", "\n").strip()


# Reads English rows that have both a problem and an answer
def read_rows(path: str) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if r["language"] == "en" and r["body"] and r["answer"]]
    return rows[:LIMIT]


# Embeds and saves rows as resolved tickets; skips ones already imported
def main(path: str, tenant_id: UUID):
    with SessionLocal() as db:
        done = set(db.scalars(select(Ticket.external_id).where(Ticket.tenant_id == tenant_id)))
        tickets = [
            Ticket(
                id=uuid4(), tenant_id=tenant_id, external_id=f"DS-{i}",
                title=(clean(r["subject"]) or clean(r["body"])[:80])[:255],
                description=clean(r["body"]), resolution=clean(r["answer"]),
                status=TicketStatus.RESOLVED,
            )
            for i, r in enumerate(read_rows(path)) if f"DS-{i}" not in done
        ]
        texts = [f"{t.title}\n{t.description}" for t in tickets]
        for ticket, vector in zip(tickets, embedding_service.embed_texts(texts)):
            ticket.embedding = vector
        db.add_all(tickets)
        db.commit()
        print(f"Imported {len(tickets)} tickets")


# Usage: import_tickets.py <csv path> <tenant id>
if __name__ == "__main__":
    main(sys.argv[1], UUID(sys.argv[2]))