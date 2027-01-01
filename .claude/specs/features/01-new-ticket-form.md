# 01. New ticket form

## Problem
The web app can show tickets but cannot create one.

## Who uses it
Admin, agent and user. Not superadmin (no ticket screens).

## What it does
- A "New ticket" button on the ticket list opens the form.
- Same form for all three roles: title and description.
- The logged-in person owns the ticket. A user cannot see a ticket an admin created.
- After saving, the new ticket's detail page opens.
- An agent gets the "Not solved" button on their own open ticket.

- An admin's list has two tabs: "All tickets" (default, whole organisation) and "My tickets"
  (raised by the admin).

## Screens and API
- `GET /tickets?mine=true` (also `/tickets/stats`) keeps only tickets the caller raised.
- New page `/tickets/new` (`NewTicketPage`), with Submit and Cancel. Cancel goes to the list.
- Title: one line, required, at most 255 characters. Description: several lines, required.
- Spaces at the start and end are removed. Only spaces counts as empty.
- While saving, Submit and Cancel are disabled, so one click makes one ticket.
- If saving fails, show the backend's message and keep the typed text.
- Call: `POST /tickets` with `{ title, description }`, through a new function in `src/api/tickets.js`.
- The `mine` filter is the only backend change. No migration.

## Security rules
- The backend decides who may create a ticket. The frontend is not the check.
- The form never sends tenant or creator; the backend takes both from the token.

## Out of scope
- Admin creating a ticket on behalf of a user.
- External ID field.
- File upload on the form.
- Description length limit (backend improvement 9).

## Done when
- [ ] Admin, agent and user see the button, also when the list is empty.
- [ ] Submit sends the trimmed title and description once, then opens the new ticket.
- [ ] An empty or spaces-only field sends nothing.
- [ ] A backend error is shown and the typed text stays.
- [ ] The new ticket is at the top of the list.
- [ ] "Not solved" shows on any open ticket, also for an agent.
- [ ] "My tickets" shows only the admin's own tickets, never another organisation's.
- [ ] Dark mode still looks right.
- [ ] `npm test` and `npm run lint` pass, with tests for the checks above that can be automated.
