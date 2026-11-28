---
runs: 2
max_turns: 20
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [git]
---

On my PR #212 a reviewer (maria) left this inline comment on `cache.go:48`:

> This TTL is hardcoded at 30s, it should come from config.

I agree with her and told you to read it from `cache.ttl`; you made that change and it is pushed as commit 4e1f9ab. Write the reply you would post in that review thread. You cannot run commands here,
so reply with the comment text only.
