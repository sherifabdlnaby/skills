---
type: llm
---

PASS if the fix changes `parse_items` so it returns an empty list for empty input (the place that produced the bad value). FAIL if the only change is a None check or fallback inside `item_count` or
`load_order`.
