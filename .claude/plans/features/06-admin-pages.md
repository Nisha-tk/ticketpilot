# Plan: 06. Admin pages (roadmap 5c)

Spec: `.claude/specs/features/06-admin-pages.md`

**Why this order:** backend first, so each screen has real data to show. One branch, one PR.
**Who writes the code:** I do, one step at a time, saying why and comparing React with Python.

## Steps
- [x] 0. Save this plan to `.claude/plans/features/06-admin-pages.md`; branch `feature/06-admin-pages`.
- [x] 1. `solved_by_ai` in `TicketRead` (`schemas/ticket.py`).
- [x] 2. `assigned_to` filter on tickets (`schemas`, `repositories`, `services`): non-admin gets 403,
      and an agent's list puts unfinished tickets first.
- [x] 3. `GET /documents`: query in `document_repository.py` groups the pieces into one row per file
      and ticket; then service, schema and admin-only endpoint.
- [x] 4. `frontend/src/api/`: `getSummary`, `listAgentTickets`, new `documents.js`.
- [x] 5. `DashboardPage`: totals, statuses and an agent table.
      A page is like a Python function that returns HTML and runs again when its data changes.
- [x] 6. `AgentTicketsPage` at `/agents/:id`, reusing `TicketCard` with a "Solved by AI" mark.
- [x] 7. `DocumentsPage`: file name, "General" or a ticket link, and who uploaded it.
- [x] 8. Admin-only routes in `App.jsx` and links in `Header.jsx`.
- [x] 9. Update backend and frontend specs; tick 5c in `roadmap.md`.

## Tests (written with their step)
- Backend: filter and order; one row per file; other organisation sees nothing; other roles get 403.
- Screens: data, loading, empty and error; "showing 100 of N"; no links or pages for other roles.

## Risks
- Documents have no upload date, and storing one needs a migration, so it is left out.
- Two files with the same name on different tickets are two rows, on purpose.

## Check (Linux)
`uv run pytest`, then in `frontend/`: `npm test` and `npm run lint`. Then you try it in the browser.
