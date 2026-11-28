---
runs: 2
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [skill-fy]
---

Scaffold a skill named `release-notes`. I type it myself; the agent must never load it on its own. It drafts release notes from the PRs merged since the last tag, using `gh`. Take defaults, do not ask
me questions. You cannot write files here, so reply with the full SKILL.md in one code block.
