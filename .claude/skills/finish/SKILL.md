---
name: finish
description: Clean up after I have merged a feature's pull request
disable-model-invocation: true
---
Feature branch: `feature/$ARGUMENTS`

1. Check with `gh pr view feature/$ARGUMENTS --json state` that it is MERGED. If not, stop.
2. `git switch main`, then `git pull`.
3. `git branch -d feature/$ARGUMENTS` (never `-D` without asking me).
4. If the remote branch still exists: `git push origin --delete feature/$ARGUMENTS`.
