# no-comments

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself when the agent writes a comment. Say "no comments" or `/no-comments` to cut the comments in a diff down to what the code cannot say.

- It deletes each comment that is not on [`coding`](../coding/README.md)'s keep list, and reshapes code that needed a comment to be understood.
- It treats a loud comment ("IMPORTANT", "do not remove") as a claim to check, not as a reason to keep it. A claim it cannot check stays, and the report says so.
- When the caller asks for a report only, it edits nothing and returns each change as a finding.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-comments --skill coding`

**Distilled** from `/no-comments` and the Comment Sicko agent in [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan): our own text.
