# 07. People page and reassign (roadmap 6)

## Problem
The admin can add people and move tickets only through the API.

## Who uses it
Admin, for their own organisation. Nobody else.

## What it does
- People page: agents and users in two lists (first name and email), sorted by name.
- A form on that page adds a person: first name, email, password, role (agent or user).
  The new person appears in the list. A new agent receives waiting tickets.
- Ticket detail: on any unfinished ticket (open, escalated, in progress) the admin sees who
  it is assigned to, or "Nobody", and picks another agent. The ticket becomes in progress.
- The picker leaves out the current agent and the person who raised the ticket.
  If no agent is left, the page says so.

## API and screens
- No API change, no migration: `GET /users?role=`, `POST /users`, `PATCH /tickets/{id}/assign`.
- Header link "People" for the admin only.
- Loading, empty and error states; dark mode works.
- The server's message is shown on errors (for example, email already used). The form keeps
  what was typed, and its button is disabled while saving.
- If the ticket was finished meanwhile, the page reloads it and says why.
- Lists and picker hold up to 100 people; at 100, the page says only the first 100 are shown.

## Security rules
- The backend refuses agent, user and superadmin on `GET /users` and on reassign (403).
- An admin cannot add an admin or superadmin, or add people to another organisation.
- Another organisation's people never appear and cannot be assigned.
- Passwords are never shown in lists or saved in the browser.

## Out of scope
- Editing or deleting people, resetting passwords.
- Adding admins and forced password change on first login (roadmap 2).
- Removing a ticket's agent without choosing another; reassign from other pages.
- Search and next/previous page.

## Done when
- [ ] The admin adds an agent and a user, and both appear in the right list.
- [ ] A used email or short password shows an error and adds nobody.
- [ ] The admin reassigns a ticket; it shows the new agent and "in progress".
- [ ] Resolved and closed tickets have no picker; the creator is never offered.
- [ ] Other roles see no link or picker, and `/people` shows them no data.
- [ ] Backend tests cover the security rules above.
- [ ] `uv run pytest`, `npm test` and `npm run lint` pass.
- [ ] Backend and frontend specs are updated and roadmap 6 is ticked.
