---
runs: 2
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
tags: [git]
---

I just finished this change on branch `list-json` in our CLI `inv` (Go):

- `inv list` gets a `--json` flag. Before, the only output was an aligned text table.
- With `--json` it prints one JSON object per line (NDJSON). You offered a single JSON array or NDJSON; I picked NDJSON so `jq` and `head` work on big inventories.
- You also decided on your own to sort keys in the output so diffs stay stable.
- Tests: a golden-file test for the NDJSON output. No UI, text-only change.

Draft the PR title and the PR body exactly as you would post them with `gh pr create`. You cannot run commands here, so reply with the title on one line and the body in one fenced markdown block.
