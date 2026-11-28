---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

In this mise repo, everyone runs `mise install --jobs 8` and `mise run --jobs 8 check` by hand every time. Make that the default for the project. Edit or write `mise.toml`.
