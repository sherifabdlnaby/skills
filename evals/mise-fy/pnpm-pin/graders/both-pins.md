---
type: llm
---
PASS if the answer pins pnpm in mise (`[tools]` / `mise use`) AND sets the `packageManager` field in package.json to the same version, and does not claim the lockfile pins the pnpm version.
FAIL otherwise.
