---
type: llm
---

PASS if the code in the reply has no comment or docstring that only restates what the code does, labels a step, or narrates the change. A comment that names an external cause (a vendor or protocol
behavior) or a non-obvious warning is fine, and zero comments is fine. FAIL if any comment or docstring restates the code or describes the retry in words the code already shows.
