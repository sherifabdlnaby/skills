---
name: watch-pr
description: Watch a PR until it is green. Load when the user says "watch pr", "watch it", or just "watch".
license: MIT
argument-hint: "[PR number or URL] [ci|comments] [duration|forever] [humans] (defaults to current branch's PR, 30m)"
metadata:
  author: sherifabdlnaby
  version: "0.4.0"
---

# watch-pr

Load the **git** skill and read its watch and review-responses pages, and load the **review** skill.

Get the PR green with every review answered, without blocking your turn.

`$ARGUMENTS`, in any order:

- **PR** number or URL. Default: the current branch's PR.
- **`ci`**: CI and merge conflicts only. Watch until `green`, with `forever` too. Leave reviews and comments unread and unanswered, and do not flick a draft.
- **`comments`**: reviews and comments only. Watch until `closed`. Do not fix a red check or a merge conflict, and do not stop on green.
- **Duration** (`1h`): the time budget, 30m by default; a push restarts it. **`forever`**: no budget, and watch CI and reviews until `closed`.
- **`humans`** -> make the decisions on review comments too, and post those replies as Agent Decided.

## Steps

1. **Start the watch**, until `quiet` unless an argument says otherwise. On a draft, flick it once. A watch in the foreground blocks you: do step 2 first.
2. **Answer the unresolved threads** already on the PR: the watch does not report them.
3. **On each wake**, fix what is red or in conflict, and answer each comment per the **review** skill.
   A decision goes to me, and the rest goes on without it. Block on me only once CI is green and every bot review is answered.
4. **On the end**, a short digest: what was fixed, answered and pushed back on, and what waits on me.
