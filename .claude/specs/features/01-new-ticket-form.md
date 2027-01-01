# 01. New ticket form

## Problem
The web app can show tickets but cannot create one.

## Who uses it
Admin and user. Not agent, not superadmin.

## What it does
- A "New ticket" button on the ticket list opens the form.
- Same form for both roles: title and description.
- The logged-in person owns the ticket. A user cannot see a ticket an admin created.
- After saving, the new ticket's detail page opens.

## Screens and API
- New page `/tickets/new` (`NewTicketPage`), with Submit and Cancel. Cancel goes to the list.
- Title: one line, required, at most 255 characters. Description: several lines, required.
- Spaces at the start and end are removed. Only spaces counts as empty.
- While saving, Submit is disabled, so one click makes one ticket.
- If saving fails, show the backend's message and keep the typed text.
- Call: `POST /tickets` with `{ title, description }`, through a new function in `src/api/tickets.js`.
- No backend change.

## Security rules
- The backend already refuses agent and superadmin (403). This stays the real check.
- The frontend hides the button from an agent and sends `/tickets/new` back to the list.
- The form never sends tenant or creator; the backend takes both from the token.

## Out of scope
- Admin creating a ticket on behalf of a user.
- External ID field.
- File upload on the form.
- Description length limit (backend improvement 9).

## Done when
- [ ] Admin and user see the button; agent does not.
- [ ] An agent who types `/tickets/new` lands on the list.
- [ ] Submit sends the trimmed title and description once, then opens the new ticket.
- [ ] An empty or spaces-only field sends nothing.
- [ ] A backend error is shown and the typed text stays.
- [ ] The new ticket is at the top of the list.
- [ ] Dark mode still looks right.
- [ ] `npm test` and `npm run lint` pass, with tests for the checks above that can be automated.
