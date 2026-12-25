# TicketPilot 🛠️
An AI ticket-resolution agent, built in public.

## Done
- Ticket and tenant APIs (router → service → repository)
- Pagination, filters, stats and central error handling

## Next
- Similar-ticket search (embeddings + pgvector)
- AI-suggested fixes with human approval

## Stack
FastAPI, PostgreSQL, SQLAlchemy, Alembic, Docker
(planned: pgvector, Celery, Redis)