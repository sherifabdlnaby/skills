# pr-watch flags

Complete CLI contract for `scripts/pr-watch.py` (do not read the script source). Happy-path commands: [`watch.md`](watch.md).

## `watch`

| flag                      | default           | purpose                                                                                                                                                                                                                                |
| ------------------------- | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--pr`                    | current branch PR | PR number or URL                                                                                                                                                                                                                       |
| `--repo`                  | current repo      | `owner/repo` (required if `--pr` is a bare number outside the repo)                                                                                                                                                                    |
| `--watcher`               | `default`         | state namespace; one per concurrent watcher on the same PR                                                                                                                                                                             |
| `--state`                 | derived           | explicit snapshot file path (overrides `--watcher`)                                                                                                                                                                                    |
| `--until`                 | `quiet`           | `green` (CI passed, no merge conflict), `quiet` (CI green + no bot review pending + `--comment-grace` silence), `closed` (merge/close only)                                                                                            |
| `--on`                    | `all`             | comma list from `fail,done,review,comment,state` (`done` = all checks finished, only with `--until closed`; `fail` = red check or merge conflict; `review` = submitted reviews + `BOTREVIEW`; `comment` = conversation + human inline) |
| `--max-total`             | none              | total budget in seconds (persisted per watcher, reset on push, ends with `DONE`)                                                                                                                                                       |
| `--stale-pct` / `--stale` | `30` / `1800`     | quiet threshold before `STALE` (`%` of budget, or seconds without budget; `0` disables)                                                                                                                                                |
| `--max-wait`              | `540`             | per-episode cap in seconds before returning `QUIET` (raise for background shells)                                                                                                                                                      |
| `--comment-grace`         | `120`             | `--until quiet` silence window after green CI before `DONE`                                                                                                                                                                            |

It reads the PR on each GitHub event and at least every 60 seconds. Without GitHub event streams (a preview per account, `gh` 2.105 or later, github.com only) it reads every 60 seconds.

State lives under `$WATCH_STATE_DIR` (or system temp dir), one file per watcher.

## `flick`

| flag             | default  | purpose                                                                  |
| ---------------- | -------- | ------------------------------------------------------------------------ |
| `--pr`, `--repo` | as above | target draft PR                                                          |
| `--hold`         | `10`     | seconds to stay ready before returning to draft                          |
| `--wip`          | off      | prefix `[WIP]` to the title while ready (use when humans may see the PR) |
| `--dry-run`      | off      | print plan without changing PR state                                     |
