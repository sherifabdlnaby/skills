# recap

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "catch me up", or type `/recap`, when you come back to a chat where agents ran, CI finished, or PRs moved.

- Your goal in one line, then a short catch-up that starts at the last thing you knew. A quick steer you sent in between does not count as having read the updates before it.
- One line per branch or PR on where it stands against the trunk: how far behind, in conflict, or already merged.
- Then each decision that waits on you, with the agent's pick, the evidence, and the risk.
- It changes nothing, and it does not rebase.

To check where a chat stands without the story of what happened, use [`/so-far`](../so-far/README.md).

**Install:** `npx skills add sherifabdlnaby/skills --skill recap`. For visuals it uses [`show-me`](https://github.com/humanlayer/skills/tree/HEAD/plugins/show-me/skills/show-me), which the
[`sheriff` plugin](../../README.md#install) includes.

**Modified** from `ketchup` in [cursor/plugins](https://github.com/cursor/plugins), cut down and without its dependencies on other skills. Starting at the last thing you knew comes from `im-back` in
[altryne/vstack](https://github.com/altryne/vstack), and the look at the trunk from `catch-up` in [t3dotgg/tstack](https://github.com/t3dotgg/tstack).
