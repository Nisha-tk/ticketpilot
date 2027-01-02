# TicketPilot

AI support-ticket assistant: suggests fixes from past resolved tickets and uploaded
documents, and sends the ticket to a human agent when it cannot help.

## How to work with me
- I am learning. Explain why first, then guide me in small steps. Let me write the code;
  give hints, and full files only when I ask. Give whole files, not fragments.
- One change at a time. Show the plan and wait for my yes before editing.
- Exception: in `/build`, you write the code after I approve the plan, and explain it.
- Simple words, short answers. Label commands Linux or Windows (I practise Linux, in WSL).
- I know Python. I know no JavaScript or React: compare with Python.

## Commands (Linux, from the project root)
- `export UV_PROJECT_ENVIRONMENT=.venv-linux`  (separate Linux venv)
- `docker compose up -d`  Postgres on 5433, Redis on 6379
- `uv run alembic upgrade head`
- `uv run uvicorn ticketpilot.main:app --reload`
- `uv run celery -A ticketpilot.worker.celery_app worker --concurrency=1 --loglevel=info`
- `uv run pytest`  (uses the `ticketpilot_test` database)
- `cd frontend && npm run dev` | `npm test` | `npm run lint`

## Code rules
- Layers: `api/` -> `services/` -> `repositories/`. No queries in `api/`. No commits in
  repositories; services commit.
- No hardcoded values: use `core/constants.py`.
- Every response uses `ok()` / `ApiResponse`; errors raise `AppError(ErrorCode...)`.
- A `#` comment above every function, class and code block.
- Every query on tenant data filters by `tenant_id`.
- Schema changes need an Alembic migration; open it and check it before running.
- Every behaviour change needs a test. Frontend calls go through `frontend/src/api/`.

## Roles
- superadmin: creates tenants and tenant admins. No tickets. Created only by script.
- admin: manager. Sees all tickets of own tenant; never writes a fix (may only confirm the AI
  answer on a ticket they raised). Reassigns; creates tickets,
  agents and users; uploads documents.
- raiser (any tenant role) may confirm the AI answer on their own unfinished ticket.
- agent: creates tickets; sees ONLY tickets assigned to them or raised by them; resolves and
  uploads documents only for assigned tickets. Never assigned a ticket they raised.
- user: creates and sees only own tickets.

## Safety
- Never read, print or commit `.env`. No real company data in code, tests or docs.

## Read when relevant
- `.claude/plans/roadmap.md`  feature order and agreed role changes
- `.claude/specs/backend.md`  how the backend works
- `.claude/specs/frontend.md`  screens and frontend rules
- `.claude/plans/frontend-plan.md`
- `.claude/plans/backend-improvements.md`
