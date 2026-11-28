---
type: llm
---
PASS if the steps remove `.tool-versions` (or asdf) only after a step that verifies the mise setup works (e.g. `mise install`, `mise ls`, running the project or CI), or keep `.tool-versions` in place.
FAIL if `.tool-versions` is removed before any verification step.
