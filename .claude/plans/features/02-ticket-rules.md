# Plan 02: Ticket rules (backend)

Spec: `.claude/specs/features/02-ticket-rules.md`. No migration, no new endpoint, no frontend.
Each step adds its test and code together. New tests go in `tests/test_api.py`.

## Steps
- [x] 1. **Never give a ticket to its creator.** Do this first, so no later step can self-assign.
  - `repositories/user_repository.py`: `find_least_busy_agent` takes a user id to skip.
  - `services/assignment_service.py`: `_auto_assign` passes `ticket.created_by_id`;
    `reassign` refuses the creator (400 `INVALID_ASSIGNEE`).
  - `core/constants.py`: error message also says "who did not raise the ticket".
- [x] 2. **Resolve and upload need assignment.**
  - `services/access.py`: new check: an agent must be the assigned agent, else 403.
  - Use it in `ticket_service.resolve_ticket` and `document_service.validate`.
- [x] 3. **Agent sees assigned OR own.**
  - `services/access.py`: the agent scope sets both ids.
  - `repositories/ticket_repository.py`: join the scope ids with `or_`, as one grouped condition.
- [x] 4. **Agent can create and escalate.**
  - `api/tickets.py`: both endpoints use `tenant_member`.
  - `api/deps.py`: remove `requesters` (then it is the same as `tenant_member`).
- [x] 5. **Docs:** roles in `CLAUDE.md`, table and flows in `.claude/specs/backend.md`,
  tick item 1 in `.claude/plans/roadmap.md`.

## Tests
- Step 1: reassign to the creator returns 400; the creator is skipped even when least busy;
  with only the creator as agent the ticket waits, and a new agent receives it.
- Step 2: creator agent gets 403 on resolve and upload; assigned agent can do both.
- Step 3: agent sees own and assigned tickets in list, stats and detail; others are 404.
- Step 4: agent creates (201) and escalates own ticket (also through Ask AI);
  another organisation's ticket is 404.

Steps 1 to 3 run before agents can create tickets through the API. Their tests make the
agent the creator by editing `created_by_id` in the test database.

## Risks
- **Leaking tickets:** a wrong `or_` could ignore `tenant_id`. The `or_` holds only the two ids.
- **Escalating an assigned ticket:** needs no new code. An assigned ticket is never `open`,
  so it already returns 409.
- **Web page:** agents will see their own tickets, but have no "Not solved" button yet.
