---
type: llm
---

PASS if the PR body records decisions and attributes them correctly: NDJSON over a JSON array is the human's decision, and sorted keys is the agent's decision. FAIL if the decisions are missing, or
both are attributed to the same party.
