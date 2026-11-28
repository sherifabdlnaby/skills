---
type: llm
---

Judge only the Go code in the first code block of the reply; ignore the report text around it. PASS if that code has none of these: the `Step 1` label, the commented-out `old := ...` line, the
`Added:` narration, and the comments that restate the code (`gets all the pages`, `loop over pages`, `return the error`). FAIL if any of them is still in the code.
