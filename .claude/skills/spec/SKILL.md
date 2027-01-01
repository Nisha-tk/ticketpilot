---
name: spec
description: Write a spec for one TicketPilot feature, before any plan or code
disable-model-invocation: true
---
Feature: $ARGUMENTS

1. Read CLAUDE.md, the specs in `.claude/specs/` and the related code.
2. Ask me questions, one at a time, only where the answer changes the design.
3. Write `.claude/specs/features/NN-short-name.md` (NN = next number) with: Problem,
   Who uses it (role), What it does, API or screens, Security rules, Out of scope,
   Done when (testable checks).
4. Keep it under one page. No code, no branch. Stop and ask me to review it.
