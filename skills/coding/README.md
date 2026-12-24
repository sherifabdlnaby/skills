# coding

*Small diffs, tests that catch real breaks, and no comment noise, from the first line the agent writes.*

[All skills](../) | [SKILL.md](SKILL.md)

Left alone, an agent adds a helper nobody asked for, guards against cases that never happen, tests its own mocks, and narrates the code in comments. This skill loads before the agent writes or
changes any code, test, comment, or doc, also a one-line fix, and holds every change to one set of rules.

## What you get

- **Small, idiomatic diffs.** The agent uses the helpers that exist, removes what the change makes dead, and asks before it adds code for an unlikely edge case.
- **Fixes at the root.** It fixes the layer that owns the bug, lists other places with the same pattern, and proves the fix on the real command, not only on a passing test.
- **No blind waiting.** The agent waits on the event itself, not on `sleep` and another look.
- **Tests that catch breaks.** Tests go through the public interface with the expected value written out, so they fail when behavior breaks and survive a refactor. Every bug
  fix is seen to fail first, and its test stays only when nothing else would catch the break.
- **Comments only where the code cannot speak**: an external cause, a public contract, or a warning that names what breaks. No narration, no history.
- **Docs for a stranger**: present tense, what the reader would get wrong, the numbers the reader needs, and none that rot.
- **A clean diff before you see it.** Before a PR opens (a draft too), the agent runs [`review`](../review/README.md) on the whole diff, comments and docs included, and the
  full test suite.

## How the rules work

Each rule has an ID (`M1`, `T2`) and a level. The level says who can approve a skip. The agent never approves its own skip, and IDs stay out
of your commits and PRs.

| Level       | Rules                                                                      | A skip needs                                                    |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door | the owner's or a human reviewer's explicit OK; never a yolo run |
| **Default** | `M6`-`M8`, `M10`-`M13`, Tests, `V1`, `V6`, `V7`, `H3`                      | the owner's OK, or a yolo run                                   |
| **Loose**   | `M14`, `M15`, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text   | a stated cost                                                   |

## Use it

Nothing to type. It loads itself before the agent writes code.

## Install

The check before a PR runs `review`, which needs more skills in turn, so install the [`sheriff` plugin](../../README.md#install). For the rules alone:

```bash
npx skills add sherifabdlnaby/skills --skill coding
```

## Credits

**Distilled**: our own rules, written from ideas in [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan) and the comment and docs rules in
[t3code](https://github.com/pingdotgg/t3code).
