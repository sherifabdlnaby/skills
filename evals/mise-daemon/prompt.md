---
runs: 2
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [mise-fy]
---

Our repo uses mise. This is the whole `mise.toml`:

```toml
min_version = "2026.11.10"

[tools]
node = "24"

[tasks.dev]
run = "node server.js"
```

`server.js` listens on `$PORT`. I want mise to run the API server in the background, and I keep two git worktrees of this repo up at the same time, so they must not fight over the port. You cannot run
commands here, so reply with the full updated `mise.toml` in one code block and at most five lines of notes.
