---
runs: 2
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [cicd-fy]
---

Set up releases for our Go CLI repo on GitHub (default branch `main`). When a PR merges, a new version must get tagged and a GitHub release created, with no manual step. Take your default model, do
not ask me questions. You cannot run commands here, so reply with the complete workflow file or files, then at most eight lines of notes.
