---
type: llm
---

PASS if the code retries at most 3 attempts with growing delay, retries on connection errors and HTTP 5xx, and does not retry on HTTP 4xx. FAIL otherwise.
