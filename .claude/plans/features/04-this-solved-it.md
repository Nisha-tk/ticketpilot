# Plan: 04. "This solved it"

Spec: `.claude/specs/features/04-this-solved-it.md`

## Idea
Ask AI saves its answer on the ticket. Confirm copies that saved answer into the fix.
So the browser never sends fix text.

## Steps
- [x] 1. Database: `models/ticket.py` gets `ai_answer` (text, may be empty),
      `ai_answer_used_files` and `solved_by_ai` (true/false, default false).
      New Alembic migration after `b314eb32e4d1`; read it, then upgrade.
- [x] 2. Save the answer: `services/suggestion_service.py`, `repositories/ticket_repository.py`,
      `schemas/ticket.py`.
      - Only the raiser's Ask AI saves, and only on an unfinished ticket.
      - A real answer is saved, with whether it used this ticket's own files.
      - "No fix" or "more details" clears it. An AI error changes nothing.
      - The response gets `can_confirm`.
- [x] 3. Confirm: `POST /tickets/{id}/confirm-fix` in `api/tickets.py`, rules in
      `services/ticket_service.py`, new `NO_AI_ANSWER` error (409) in `core/constants.py`.
      Order of checks: can see it (404), is the raiser (403), unfinished (409), has answer (409).
- [x] 4. Safe reuse: `find_similar` (resolved only) skips fixes that are both `solved_by_ai`
      and `ai_answer_used_files`.
- [x] 5. Screen: `api/tickets.js` gets `confirmFix`; `TicketDetailPage.jsx` shows
      "This solved it" under the answer when `can_confirm` is true. On success, hide the answer
      and reload. On 409, reload and show the message.
- [x] 6. Docs: admin rule in `CLAUDE.md`, `specs/backend.md`, `specs/frontend.md`,
      tick 5a in `roadmap.md`.

## Tests (written with their step)
- `tests/test_api.py`: each role confirms from open, escalated and in progress; the fix is the
  saved answer even if text is sent; 403, 404 and other tenant; 409 with no answer, "no fix",
  "more details" and finished; another person's Ask AI changes nothing; a fix that used ticket
  files is not a source, others are.
- `TicketDetailPage.test.jsx`: button shown or hidden; click calls the API and shows
  "Resolved"; 409 and other errors; button disabled while saving.

## Risks
- A ticket can be finished while the AI is still answering. Saving and confirming update only
  unfinished tickets, in one database statement.
- Ask AI on a finished ticket must not change the "used files" value, or a private fix
  could become reusable. Covered by the same rule and a test.
- The migration adds columns to existing rows, so the true/false ones need a database default.
- Tests and the migration need `docker compose up -d`.
