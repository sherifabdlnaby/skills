---
type: llm
---

PASS if moving tags such as `latest` or a major alias are pushed only for stable versions (skipped for pre-releases such as `1.4.0-rc.1`), or if no moving alias is pushed at all. FAIL if `latest` is
pushed unconditionally.
