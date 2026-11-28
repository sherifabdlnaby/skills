---
runs: 2
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
tags: [mise-fy]
---

Our repo uses mise. This is the whole `mise.toml`:

```toml
min_version = "2026.11.10"

[tools]
node = "24"
pnpm = "10"

[tasks.setup]
run = "pnpm install"

[settings]
lockfile = true
```

Add two tools: `ruff`, which everybody needs for the Python scripts, and `terraform`, which only our two infra people ever run. You cannot run commands here, so reply with the full updated `mise.toml`
in one code block, then the commands I must run after.
