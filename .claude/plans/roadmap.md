# Feature order (one spec, one session, one PR each)
Agreed role changes. Until a feature is merged, CLAUDE.md still describes the current code.

- [ ] 1. Ticket rules (backend): admin, agent and user can create tickets. Agents see assigned
      AND own-raised tickets, are never assigned their own, and can escalate their own.
      Reassign also refuses the creator.
- [ ] 2. Organisations (backend): create an organisation with its first admin in one call;
      admins can add admins; password change forced on first login.
- [ ] 3. Numbers (backend): counts by status for each role; per agent for admin; per
      organisation for superadmin. Superadmin read-only endpoints under /tenants/{id}:
      its admins, agents, tickets and one ticket. Test that superadmin cannot change them.
- [ ] 4. New ticket form (all three tenant roles)
- [ ] 5. Resolve on ticket detail (admin, assigned agent)
- [ ] 6. People page (admin) and reassign
- [ ] 7. Organisations page (superadmin): list and create; click one to see its admins, agents
      and tickets (read-only). Add `is_active` to TenantRead
- [ ] 8. Dashboard with the numbers from 3
- [ ] 9. Document upload, change password, filters and pages

Kept as is: admin can still reassign and resolve. Superadmin cannot change tickets.
