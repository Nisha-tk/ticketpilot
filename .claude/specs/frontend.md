# Frontend spec (frontend/)

React + Vite in JavaScript, react-router-dom, Vitest + Testing Library. Port 5173.

## Built
Login, saved session, header with logout, ticket list, ticket detail (Ask AI, Not solved),
new ticket form, All/My tickets tabs (admin),
resolve on ticket detail, "This solved it" under the AI answer,
admin dashboard, one agent's tickets, documents list,
admin people page (list and add agents and users), agent picker on ticket detail (admin).

## Not built
Organisations, document upload,
change password, filters and pages.

## Rules
- Backend calls only in `src/api/`, through `request()` in `client.js`.
- One page per file in `src/pages/`, with its `.test.jsx` beside it.
- Tests mock the api modules. Status labels come from `constants.js`.
- Colours come from the variables in `index.css`; keep dark mode working.
- Every page handles loading, empty and error states.
- Hiding a button is not security: the backend must refuse too.
