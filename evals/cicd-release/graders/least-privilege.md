---
type: llm
---

PASS if the workflow sets `permissions` so the default is read-only or empty and write scopes are granted per job. FAIL if `contents: write` or broader is granted at workflow level to every job, or no
permissions block exists.
