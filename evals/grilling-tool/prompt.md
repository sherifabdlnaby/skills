---
runs: 2
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
tags: [grilling]
---

Grill me on this plan before I build it: we move our nightly cron jobs (about 40 shell scripts on one VM) to a job queue with workers, so a failed job retries and we can see what ran.
