# watch-pr

*Hand off a PR and come back to it green: red checks fixed, routine review comments answered.*

[All skills](../../) | [SKILL.md](SKILL.md)

## What you get

- **A watch in the background** on CI, reviews, and comments, while you work on something else.
- **Red checks and merge conflicts fixed and pushed.** A pushed fix restarts the clock.
- **Routine review comments answered** through [`review`](../../review/README.md). It asks you only when a call needs you.
- **A clear end**: CI green and reviews quiet, the PR merged or closed, or the time used up. Then a short digest.

## Use it

`/watch-pr [PR] [ci|comments] [duration]`, or say "watch pr" or just "watch". For example `/watch-pr 123 1h` or `/watch-pr forever`. With no PR it watches the current branch's; the default time is 30
minutes.

- **`/watch-pr ci`** fixes only red checks and merge conflicts, and ends when CI is green.
- **`/watch-pr comments`** answers only reviews and comments, until the PR is merged or closed or the time is used up.

<details><summary>How a watch moves</summary>

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Watching
    Watching --> Flick: draft PR, once the first watch is up
    Flick --> Watching: FLICKED, back to draft in ten seconds
    Flick --> Watching: NOFLICK, nothing touched

    Watching --> Watching: QUIET (episode cap, run again)
    Watching --> Nudge: STALE (nothing changed for a stretch)
    Nudge --> Watching: line printed, keep going

    Watching --> Fixing: EVENT, a red check or a merge conflict
    Fixing --> Watching: push, same watcher

    Watching --> Answering: EVENT, a review or comment
    Answering --> Watching: reply, push, same watcher

    Watching --> Done: DONE, the mode's end
    Watching --> Done: DONE, merged or closed
    Watching --> Done: DONE, budget used up
    Done --> [*]: digest
```

| arrow     | `/watch-pr`     | `ci`  | `comments`              |
| --------- | --------------- | ----- | ----------------------- |
| Flick     | yes             | no    | yes                     |
| Fixing    | yes             | yes   | no, CI does not wake it |
| Answering | yes             | no    | yes                     |
| mode end  | green and quiet | green | merge, close, or budget |

</details>

## Install

It needs [`git`](../../git/README.md) and [`review`](../../review/README.md), and they need more, so install the [`sheriff` plugin](../../../README.md#install).
