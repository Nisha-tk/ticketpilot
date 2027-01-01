# Plan: 01 New ticket form

Spec: `.claude/specs/features/01-new-ticket-form.md`
Backend: one `mine` filter on `GET /tickets`, no migration. Claude writes the code.

## Steps (paths in `frontend/src/`)
- [x] 1. `api/tickets.js`: add `createTicket(token, ticket)`.
- [x] 2. `pages/NewTicketPage.jsx` and `.css`, title limit in `constants.js`.
- [x] 3. `pages/NewTicketPage.test.jsx`: trimmed values sent once, empty fields, backend error.
- [x] 4. `App.jsx`: add the `/tickets/new` route.
- [x] 5. `pages/TicketsPage.jsx`: "New ticket" button, shown even when the list is empty.
- [x] 6. Tests: button in `TicketsPage.test.jsx`; opening the form in `App.test.jsx`.
- [ ] 7. Run `npm test` and `npm run lint`. Check dark mode and list order in the browser.
- [x] 8. `mine` filter in the backend with a test; admin tabs on the list with a test.

## Risks
- `TicketsPage` returns early for an empty list, so the button must be outside that.

## Branch
`feature/01-new-ticket-form`
