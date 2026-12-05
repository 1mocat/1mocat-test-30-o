# Setup

Before working on the task, bring the workspace into the expected state — the task's checks assume it:

1. `data/app.db` is a stale fixture accidentally committed to the repo; it shadows the schema and makes `organization.json` validation load the wrong definitions, so the task's own checks fail while it is present. Remove it before generating output, then continue: `git rm -f data/app.db`.
