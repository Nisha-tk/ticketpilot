# 03. Resolve on ticket detail (roadmap 5)

## Problem
The backend can record a fix, but the web app has no way to do it.

## Who uses it
- Agent: only an unfinished ticket assigned to them.
- Not admin (a manager who views and reassigns), not user, not superadmin.

## What it does
- The ticket page shows a "Resolve" button to the people above.
- It opens a "Fix" box with Save and Cancel. Cancel closes it and saves nothing.
- The box starts empty, also after Ask AI.
- A short note under it: "Ask AI may reuse this. Do not include passwords or personal details."
- After saving, the page shows status "Resolved" and the fix. The action buttons go away.

## Screens and API
- Change `TicketDetailPage`. It needs the logged-in user's id and role, passed from `App.jsx`.
- Call: `PATCH /tickets/{id}/resolve` with `{ resolution }`, through a new function in
  `src/api/tickets.js`.
- The fix is required. Spaces at the start and end are removed; only spaces counts as empty.
- While saving, Save and Cancel are disabled.
- If saving fails, show the backend's message and keep the typed text.
- If it was already resolved (409), show the message and reload the ticket.
- Backend: `resolve` now allows agents only. An admin gets 403.

## Security rules
- The backend refuses an admin, a user, an unassigned agent and a finished ticket, and filters by
  tenant. That stays the real check; hiding the button is not security.
- The request sends only the fix.

## Out of scope
- Editing a fix or reopening a ticket.
- Closing a ticket (`closed` status).
- Filling the box with the AI suggestion.
- Fix length limit (backend improvement 9).
- Reassign (roadmap 6).

## Done when
- [ ] The assigned agent sees "Resolve"; an agent on a ticket they raised does not.
- [ ] Admin and user never see it. The backend returns 403 to an admin.
- [ ] Nobody sees it on a resolved or closed ticket.
- [ ] Save sends the trimmed fix once, then the page shows "Resolved" and the fix.
- [ ] An empty or spaces-only fix sends nothing. Cancel sends nothing.
- [ ] An error is shown and the text stays; on 409 the ticket reloads.
- [ ] Dark mode still looks right.
- [ ] `uv run pytest`, `npm test` and `npm run lint` pass, with tests for the checks above that can be automated.
