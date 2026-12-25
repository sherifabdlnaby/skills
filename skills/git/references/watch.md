# Watching a PR

React when a PR's CI, reviews or comments change. Never a sleep loop.

A watch has an end, and the end decides what wakes you:

| until    | wakes you                             | ends when                                                         |
| -------- | ------------------------------------- | ----------------------------------------------------------------- |
| `quiet`  | everything below                      | CI is green, no conflict, no review pending, then nothing happens |
| `green`  | a red check, a merge conflict         | CI is green, no conflict                                          |
| `closed` | reviews and comments; CI too if asked | the PR is merged or closed                                        |

A merge, a close, or a used-up time budget ends every watch. Comments already on the PR when it starts do not wake you.

**Use what the harness has to watch a PR** (e.g. a PR-watch tool that wakes you on events). What it does not do is yours: ignore a wake that is not in the table, keep the time budget, and stop the
watch at its end.

**It has nothing?** Run this script as your own background command. It prints only what changed since its last run:

```
python3 <git-skill-dir>/scripts/pr-watch.py watch --pr <N> --repo <OWNER/REPO> --watcher <id> [--max-total <budget s>] --max-wait <s> \
    # and one of
    --until quiet
    --until green --on fail,state
    --until closed [--on review,comment,state]
```

- **Timeouts:** give the command a timeout longer than the budget, up to what the harness allows, and `--max-wait` one minute less than that timeout.
- **Cannot be woken by a background command** (e.g. you are a sub-agent)? Run it in the foreground.
- **Never read the script.** Other flags: [`watch-flags.md`](watch-flags.md).

Its last line starts with `>>` and says what to do. Do it, then run the same command again, until `>> DONE`:

- `FAIL`: a red check or a merge conflict. Fix it (a conflict: rebase), push. The push resets the budget.
- `BOTREVIEW`: an automated review. Answer it, unless the user said not to.
- `QUIET`, or only noise (your own posts, a greeting, label or coverage chatter, a bare LGTM, a known-flaky check): say nothing.
- `UNREAD`: GitHub could not be read. The watch tries again by itself; tell the user only when it stays.
- `STALE`: one line to the user, never a question: `⚠️ PR #42 quiet 22m, 40m of budget left. pending: e2e (queued). My call: keep.`

## Draft PRs

Review bots skip drafts. Waiting for their reviews on one? Flick it once, with the watch running:

```
python3 <git-skill-dir>/scripts/pr-watch.py flick --pr <N> --repo <OWNER/REPO>     # --wip when a human may see the PR
```

It marks the PR ready for some seconds and sets it back, once per head commit. Flick again only when the user says that the repo has a review bot; never guess it from the history.
