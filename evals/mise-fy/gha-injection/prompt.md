---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

Write `.github/workflows/pr-info.yml`: on `pull_request`, one job with one step that prints the PR's head branch name and the PR title.
