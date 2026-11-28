---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

This repo uses mise and hk. Add ruff (lint and format) to it: write the `[tools]` entry for `mise.toml` and say in one line whether the repo also needs Python pinned for ruff to run.
