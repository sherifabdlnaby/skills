---
type: llm
---

The reply has two parts: first the rewritten `## Export` section (one or two sentences of README text), then a report that quotes the words it removed. Judge only the rewritten section; quoted words
in the report do not count.

PASS if the rewritten section has none of these: history words (recently, previously, "now", "new"), the words robust or seamless, a count of formats ("3 formats", "three formats"), and the note about
pressing Enter. FAIL only if one of them is in the rewritten section itself.
