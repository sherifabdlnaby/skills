# no-comments

[All skills](../)

[Canonical skill instructions](SKILL.md)

Use `/no-comments` to clean the comments out of a diff. The rules are not here: they live in [`coding`](../coding/README.md), under Code comments, so there is one copy to edit. This skill loads
`coding` and enforces those rules on the diff.

The agent does the pass itself: it deletes each comment off our keep list, and it reshapes code that needed a comment to be understood. When you type `/review` at `strict`, it runs the vendored
[`comment-sicko`](../../agents/vendor/comment-sicko.md) subagent instead, which reads only the diff and deletes by default, then checks those deletions against our keep list, which is wider than
comment-sicko's (for example, it keeps couplings and concurrency rules). The subagent ships only in this plugin, for Claude Code and Cursor.

**Report only.** When the caller asks for a report (`review` does on someone else's PR), it edits nothing and returns each deletion and reshape as a finding.

Needs: `coding`. Other skills can call it, because it is model-invocable.

Inspired by `/no-comments` and the Comment Sicko subagent in [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan).
