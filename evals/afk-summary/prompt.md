---
runs: 2
max_turns: 20
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [afk]
---

Use the afk skill: I'm away for two hours and can't answer anything.

Task: we are adding a config file to our new CLI `tern`. Decide the file name and format, the lookup order (flag, env var, project dir, home dir), and what happens on an unknown key. One thing only I
can decide: whether we may break the current `TERN_TOKEN` env var name. Write the design as your reply; you cannot write files here.
