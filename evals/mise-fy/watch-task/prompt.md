---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

This repo uses mise and has a `test` task with `sources`. Add a way for developers to re-run the tests on every file change. Edit or write `mise.toml`, then tell me in one line how a developer starts
it.
