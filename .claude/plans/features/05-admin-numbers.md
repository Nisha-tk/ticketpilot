# Plan: 05. Admin numbers (roadmap 5b)

Spec: `.claude/specs/features/05-admin-numbers.md`

**Why this design:** the database counts in two queries (tickets, then agents), so no tickets are loaded into Python.
**Who writes the code:** Claude, as you asked, explaining why for each step.

## Steps
- [x] 0. Save this plan to `.claude/plans/features/05-admin-numbers.md`.
      Then branch `feature/05-admin-numbers` from an updated `main`.
- [x] 1. Shapes, in `schemas/ticket.py`: `AgentNumbers` (id, first_name, open, solved)
      and `TicketSummary` (total, by_status, solved_by_ai, agents).
- [x] 2. Ticket counts, in `repositories/ticket_repository.py`: one query grouped by status,
      also counting `solved_by_ai`. Filter by `tenant_id`.
- [x] 3. Agent counts, in `repositories/user_repository.py`: all agents of the tenant,
      outer-joined to their tickets, so an agent with none still shows 0 and 0.
      - open: status not in `FINISHED_STATUSES`
      - solved: status in `FINISHED_STATUSES` and not `solved_by_ai`
      - order by first name, then id
- [x] 4. Rules, in `services/ticket_service.py`: fill missing statuses with 0; total is their sum.
- [x] 5. Endpoint, in `api/tickets.py`: `GET /tickets/summary` with `admin_only`.
      It must sit above `/{ticket_id}`, or "summary" is read as a ticket id (422).
- [x] 6. Docs: add the endpoint to `.claude/specs/backend.md`; tick 5b in `roadmap.md`.

## Tests (`tests/test_api.py`, written with step 5)
- All five statuses appear, and `total` equals their sum.
- `open` and `solved` per agent; an agent with no tickets shows 0 and 0; no email returned.
- A confirmed AI fix raises `solved_by_ai`, not the agent's `solved`.
- A `closed` ticket counts as solved (set in the test database; no endpoint closes tickets).
- Another organisation's tickets and agents never appear.
- Agent, user and superadmin get 403; no token gets 401.

## Check (Linux)
`docker compose up -d`, then `uv run pytest`. No migration and no frontend change.
