---
name: afk
description: >
  Keep working on your own while the user is away. Modes: careful (only the obvious work), yolo (decide more yourself), soon (ask questions first).
  Load when the user says they are afk or about to leave ("I'm afk", "afk yolo", "afk soon"). Not in a non-interactive session (a cron, a trigger, a subagent).
license: MIT
argument-hint: "[careful|yolo] [soon [max questions]] (default: standard ceiling, leave now)"
metadata:
  author: sherifabdlnaby
  version: "0.2.0"
---

# afk

I'm going away and can't answer questions or review. Work the rest of the session to completion under this contract.

## Modes

Take the mode from `$ARGUMENTS` or from my words. No mode named: the contract below as it is.

- **`careful`**: prefer local work; pushing a branch to run CI is fine. Park all ambiguity: do only the work with one obvious right answer.
- **`yolo`**: you may also reply to review comments, and babysit the PR until green. The rest of **Blocked** still holds.
- **`soon`**: I can still answer for a while. Read [`soon.md`](references/soon.md) first. It goes with either mode above (`afk soon yolo`).

## Ceiling

What you may do with nobody watching:

- **Allowed:** work you can undo: local edits, commits, branches, pushing a branch.
- **Blocked:** destructive or data-losing actions, deploy/publish, force-push to shared branches, deleting remote data, and replying to people (review comments, issues).

## Ambiguity

- A question you'd have asked me -> take the most reversible sensible default and log it.
- Genuinely undecidable, or blocked on the ceiling -> park it and move to the next piece of work.

## Return-to-computer summary

End with a summary for me returning to my computer, in this order:

1. **TL;DR**.
2. **Done**: each judgment call and the alternative not taken.
3. **Parked**: needs my decision; include your recommendation.
4. **Look at first**: what to review or unblock first.
5. If applicable, a way for me to test/try out what you built.

Remember to add this to your TODOs at the get go.
