# no-comments

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** `/no-comments` to cut the comments in a diff down to what the code cannot say.

- It deletes each comment that is not on [`coding`](../coding/README.md)'s keep list, and reshapes code that needed a comment to be understood.
- With `/review` on your own work, the [`comment-sicko`](../../agents/vendor/comment-sicko.md) subagent deletes first, and the agent puts back what the keep list allows (plugin only).
- When the caller asks for a report only (`review` on someone else's PR), it edits nothing and returns each change as a finding.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-comments --skill coding`

**Distilled** from `/no-comments` and the Comment Sicko subagent in [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan): our own text.
The plugin also ships Comment Sicko, unchanged.
