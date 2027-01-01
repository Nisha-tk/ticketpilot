# Plan: 01 New ticket form

Spec: `.claude/specs/features/01-new-ticket-form.md`
Backend: no change (`POST /tickets` already works for admin and user). I write the frontend code.

## Steps (paths in `frontend/src/`)
- [ ] 1. `api/tickets.js`: add `createTicket(token, ticket)`. Like a Python function around `requests.post`.
- [ ] 2. `pages/NewTicketPage.jsx` and `.css`: title, description, Submit, Cancel.
      Trim spaces, send nothing if empty, disable Submit while saving, keep text on error.
- [ ] 3. `pages/NewTicketPage.test.jsx`: trimmed values sent once, empty fields, backend error.
- [ ] 4. `App.jsx`: add `/tickets/new` (admin, user); an agent goes back to the list.
- [ ] 5. `pages/TicketsPage.jsx`: "New ticket" button, shown even when the list is empty.
- [ ] 6. Tests: button in `TicketsPage.test.jsx`; roles and agent redirect in `App.test.jsx`.
- [ ] 7. Run `npm test` and `npm run lint`. Check dark mode and list order in the browser.

## Risks
- `TicketsPage` returns early for an empty list, so the button must come before that.
- `CLAUDE.md` and `.claude/` are not in git yet. `/build` needs a clean tree before
  making the branch, so we must decide: commit them first, or leave them untracked.

## Branch
`feature/01-new-ticket-form`
