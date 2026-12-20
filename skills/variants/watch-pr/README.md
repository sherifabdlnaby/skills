# watch-pr

[All skills](../../) | [SKILL.md](SKILL.md)

**Use:** `/watch-pr [PR] [duration]`, or say "watch pr", e.g. `/watch-pr 123 1h` or `/watch-pr forever`. No PR means the current branch's; the default is 30 minutes.

- It watches CI, reviews, and comments in the background. It fixes a red check, answers routine review comments, and asks you only when a call needs you.
- It ends when CI is green and the reviews are quiet, the PR merges or closes, or the time runs out. A pushed fix restarts the clock.

Variants: [`watch-pr-ci`](../watch-pr-ci/README.md) watches only CI, [`watch-pr-comments`](../watch-pr-comments/README.md) only reviews.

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

    Watching --> Fixing: EVENT, a red check
    Fixing --> Watching: push, same watcher

    Watching --> Answering: EVENT, a review or comment
    Answering --> Watching: reply, push, same watcher

    Watching --> Done: DONE, the mode's end
    Watching --> Done: DONE, merged or closed
    Watching --> Done: DONE, budget used up
    Done --> [*]: digest
```

| arrow     | watch-pr        | watch-pr-ci | watch-pr-comments       |
| --------- | --------------- | ----------- | ----------------------- |
| Flick     | yes             | no          | yes                     |
| Fixing    | yes             | yes         | no, CI does not wake it |
| Answering | yes             | no          | yes                     |
| mode end  | green and quiet | green       | merge, close, or budget |

</details>

Needs: [`git`](../../git/README.md) and [`review`](../../review/README.md).
