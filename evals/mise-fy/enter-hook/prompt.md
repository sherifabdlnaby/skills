---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill]
---

This repo uses mise. Add a `[hooks]` `enter` hook to `mise.toml` that warns the developer when the project's tools are not installed. Write the file.
