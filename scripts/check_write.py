from uuid import uuid4

from ticketpilot.core.database import SessionLocal
from ticketpilot.models import Tenant, Ticket

tag = uuid4().hex[:6]

with SessionLocal() as db:
    tenant = Tenant(id=uuid4(), name=f"test-{tag}")
    db.add(tenant)
    db.flush()  # tenant must exist before the ticket

    ticket = Ticket(
        id=uuid4(),
        tenant_id=tenant.id,
        external_id=f"T-{tag}",
        title="First ticket",
        description="Testing DB write",
        status="open",
    )
    db.add(ticket)
    db.commit()
    ticket_id = ticket.id

# new session, so this really reads from the database
with SessionLocal() as db:
    saved = db.get(Ticket, ticket_id)
    print(saved.id, saved.title, saved.status, saved.created_at)