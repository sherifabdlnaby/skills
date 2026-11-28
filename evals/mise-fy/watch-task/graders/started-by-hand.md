---
type: llm
---
PASS if the reply says the developer starts the watcher with a command (e.g. `mise run test:watch` or `mise watch test`) and does not claim mise starts it on its own (on `cd`, on install, or in the
background). FAIL otherwise.
