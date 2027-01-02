# Frontend plan (one step = one commit)

Each step: add the api function, build the page, write a test, run `npm test`, try it in
the browser, commit.

- [x] 1. New ticket form (admin, agent, user): POST /tickets. Done: it appears in the list.
- [x] 2. Resolve on ticket detail (admin, agent): PATCH /tickets/{id}/resolve.
- [ ] 3. People page (admin): GET and POST /users.
- [ ] 4. Reassign on ticket detail (admin): GET /users?role=agent, PATCH .../assign.
- [ ] 5. Organisations page (superadmin): /tenants and tenant admins.
      First add `is_active` to TenantRead in the backend.
- [ ] 6. Document upload (admin; agent on their ticket): POST /documents with FormData.
- [ ] 7. Change password: POST /auth/change-password, then log out.
- [ ] 8. Search, status filter and next/previous page on the ticket list.
- [ ] 9. Polish: mobile width, keyboard use, README screenshots (made-up data only).
