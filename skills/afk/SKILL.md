---
name: afk
description: Act autonomously while I'm away.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.1.2"
---

# afk

I'm going away and can't answer questions or review. Work the rest of the session to completion under this contract.

## Ceiling

What you may do with nobody watching. A variant loaded with this skill (the **afk-careful** or **afk-yolo** skill) moves it.

- **Allowed:** work you can undo: local edits, commits, branches, pushing a branch.
- **Blocked:** destructive or data-losing actions, deploy/publish, force-push to shared branches, deleting remote data, and replying to people (review comments, issues).

## Ambiguity

- **A question you'd have asked me:** take the most reversible sensible default and log it.
- **Genuinely undecidable, or blocked on the ceiling:** park it and move to the next piece of work.

## Return-to-computer summary

End with a summary for me returning to my computer, in this order:

1. **TL;DR**.
2. **Done**: each judgment call and the alternative not taken.
3. **Not checked**: what you could not verify, and why.
4. **Parked**: needs my decision; include your recommendation.
5. **Look at first**: what to review or unblock first.
6. If applicable, a way for me to test/try out what you built.

Add this summary to your TODOs at the start.
