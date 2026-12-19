# Stacked PRs

When to stack vs keep a single PR, and when to act without asking: [`SKILL.md#stacked-prs`](../SKILL.md#stacked-prs). Each PR in a stack follows [`pr.md`](./pr.md), including the `[n/N]` title
marker ([`pr.md#title`](./pr.md#title)). Each branch starts from the branch directly below it, and each PR's base is that parent branch.

Two execution modes exist: **gh-stack mode** (when the `gh stack` extension is installed and tracking the stack) and **manual mode** (plain `git` rebase and `gh pr edit --base`). Probe once with
`gh stack view --json`:

- Exit `0`: gh-stack mode, and this is the stack.
- Exit `2`: gh-stack mode, with no stack here yet (`gh stack init`, or `gh stack checkout <pr>` to adopt existing branches).
- Unknown command or exit `9`: manual mode.

## With gh-stack

Load the **gh-stack** skill for the mechanics. These rules win over it:

- Pass names from [`SKILL.md#branch`](../SKILL.md#branch). `gh stack submit --auto` writes titles and bodies itself, so replace them per [After `gh stack submit`](#after-gh-stack-submit).
- Restack with `gh stack rebase`, verify each branch with `git range-diff <b>@{1}...<b>`, then `gh stack push`. `gh stack sync` pushes before you can verify: use it only to pull merged state down.
- A conflict (exit `3`) stops part-way up, and the branches below are already rewritten: their old tips are `<b>@{1}`.

## By hand

Restack bottom-up in one turn: rebase each branch onto its new parent (`--onto` when the PR below was merged), verify each branch with `git range-diff ORIG_HEAD...HEAD` before pushing (even after
a clean rebase), force-push with `--force-with-lease`, and retarget its base (`gh pr edit <num> --base <parent>`). All rebase rules in
[`SKILL.md#rebase-merge-conflicts`](../SKILL.md#rebase-merge-conflicts) apply to each layer, including snapshotting `<branch>-bk ORIG_HEAD` on conflicts.

## After `gh stack submit`

`gh stack submit` opens a draft for each branch and writes titles and bodies from the commits. Replace each title (marker included) and body (the skeleton) in one aliased GraphQL mutation.
`--open` would mark existing drafts ready too.
