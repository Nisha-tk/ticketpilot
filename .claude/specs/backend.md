# Backend spec (src/ticketpilot)

FastAPI, SQLAlchemy, Alembic, Postgres + pgvector, Redis, Celery.

## Layout
- `main.py` app, CORS, routers, `/health`
- `api/` routers; `api/deps.py` login and role checks
- `services/` rules; `access.py` decides who sees which ticket
- `repositories/` queries; `models/` tables; `schemas/` request and response shapes
- `core/` config, constants, database, security, responses, exceptions
- `worker.py`, `tasks.py` Celery jobs: ticket embedding, document processing

## Endpoints
| Endpoint | Who |
|---|---|
| POST /auth/login | anyone |
| GET /auth/me, POST /auth/logout, /auth/change-password | logged in |
| POST /users | superadmin (admins only), admin (agents, users) |
| GET /users?role= | admin |
| POST, GET /tenants, DELETE /tenants/{id} | superadmin |
| POST /tickets | admin, agent, user |
| GET /tickets, /tickets/stats, /tickets/{id}, POST /tickets/{id}/suggest | admin, agent, user |
| GET /tickets/{id}/similar, /tickets/summary | admin |
| POST /tickets/{id}/escalate | admin, agent (own ticket), user |
| PATCH /tickets/{id}/assign | admin |
| PATCH /tickets/{id}/resolve | agent (assigned only) |
| POST /tickets/{id}/confirm-fix | the raiser (admin, agent, user) |
| GET /documents | admin |
| POST /documents?ticket_id= | admin, agent (ticket_id required, assigned only) |

`GET /tickets` and `/tickets/stats` take `mine=true`: only tickets the caller raised.
They also take `assigned_to=<agent id>` (admin only); that list puts unfinished tickets first.

## Flows
- Ticket status: open -> escalated (no agent yet) -> in_progress -> resolved.
- A resolved or closed ticket cannot be resolved again (409).
- Escalation gives the ticket to the agent with the fewest in-progress tickets.
  A new agent receives waiting tickets.
- An agent sees tickets assigned to them or raised by them. A ticket is never assigned
  (automatically or by reassign) to the person who raised it.
- Reassign (admin): any unfinished ticket, to an agent of the same organisation; it becomes
  in_progress. A finished ticket gives 409.
- Suggest: description under 6 words asks for more info. Otherwise search resolved tickets
  and chunks of general documents and this ticket's own files (score >= 0.72) and ask the LLM using only those.
  No answer (empty, or the fallback sentence with small
  differences): fallback message and an open ticket is escalated.
- Confirm: the raiser's Ask AI saves a real answer (`ai_answer`); a "no fix" or "more details"
  reply clears it. Confirm copies it into the fix and sets `solved_by_ai`. A confirmed fix that
  used the ticket's own files is never a source for other tickets.
- Embeddings: fastembed bge-small-en-v1.5, 384 dimensions.
- Auth: Argon2 passwords, JWT for 30 minutes, logout blocklist in Redis, a password change
  ends old tokens.
