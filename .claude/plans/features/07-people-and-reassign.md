# Plan: 07 People page and reassign

Order: prove the backend rules, then build the screens one at a time. You write the code and I give hints (or run `/build` and I write it).

## Steps
- [x] 0. Branch `feature/07-people-and-reassign` from an up-to-date `main`. Copy this plan to `.claude/plans/features/`.
- [x] 1. Backend tests in `tests/test_api.py` (plain Python, no app code changes expected):
  - agent, user and superadmin get 403 on `GET /users` and on assign
  - admin cannot add an admin; a sent `tenant_id` of another organisation is ignored
  - another organisation's people are not listed and cannot be assigned
  - reassigning an open ticket makes it in progress; a finished one gives 409
- [x] 2. New `frontend/src/api/users.js` (`listUsers`, `createUser`) and `reassignTicket` in `api/tickets.js`. Like small `requests` wrappers in Python.
- [x] 3. New `pages/PeoplePage.jsx` with test: two lists, loading, empty, error, the 100 limit.
- [x] 4. New `components/AddPersonForm.jsx` with test: button off while saving, typed text kept on error, list reloads on success.
- [x] 5. Route `/people` in `App.jsx` and header link, both admin only. Update their tests.
- [x] 6. New `components/AssignAgent.jsx` with test: current name or "Nobody", picker without the current agent and the creator, "no agent left" message.
- [x] 7. Put it on `TicketDetailPage.jsx` for admins on unfinished tickets. After saving, or on 409, reload the ticket and show any message.
- [x] 8. Update backend and frontend specs, tick roadmap 6.

## Check after each step
- Linux: `uv run pytest` (step 1), `cd frontend && npm test && npm run lint` (steps 2 to 7).

## Risks
- A short password may come back as a general "invalid input" message. The form will also set a minimum length of 8.
- Existing admin tests for the detail page will need `api/users` mocked.
- A new agent takes waiting tickets at once, so ticket owners can change after adding one.
