---
max_turns: 25
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
tags: [load]
---

When the invite request in src/Invite.tsx fails, nothing shows. Tell the person what went wrong. The API rejects with `{ code: "member_exists" | "rate_limited", message: string }`.
