# 05. Admin numbers (roadmap 5b)

## Problem
The admin cannot see how much work there is or how it is spread across agents.

## Who uses it
Admin, for their own organisation. Nobody else.

## What it does
- Total tickets.
- Tickets per status: all five statuses, with 0 when there are none.
- Tickets solved by the AI answer.
- Every agent, including those with no tickets:
  - open: assigned to them and not resolved or closed.
  - solved: assigned to them, resolved or closed, and not solved by AI.
- A ticket solved by AI counts in the AI number only, never for an agent.

## API
- New `GET /tickets/summary`, admin only, no parameters.
- Returns `total`, `by_status`, `solved_by_ai` and `agents`
  (each: `id`, `first_name`, `open`, `solved`), agents ordered by first name.
- The database does the counting. No tickets are loaded one by one.
- No migration: `solved_by_ai` already exists.
- `GET /tickets/stats` stays as it is.

## Security rules
- Agent, user and superadmin get 403; no token gets 401.
- Every count and the agent list filter by `tenant_id`.
- Only id and first name of an agent are returned, no email.

## Out of scope
- Any screen (5c).
- Numbers for agents, users and superadmin (roadmap 3).
- Date filters, charts, averages and time taken to solve.

## Done when
- [ ] `total` equals the sum of `by_status`, and missing statuses show 0.
- [ ] Each agent's `open` and `solved` are correct; an agent with no tickets shows 0 and 0.
- [ ] A confirmed AI fix on an assigned ticket raises `solved_by_ai`, not the agent's `solved`.
- [ ] Another organisation's tickets and agents never appear.
- [ ] Agent, user and superadmin get 403.
- [ ] `uv run pytest` passes.
- [ ] `.claude/specs/backend.md` lists the endpoint and roadmap 5b is ticked.
