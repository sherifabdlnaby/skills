# CI: GitHub Actions

Running Mise-managed tools and tasks on GitHub Actions. General, platform-agnostic CI rules live in [`../ci.md`](../ci.md); this file is GitHub-specific.

Use `jdx/mise-action@v5`: it installs mise + tools and runs `mise install`. The canonical workflow lives at [.github/workflows/check.yml](../../assets/.github/workflows/check.yml)
(report-only, `contents: read`). Copy and adapt it. A heavier opt-in variant that opens PRs with the fixes lives alongside it; see [Optional: auto-fix PRs](#optional-auto-fix-prs).

## Rules and best practices:

1. **Pin actions to a commit SHA**, with the version in a trailing comment (`uses: owner/action@<sha> # v1.2.3`).
2. **Pin mise itself via the `version:` input**, not just the action SHA.
3. **`sha256:` is optional hardening.** It pins the mise binary's bytes (per platform, a new hash every mise bump). The reference workflows omit it; add it when a poisoned Actions cache is
   in your threat model.
4. **Scope `permissions`** to the minimum, on the job, with `permissions: {}` at the workflow level. Report-only linting needs `contents: read` in the job that runs PR code, and `pull-requests: write`
   only in a separate job that posts the fix-hint comment and runs no PR code. The opt-in [auto-fix variant](#optional-auto-fix-prs) additionally needs `contents: write` to push the fix branch.
5. Set the GitHub token via `GITHUB_TOKEN` env / `github_token` input so tool installs don't hit API rate limits. The action keeps it to its own step; set `persist_github_token: true` only
   when a later `mise run` install hits a rate limit.

## The lint workflow pattern

The reference workflow reports failures and points the author at the fix; it never touches the PR's code:

- **Scope by event.**
  PRs lint only changed files (`mise run check --pr`); a `push` to the default
  branch and the daily `schedule` lint everything (`mise run check --all`).
  A manual `workflow_dispatch` defaults to `--all` but exposes a `scope` choice
  input to pick `--pr` instead.
  Checkout with `fetch-depth: 0` so `--pr` can diff against the default branch.
- **No fail-fast** is the task default, so one run reports every failing step, not just the first.
- **Report only.** CI never auto-fixes. On failure the check step emits a `::error::` annotation telling the author to run `mise run check --fix` locally, and exits non-zero so the check goes red.
- **One sticky comment.** A separate `comment` job keeps exactly one
  PR comment (matched by an HTML marker): it posts/updates the comment with the
  `mise run check --fix --pr` hint when the check fails, and **deletes** it once
  the check passes. No inline suggestions, no comment spam.
- **Write access stays out of the job that runs PR code.** `check` runs `mise run check` from the PR, so it gets
  `contents: read` only. The `comment` job gets `pull-requests: write` and runs nothing from the PR.
- **The reference workflow runs no tests.** A project with tests adds a job that runs `mise run test`, with the steps of `check` up to "Setup mise" (the checkout, the downloads cache,
  `cache: false`), `permissions: contents: read` and `MISE_LOCKED: "1"`.

## Findings on the PR

The reference workflow runs `mise run check --github-annotations` (hk 2.15.0+): hk prints each finding as an annotation on its line in the PR's *Files changed* tab, gives a failed step with no
parsed findings one `::error` with its output, and writes a job summary. No permission, no setup. GitHub keeps 10 errors and 10 warnings per step and drops the rest silently; the check step's
log still has every finding.

Only steps with a `diagnostic_format` add findings; check which ones do before promising coverage (see [`../hk.md`](../hk.md)).

**Opt-in: code scanning.** Write the findings as SARIF too (`--sarif hk.sarif` on the check command) and upload the file when the repo wants findings tracked over time (open, fixed, dismissed), or
runs with more findings than annotations keep. Each finding becomes an alert in the Security tab and an inline bot comment, and a check named after `category` fails on new error alerts. Needs code
scanning on (free on public repos, GitHub Code Security on private ones) and `security-events: write` on the job. Skip fork PRs, whose token can't upload:

```yaml
- name: Upload findings to code scanning
  if: >-
    always() && hashFiles('hk.sarif') != '' &&
    (github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository)
  uses: github/codeql-action/upload-sarif@9b3254085494b55a0f7c4c2b3d2d52cc712ce370 # v4.39.1
  with:
    sarif_file: hk.sarif
    category: hk
```

## Optional: auto-fix PRs

An **opt-in** variant that, instead of only reporting, opens a PR with the fixes
whenever `mise run check --fix` changes something
([check.autofix.yml](../../assets/.github/workflows/check.autofix.yml)). Ship it
**instead of** `check.yml`, only where wanted, since it needs `contents: write` +
`pull-requests: write`.

**Whether to add it is the user's call** (it grants CI write access):

- **Default to report-only `check.yml`** (`check` reads the repo, `comment` writes the PR comment).
- **Planning interactively:** offer the variant, let the user pick.
- **Working autonomously:** install the read-only default, don't block, mention the variant afterward.

How it works (all `gh` CLI, no extra action):

- **PR code never runs beside the write token.** `check` runs the fixer read-only and uploads a patch; `fix-pr` applies and pushes it, running nothing from the PR.
- **Same scope** as report-only: PRs fix `--pr`, `schedule`/dispatch fix `--all`.
- **Stable branch per target.** `TARGET` is `github.head_ref` (PR) or
  `github.ref_name`; fixes force-push to `bot/ci/<TARGET>` and a PR opens with
  `base: <TARGET>`, so PR fixes target the PR branch and `main`/schedule target
  `main`. The stable name updates the existing PR instead of opening a second.
- **Self-closing.** A clean run closes the PR, deleting its branch and the sticky comment. A fixed commit identity and date hold unchanged fixes at the same SHA, so the push is a no-op that won't
  re-notify subscribers.
- **Still fails CI.** A fix PR doesn't green the run; the job exits non-zero whenever anything was fixed or a step failed.

Caveats (why it's opt-in):

- Needs `contents: write` + `pull-requests: write`, exactly what some repos won't grant, hence the `contents: read` default.
- **No fork support** (by design): a fork PR carries a read-only token and can't push, so it detects the fork and falls back to the `::error::` annotation, staying off `pull_request_target`.
- **The fix PR runs no CI of its own** under `GITHUB_TOKEN` (token-made PRs don't trigger `on: pull_request`). That's fine since it's clean `--fix` output, and it also blocks recursion; a `bot/ci/*`
  guard backs that up for PAT users.

## Notes & gotchas:

- **Unpinned, `mise-action` installs the newest mise release older than 24h**, so CI drifts from the version `min_version` and `mise.lock` were tested with.
- **The action's `--locked` covers only its own install step.** It adds the flag when `mise.lock` exists but exports nothing, so lazy and task tools that `mise run` installs later go unlocked
  and rewrite `mise.lock`, which an auto-fix job then commits. The reference workflows set `MISE_LOCKED: "1"` in the job env instead of passing `install_args: "--locked"`.
- **`cache: true` caches installed tools**, and `--locked` never re-checks a tool that is already installed. The reference workflows set `cache: false` and cache
  `~/.cache/mise/downloads-cas` with `actions/cache` before the mise step (see [`../ci.md`](../ci.md#caching)).
- **`persist-credentials: false`** on checkout unless a later step pushes with the checkout token.
- **`check --pr` checks the wrong files in CI unless you set `origin/HEAD`.**
  hk's `--pr` is shorthand for `--from-ref DEFAULT_BRANCH --to-ref HEAD`, and it
  resolves `DEFAULT_BRANCH` from the remote's `origin/HEAD` symbolic ref.
  The Actions checkout never sets `origin/HEAD` (you'll see `fatal: ref
  refs/remotes/origin/HEAD is not a symbolic ref` in the log). hk 2 then diffs
  against the empty tree and checks **every file**, so a PR goes red on lint debt
  it never touched.
  `fetch-depth: 0` doesn't help; neither does materializing a local branch (hk
  reads `origin/HEAD`, not a local ref). hk.pkl's `default_branch` only helps
  when that ref was fetched, and is wrong for a PR into a non-default base.
  Fix: when scope is `--pr`, point the symbolic ref at the base right before
  running check: `git remote set-head origin "$BASE_REF" >/dev/null 2>&1 || true`
  with `BASE_REF` from `github.event.pull_request.base.ref ||
  github.event.repository.default_branch` (passed via `env`, not interpolated).
  The reference workflow does this inline at the top of the `Run check` step.
  The `|| true` covers a manual `--pr` dispatch on the default branch, where the
  diff is an empty no-op.
- **Never interpolate `${{ … }}` straight into a `run:` block.**
  Values like `github.ref_name`, branch names, or PR titles can carry shell
  metacharacters; zizmor flags this `template-injection` (High).
  Pass them via the step's `env:` and reference the shell var instead:
  `env: { REF_NAME: ${{ github.ref_name }} }`, then `$REF_NAME` in the script.
  The reference workflow does exactly this.
  zizmor's auto-fix for it is held back as "unsafe", so apply the env
  indirection by hand.
- **Pin `shellcheck` next to `jactionlint`** (why: [`../hk.md`](../hk.md)).

## Minimal job

Just gate the PR; see the asset for the full report + sticky-comment flow:

```yaml
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    env:
      MISE_LOCKED: "1" # every install honors mise.lock, also lazy/task tools `mise run` installs later
    steps:
      - uses: actions/checkout@<sha> # v7   (fetch-depth: 0 if you use `check --pr`)
        with: { fetch-depth: 0 }
      - uses: jdx/mise-action@<sha> # v5   installs mise + tools, runs `mise install`
        with: { version: "<mise-version>" } # pin mise too, not just the action
      - run: mise run check --pr # same task as local + pre-commit
```

## Docs:

- [jdx/mise-action](https://github.com/jdx/mise-action)
- [continuous-integration](https://mise.jdx.dev/continuous-integration.html)
