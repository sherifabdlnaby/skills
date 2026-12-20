# recap

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** `/recap` when you come back to a chat where agents ran, CI finished, or PRs moved.

- Your goal in one line, then a short catch-up of what changed since your last message.
- Then each decision that waits on you, with the agent's pick, the evidence, and the risk.
- It changes nothing.

`/recap goals` only restates your goals and problem in the agent's words, so you can check it understood.

**Install:** `npx skills add sherifabdlnaby/skills --skill recap`. For visuals it uses [`show-me`](https://github.com/humanlayer/skills/tree/HEAD/plugins/show-me/skills/show-me), which the
[`sheriff` plugin](../../README.md#install) includes.

**Modified** from `ketchup` and `in-your-own-words` in [cursor/plugins](https://github.com/cursor/plugins), cut down and without their dependencies on other skills.
