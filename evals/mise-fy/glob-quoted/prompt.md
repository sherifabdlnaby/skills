---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
---

Give me the one shell command that runs every mise task in the `test:` namespace (`test:unit`, `test:e2e`, ...). Answer with the command in a code block.
