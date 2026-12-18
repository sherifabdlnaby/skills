# Stacked PRs

Suggest a stack when it fits, and confirm first. Each PR follows [`pr.md`](./pr.md), the `[n/N]` title marker included. Each branch starts from the one below it, and each PR's base is the branch below
it.

`gh stack view --json` says which path you are on: exit 0, this is the stack; exit 2, gh-stack with no stack here yet; an unknown command or exit 9, restack by hand.

**With gh-stack**, load the **gh-stack** skill for the mechanics. These rules win over it:

- Pass names from the skill's Branch rules. `gh stack submit --auto` writes the titles and bodies itself, so finish them per [After `gh stack submit`](#after-gh-stack-submit).
- Restack with `gh stack rebase`, verify each branch with `git range-diff <b>@{1}...<b>`, then `gh stack push`. `gh stack sync` pushes before you can verify: use it only to pull merged state down.
- A conflict (exit 3) stops part-way up, and the branches below are already rewritten: their old tips are `<b>@{1}`.

**By hand**, bottom-up in one turn: rebase each branch onto its new parent (`--onto` when the PR below was merged), verify, force-push and retarget its base. The skill's rebase rules apply to each
one (snapshot `<branch>-bk ORIG_HEAD` on conflicts, `range-diff`, `--force-with-lease`).

## After `gh stack submit`

It opened a draft for each branch and wrote the titles and bodies from the commits. Replace each title (marker included) and body (the skeleton) in one aliased mutation. `--open` would mark existing
drafts ready too.
