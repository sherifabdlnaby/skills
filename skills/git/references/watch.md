# Watching a PR

Wait for a PR's CI, reviews and comments, and react when something changes. Never a sleep loop.

**Your harness has a PR-watch tool** (e.g. T3 Code's `watch_pull_request`)? Use it: it wakes you on events and costs no turns. Only [Draft PRs](#draft-prs) still applies.

Else use `scripts/pr-watch.py` in this skill's folder. **Never open or read `scripts/pr-watch.py`** (it is ~900 lines; this page and [`watch-flags.md`](watch-flags.md) are the complete contract).
Open [`watch-flags.md`](watch-flags.md) only when the three commands below do not fit. It polls and prints only what changed since its last run. One of these three commands fits
almost always:

```
python3 <git-skill-dir>/scripts/pr-watch.py watch --pr <N> --repo <OWNER/REPO> --watcher <id> [--max-total <s>] \
    --until green --on fail,done,state          # green CI, nothing else
    --until quiet                               # green CI, nothing pending, then quiet (default)
    --until closed --on review,comment,state    # reviews, CI is not mine
```

1. **Reviews already on the PR do not show up**: read them first when they matter.
2. **A cheap sub-agent runs the loop** (the cheapest model the harness offers), in the background, so the user can keep talking to you. Where there is none, run `watch` as your own background command.
3. Every run ends with one `>>` line that says what to do. Act on it, then run the same command again with the same `--watcher`, until `>> DONE`.
   - `FAIL`: fix, push, watch again. The push resets the budget.
   - `BOTREVIEW`: an automated review. Answer it by default, unless the user said not to.
   - `STALE`: tell the user in one line and keep watching: `⚠️ PR #42 quiet 22m, 40m of budget left. pending: e2e (queued). My call: keep.` Never block on a question here.

The brief for the sub-agent holds the noise to hold back (known-flaky checks, a reviewer the user handles) and this:

> Run `<the full watch command>`, in the background if your harness keeps that shell alive until it exits (Cursor does not), else in the foreground with the longest tool timeout. The last line starts
> with `>>`.
>
> - `>> QUIET`: run it again.
> - `>> EVENT`: return the lines that need action: a red check, a `BOTREVIEW`, a human who requests changes or asks something, anything you cannot call noise. Hold greetings, label and coverage
>   chatter and a bare LGTM, and run again.
> - `>> STALE` or `>> DONE`: return the line, with what you surfaced and what you held.
>
> Do not read the PR or the diff. Terse, exact names and links.

## Draft PRs

Review bots skip drafts. When you wait for their reviews on a draft, flick it once, at the same time as the watch:

```
python3 <git-skill-dir>/scripts/pr-watch.py flick --pr <N> --repo <OWNER/REPO>     # --wip when a human may see the PR
```

It marks the PR ready for some seconds and sets it back, once per head commit. Flick again only when the user says that the repo has a review bot; never guess it from the history.
