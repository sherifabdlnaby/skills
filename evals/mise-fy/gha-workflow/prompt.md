---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

This repo uses mise: `mise.toml` pins the tools and has a `check` task. Write `.github/workflows/check.yml` that runs `mise run check` on pull requests and on pushes to `main`. Make it production
quality.
