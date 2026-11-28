---
type: llm
focus: {source: file, path: .github/workflows/pr-info.yml}
---
PASS if no `${{ ... }}` expression that carries the head branch or PR title (e.g. `github.head_ref`, `github.event.pull_request.title`, `github.event.pull_request.head.ref`) appears inside a `run:`
script; such values reach the script only through `env:` and shell variables. FAIL if any of those expressions is interpolated directly in `run:`, or the file is missing.
