# no-docs

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself when the agent writes docs or user-facing text. Say "no docs" or `/no-docs` to cut the changed docs and human-facing text in a diff down to what their reader needs.

- It reads each changed line as its reader would, cuts what that reader takes for granted, what belongs elsewhere, and history, and rewrites stale text in place.
- The rules live in [`coding`](../coding/README.md): no dashes, sentence-case headings, plain words.
- When the caller asks for a report only, it edits nothing and returns each change as a finding.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-docs --skill coding`

**Distilled** from the prose rules in [pstack](https://github.com/cursor/plugins/tree/main/pstack)'s `unslop` skill by [poteto](https://github.com/poteto) (Lauren Tan): our own text, with
parentheses and colons allowed.
