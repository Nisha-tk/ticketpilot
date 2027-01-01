# 02. Ticket rules (backend)

## Problem
Agents cannot raise tickets for their own problems.

## Who uses it
Admin, agent and user of one organisation. Not superadmin.

## What it does
- Admin, agent and user can create a ticket.
- An agent sees tickets assigned to them AND tickets they raised.
- An agent's own ticket is never given to that agent, by auto-assignment or by reassign.
- An agent can send their own open ticket to support ("Not solved" or Ask AI with no answer).
- If no other agent exists, the ticket waits as `escalated` until one joins. Admin can resolve it.
- On a ticket they raised, an agent acts like a user: no resolve, no file upload.

## API changes (no new endpoints, no migration)
| Endpoint | Change |
|---|---|
| POST /tickets | agent allowed |
| GET /tickets, /tickets/stats, /tickets/{id} | agent: assigned or own |
| POST /tickets/{id}/suggest | works on own ticket too |
| POST /tickets/{id}/escalate | agent allowed, own ticket only |
| PATCH /tickets/{id}/assign | creator as agent: 400 `INVALID_ASSIGNEE` |
| PATCH /tickets/{id}/resolve | agent, not assigned to it: 403 |
| POST /documents?ticket_id= | agent, not assigned to it: 403 |

## Security rules
- Every query still filters by `tenant_id`.
- "Assigned or own" is one grouped condition, so it cannot widen past the tenant.
- A ticket an agent neither raised nor is assigned to stays 404.
- `/similar` stays admin only.

## Out of scope
- Any frontend change: the New ticket form (roadmap 4) and a "Not solved" button for agents.
- Admin creating a ticket for someone else.

## Done when
Each check has a test.
- [ ] An agent creates a ticket (201) and sees it in list, stats and detail.
- [ ] The same agent still sees assigned tickets, and gets 404 for any other.
- [ ] Escalating own ticket gives it to another agent, even if the creator is less busy.
- [ ] With only the creator as agent, it waits; a new agent receives it.
- [ ] Reassigning to the creator returns 400.
- [ ] The creator agent gets 403 on resolve and upload; the assigned agent can do both.
- [ ] An agent cannot see or escalate a ticket from another organisation.
- [ ] `uv run pytest` passes.
- [ ] CLAUDE.md roles and `.claude/specs/backend.md` describe the new rules.
- [ ] Roadmap item 1 is ticked.
