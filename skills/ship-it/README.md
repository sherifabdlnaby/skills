# ship-it

*Type `/ship-it`, and the work ends as a merged PR.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Everything [`/pack-it`](../pack-it/README.md) does**, to a PR that passed its gate.
- **Then the merge**, of the exact commit that passed the gate, with the repo's usual merge method. The agent never bypasses a branch rule or a required check.
- **A stop where a person must approve.** In a repo that requires an approval, the agent marks the PR ready, says who can approve, and stops.

## Use it

Type `/ship-it`, with a PR number or URL to ship that PR. Only the typed command starts it: the words "ship it" in a message do nothing, because this is the one skill that merges.

## Install

It needs [`pack-it`](../pack-it/README.md) and the skills that one needs, so install the [`sheriff` plugin](../../README.md#install).

**Modified** from `full-send` in **Theo**'s [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). Our version runs on this repo's own skills.
