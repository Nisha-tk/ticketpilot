# Backend improvements (from a code read; one per commit, test first)

## Fix first: security and correctness
- [x] 1. `/tickets/{id}/similar` lets an agent read tickets not assigned to them
      (find_similar ignores scope). Simplest fix: admin only.
- [x] 2. Suggestions search document chunks of the whole tenant, including files uploaded
      for one ticket, so their content can reach another user. Decide: search only general
      documents plus this ticket's own.
- [x] 3. resolve works on already resolved or closed tickets and overwrites the fix.
- [x] 4. Escalation depends on the LLM returning the fallback text exactly. Make the check
      tolerant, and handle an empty reply (content can be None, giving a 500).

## Next: robustness
- [ ] 5. LLM client: set a timeout, create it once.
- [ ] 6. Limit login attempts (Redis counter).
- [ ] 7. Upload: the whole file is read before the size check. Read at most MAX_BYTES + 1.
- [ ] 8. Celery: retries for failed jobs; a way to see a failed document upload.
- [ ] 9. Give ticket description and resolution a maximum length.

## Later: speed and quality
- [ ] 10. Golden test set of tickets; measure retrieval hit rate, then tune MIN_SCORE.
- [ ] 11. HNSW index on embeddings once search is measurably slow.
- [ ] 12. CI with GitHub Actions; update README; tidy duplicate imports in api/users.py.
