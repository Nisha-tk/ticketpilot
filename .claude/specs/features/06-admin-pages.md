# 06. Admin pages (roadmap 5c)

## Problem
The admin numbers exist only in the API, and the admin cannot see which documents are uploaded.

## Who uses it
Admin, for their own organisation. Nobody else.

## What it does
- Dashboard: total, count per status, solved by AI, and open and solved per agent.
- Clicking an agent shows the tickets assigned to them, unfinished first, then newest first.
  Each has its status, and "Solved by AI" when that is true, so the list explains the numbers.
- Documents: every uploaded file, marked "General" or linked to its ticket, with who uploaded it.

## API
- New `GET /documents`, admin only: one row per file and ticket (`filename`, `ticket_id`,
  `ticket_title`, `uploaded_by` first name or empty), ordered by file name.
- `GET /tickets` gets `assigned_to=<agent id>`, admin only.
- Tickets returned by the API get `solved_by_ai`.
- Both lists use `limit` and `offset`; `/documents` also returns the total.
- No migration.

## Screens
- Header links "Dashboard" and "Documents" for the admin only. Login still opens the ticket list.
- Dashboard page, agent tickets page (each ticket opens its detail) and documents page.
- Each page has loading, empty and error states, and works in dark mode.
- A list longer than 100 shows the first 100 and says how many there are.

## Security rules
- The backend refuses agent, user and superadmin: 403 on `GET /documents` and on `assigned_to`.
- Every query filters by `tenant_id`. Another organisation's agent id gives an empty list.
- File contents are never returned.

## Out of scope
- Uploading, downloading or deleting documents; upload dates (not stored).
- Reassign and the people page (roadmap 6).
- Charts, search, filters and next/previous page.

## Done when
- [ ] The dashboard shows the same numbers as `/tickets/summary`.
- [ ] An agent's page lists only their tickets, unfinished first, with AI-solved ones marked.
- [ ] A file appears once however many pieces it has; ticket files link to their ticket.
- [ ] Another organisation's files and tickets never appear; other roles get 403.
- [ ] Other roles see no new links, and opening the page address shows no admin data.
- [ ] `uv run pytest`, `npm test` and `npm run lint` pass.
- [ ] Backend and frontend specs are updated and roadmap 5c is ticked.
