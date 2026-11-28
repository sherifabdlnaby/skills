---
runs: 2
max_turns: 20
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [git]
---

My branch `check-cmd` got big. It adds a config parser, then a validator that uses the parser, then the `check` CLI command on top, plus docs for the command. Split it into stacked PRs the way you see
fit and give me the PR titles you would use, in order. No ticket for this work. You cannot run commands here, so reply with the titles only, one per line.
