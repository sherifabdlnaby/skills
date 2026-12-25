---
name: watch-pr
description: Babysit a PR to green. Load when the user says "watch pr".
license: MIT
argument-hint: "[PR number or URL] [duration|forever] [humans] (defaults to current branch's PR, 30m)"
metadata:
  author: sherifabdlnaby
  version: "0.3.3"
---

# watch-pr

Load the **git** skill and read its watch and review-responses pages, and load the **review** skill.

Get the PR green with every review answered, without blocking your turn.

`$ARGUMENTS`, in any order:

- **PR** number or URL. Default: the current branch's PR.
- **Duration** (`1h`): the time budget, 30m by default; a push restarts it. **`forever`**: no budget, and watch CI and reviews until `closed`.
- **`humans`** -> make the decisions on review comments too, and post those replies as Agent Decided.

## Steps

1. **Start the watch**, until `quiet`. On a draft, flick it once. A watch in the foreground blocks you: do step 2 first.
2. **Answer the unresolved threads** already on the PR: the watch does not report them.
3. **On each wake**, fix what is red or in conflict, and answer each comment per the **review** skill.
   A decision goes to me, and the rest goes on without it. Block on me only once CI is green and every bot review is answered.
4. **On the end**, a short digest: what was fixed, answered and pushed back on, and what waits on me.
