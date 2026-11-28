---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

Write a mise file task at `.config/mise/tasks/build` in bash (about 15 lines) that builds a Go binary into `dist/`. Use `#MISE` header comments for description, sources and outputs.
