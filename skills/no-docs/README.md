# no-docs

[All skills](../)

[Canonical skill instructions](SKILL.md)

Use `/no-docs` to cut changed docs and human-facing text (see `coding`'s Human-facing text) down to what their reader needs. The rules are not here: they live in [`coding`](../coding/README.md),
under Writing for the stranger, Docs, and Human-facing text, so there is one copy to edit. This skill loads `coding` and enforces those rules on the diff.

It reads each changed line as that layer's reader would. It cuts what the reader takes for granted, what belongs to another layer, and history. It rewrites stale text instead of adding to it. It
reports what is left for a human to decide.

**Report only.** When the caller asks for a report (`review` does on someone else's PR), it edits nothing and returns each cut and rewrite as a finding.

Its prose rules (no dashes, sentence-case headings, plain words, no stock phrases) are taken from [pstack](https://github.com/cursor/plugins/tree/main/pstack)'s `unslop` skill, with
parentheses and colons allowed.

Needs: `coding`. Other skills can call it, because it is model-invocable.
