# ai-disclosure

![Auto][trigger-auto] ![1,543 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

Disclosing AI is etiquette. Sure, "You're absolutely right!" and three em dashes per sentence already gave it away.
What readers can't tell is whether you were behind it, or just said "go handle this for me." Saying how involved you
were is the least you owe the people who spend their time on it. Start with yourself.

**Use:** it loads itself before the agent posts on GitHub as you. It adds one line to every PR, issue, comment, and review reply: the tier, the model, and the thinking effort.

```markdown
Fixed in a1b2c3d.
<sub><sub> ╰</sub> _<sub>🤝 Human Guided: Claude Code · Opus 5.5 (high)</sub>_</sub>
```

## Tiers

- **🤖 Agent Decided.** The agent made the calls. You named the task, at most.
- **📋 Human Planned.** You worked out the plan together; the agent carried it out.
- **🤝 Human Guided.** You settled a decision, and this post carries it.

When in doubt, the agent picks the lower tier, so the line never claims more of you than there was.

## Hook

The hook checks every `gh` post before it runs and blocks the ones without a line, telling the agent why and where the
skill is. No `python3`, no posts: it fails closed. To post without a line, tell the agent; it runs that one command as
`AI_DISCLOSURE=off gh ...`, so the opt-out shows in the command.

## Install

`ai-disclosure@sherif-plugins` on its own, or the `sheriff` plugin, which already has it. Claude Code, Codex, Cursor, and
Antigravity on macOS and Linux, with `python3` 3.9+. `npx skills` gets you the skill without the hook.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-1%2C543-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
