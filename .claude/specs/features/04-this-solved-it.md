# 04. "This solved it" (roadmap 5a)

## Problem
When the AI answer works, the ticket stays unfinished and an agent may still spend time on it.

## Who uses it
The person who raised the ticket (user, agent or admin), on their own unfinished ticket
(open, escalated or in progress). Nobody else.

## What it does
- After the raiser's Ask AI gives a real answer, the page shows "This solved it".
- Pressing it resolves the ticket, with that answer as the fix.
- The server saves the answer during Ask AI. The browser never sends the fix text.
- Only the raiser's Ask AI saves it, so they confirm what they saw.
- The latest one counts: "no fix" or "more details" replies clear the saved answer.
- A confirmed ticket records that it was solved by the AI answer (needed for 5b).
- If the answer used this ticket's own files, later Ask AI never reuses that fix.

## API and screens
- `POST /tickets/{id}/suggest` also returns whether the answer can be confirmed.
- New `POST /tickets/{id}/confirm-fix`, with no body.
- Database: new ticket fields for these facts, added by an Alembic migration.
- `TicketDetailPage`: the button sits under the answer and is disabled while saving. After
  success the page shows "Resolved" and the fix. Errors show the backend's message.
- On 409 (already finished) the ticket reloads.
- After a page reload the raiser presses Ask AI again to get the button.

## Security rules
- The backend checks the raiser and the tenant: other people who can see the ticket get 403,
  people who cannot see it get 404.
- No saved answer, or a finished ticket: 409.
- The saved answer is not added to the ticket data that the API returns.
- The admin rule changes only here: an admin may confirm the AI answer on a ticket they
  raised, but still cannot write a fix. Update CLAUDE.md.

## Out of scope
- Reopening, undoing or editing a confirmed fix.
- Rating answers, or keeping a history of them.
- Showing "solved by AI" on screen, and the admin numbers (5b).

## Done when
- [ ] A raiser of each role can confirm, from open, escalated and in progress.
- [ ] The fix equals the server's saved answer, even if the request sends other text.
- [ ] Non-raisers get 403 or 404; another tenant gets 404.
- [ ] No answer, a "no fix" or "more details" reply, or a finished ticket gives 409.
- [ ] Someone else's Ask AI does not change the raiser's saved answer.
- [ ] A confirmed fix that used the ticket's own files is never a source for another ticket;
      other confirmed fixes are.
- [ ] The button shows only to the raiser, only after a real answer.
- [ ] The migration runs; `uv run pytest`, `npm test` and `npm run lint` pass.
