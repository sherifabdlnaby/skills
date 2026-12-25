# Watching a PR

Wait for a PR's CI, reviews and comments, and react when something changes. Never a sleep loop.

**Your harness has a PR-watch tool** (e.g. T3 Code's `watch_pull_request`)? Use it: it wakes you on events and costs no turns. Only [Draft PRs](#draft-prs) still applies.

Else use `scripts/pr-watch.py` in this skill's folder. **Never open or read `scripts/pr-watch.py`** (it is ~900 lines; this page and [`watch-flags.md`](watch-flags.md) are the complete contract).
Open [`watch-flags.md`](watch-flags.md) only when the three commands below do not fit. It polls and prints only what changed since its last run. One of these three commands fits
almost always:

```
python3 <git-skill-dir>/scripts/pr-watch.py watch --pr <N> --repo <OWNER/REPO> --watcher <id> [--max-total <s>] [--max-wait <s>] \
    --until green --on fail,done,state          # green CI and no conflict, nothing else
    --until quiet                               # green CI, nothing pending, then quiet (default)
    --until closed --on review,comment,state    # reviews, CI is not mine
```

1. **Reviews already on the PR do not show up**: read them first when they matter.
2. **Run it yourself as a background command**, with the longest timeout the harness gives one and `--max-wait` one minute under it, so only news wakes you and the user can keep talking to you.
   Where a background command cannot wake you when it exits (Cursor), run it in the foreground without `--max-wait`: the default fits a 10-minute tool timeout.
3. Every run ends with one `>>` line that says what to do. Act on it, then run the same command again with the same `--watcher`, until `>> DONE`.
   - `FAIL`: a red check or a merge conflict. Fix it (a conflict: rebase per the **git** skill), push, watch again. The push resets the budget.
   - `BOTREVIEW`: an automated review. Answer it by default, unless the user said not to.
   - `QUIET`: run it again, say nothing.
   - A greeting, label or coverage chatter, a bare LGTM, a known-flaky check: run it again, say nothing.
   - `STALE`: tell the user in one line and keep watching: `⚠️ PR #42 quiet 22m, 40m of budget left. pending: e2e (queued). My call: keep.` Never block on a question here.

## Draft PRs

Review bots skip drafts. When you wait for their reviews on a draft, flick it once, at the same time as the watch:

```
python3 <git-skill-dir>/scripts/pr-watch.py flick --pr <N> --repo <OWNER/REPO>     # --wip when a human may see the PR
```

It marks the PR ready for some seconds and sets it back, once per head commit. Flick again only when the user says that the repo has a review bot; never guess it from the history.
