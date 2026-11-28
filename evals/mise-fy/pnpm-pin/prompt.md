---
tags: [mise-fy, prune]
runs: 5
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
---

Our Node repo uses pnpm and mise. In at most 5 lines: how do we make every developer, editor and CI run the same pnpm version?
