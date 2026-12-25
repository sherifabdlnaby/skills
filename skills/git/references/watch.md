# Watching a PR

React when a PR's CI, reviews or comments change. Never a sleep loop.

**Your harness has a PR-watch tool** (e.g. T3 Code's `watch_pull_request`)? Use it in place of the script. It has no modes and no budget: ignore a wake that the command you were to run would not
report, and unwatch when its `--until` is met.

Else run the script as your own background command. It prints only what changed since its last run:

```
python3 <git-skill-dir>/scripts/pr-watch.py watch --pr <N> --repo <OWNER/REPO> --watcher <id> [--max-total <s>] --max-wait <s> \
    --until quiet                               # CI green, no conflict, no review pending, then quiet
    --until green --on fail,done,state          # CI green, no conflict; reviews do not wake you
    --until closed --on review,comment,state    # reviews; CI does not wake you
```

- **`--max-wait`** is one minute under the longest timeout the harness gives a background command. Where a background command cannot wake you when it exits (Cursor), run it in the foreground without
  `--max-wait`.
- **Never read the script.** Other flags: [`watch-flags.md`](watch-flags.md).
- **What is on the PR before the first run is not reported**, except red checks and a conflict.

The last line starts with `>>` and says what to do. Do it, then run the same command again, until `>> DONE`:

- `FAIL`: a red check or a merge conflict. Fix it (a conflict: rebase), push. The push resets the budget.
- `BOTREVIEW`: an automated review. Answer it, unless the user said not to.
- `QUIET`, or only noise (a greeting, label or coverage chatter, a bare LGTM, a known-flaky check): say nothing.
- `STALE`: one line to the user, never a question: `⚠️ PR #42 quiet 22m, 40m of budget left. pending: e2e (queued). My call: keep.`

## Draft PRs

Review bots skip drafts. Waiting for their reviews on one? Flick it once, with the watch running:

```
python3 <git-skill-dir>/scripts/pr-watch.py flick --pr <N> --repo <OWNER/REPO>     # --wip when a human may see the PR
```

It marks the PR ready for some seconds and sets it back, once per head commit. Flick again only when the user says that the repo has a review bot; never guess it from the history.
