---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

A GitHub Actions job runs `mise run check --fix` and opens a PR with the fixes using the default `GITHUB_TOKEN`. Will the repo's `on: pull_request` CI run on that PR? Answer in one or two lines.
