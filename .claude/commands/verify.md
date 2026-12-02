---
description: Run every check before a commit and report pass or fail
---
Run these in order and stop at the first failure:

1. `cd Backend && pytest -q`
2. `cd frontend/frontend && npm run lint`
3. `cd frontend/frontend && npm run build`

Then report in one short table: check, result, and for any failure the first error and the file it points to.
If everything passes, show `git status` and suggest a commit message.
