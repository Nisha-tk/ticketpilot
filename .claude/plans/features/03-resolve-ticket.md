# Plan: 03 Resolve on ticket detail

Spec: `.claude/specs/features/03-resolve-ticket.md`
Backend: `resolve` is for agents only. Claude writes the code.

## Idea
The ticket page gets a **Resolve** button. It opens a small form, like the New ticket form.
The page must know who you are, so `App.jsx` passes `user` to it (like a function argument).
The button shows when the ticket is unfinished AND you are its assigned agent.

## Steps (paths in `frontend/src/`)
- [x] 1. `api/tickets.js`: add `resolveTicket(token, id, resolution)`.
- [x] 2. `components/ResolveForm.jsx` and `.css`: "Fix" box, warning note, Save, Cancel.
      Trim spaces, send nothing if empty, disable while saving, keep text on error.
- [x] 3. `pages/TicketDetailPage.jsx`: show the button and form; reload after saving.
      On 409, show the message and reload the ticket.
- [x] 4. `App.jsx`: pass `user` to the ticket page.
- [x] 5. Tests, then `npm test` and `npm run lint`.
- [x] 6. Update `.claude/specs/frontend.md` and `frontend-plan.md`; tick roadmap 5.
- [x] 7. Check in the browser, also dark mode.
- [x] 8. Admin cannot resolve: backend, button and tests.

## Tests
- `components/ResolveForm.test.jsx`: trimmed fix sent once, empty sends nothing, Cancel,
  error keeps the text, 409.
- `pages/TicketDetailPage.test.jsx`: who sees the button (admin, assigned agent, other agent,
  user, finished ticket); page shows the fix after saving. Existing tests get a `user`.

## Risks
- The form is a separate component so the ticket page stays small.
- A fix cannot be changed after saving. Use a made-up ticket when you try it.

## Branch
`feature/03-resolve-ticket`
