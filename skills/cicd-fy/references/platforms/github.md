# GitHub Actions notes & gotchas

The GitHub mechanics behind [SKILL.md's `## Always`](../../SKILL.md#always) floor, plus platform gotchas. All demonstrated
in `assets/`; lint the workflows themselves with `arbitre` (covers correctness, security audits, and SHA-pinning in one binary; fall back to `zizmor` + `jactionlint` where `arbitre` isn't available).

## Mechanics

- **Pin**: `uses: owner/action@<40-char-sha> # vX.Y.Z`. `arbitre` checks pinning and updates pins with `arbitre update` (fallback: `pinact` maintains the pins and `zizmor` flags a version comment that
  doesn't match its SHA).
- **Permissions**: top-level `permissions: contents: read` at most (`{}` in the check workflows), widened per job. The job that posts the fix-hint comment adds
  `pull-requests: write` and runs no PR code; the job that runs PR code stays read-only. A release job adds `contents: write` (tag + release).
  Sign/attest/push adds `id-token: write` + `attestations: write` + `packages: write`.
- **Credentials**: `persist-credentials: false` on every checkout; only jobs that push with the checkout
  token (the release tag, the auto-fix branch) keep them, marked `# zizmor: ignore[artipacked]` with the
  reason, on its own line inside the step, never on the pin line (see Gotchas).
- **Concurrency**: PR groups keyed `<name>-${{ github.event.pull_request.number || github.ref }}` with
  `cancel-in-progress: true`; publish groups static with `cancel-in-progress: false`. A required check
  that also runs on `labeled`, `unlabeled` or `edited` keeps its PR group and sets
  `cancel-in-progress: false` too (why: the cancelled check run under [Gotchas](#gotchas)). A workflow
  mixing both events can key the group by `github.event_name`
  (see [`release.yml`](../../assets/.github/workflows/release.yml)).
- **Untrusted input**: pass through `env:` and reference the shell var; never `${{ }}` inside `run:`
  (zizmor `template-injection`; its auto-fix is marked unsafe, apply the indirection by hand). Repo-wide
  exceptions go in `.github/zizmor.yml` with a written justification.
- **Tokens**: feed `GITHUB_TOKEN` to tool installers (mise-action, Trivy DB pulls; also `pinact` if used as fallback) and set
  `GH_TOKEN` for the `gh` CLI, so nothing hits anonymous rate limits. mise-action keeps its token to its
  own install step; set `persist_github_token: true` only when a later `mise run` install hits a rate limit.

## Annotations

Maximize GitHub-native reporting and aggregation across **all** linters and scanners:

- **One-shot across all hk linters.** In GitHub Actions, `hk check` (hk 2.19.0+) annotates every finding
  of a step with a `diagnostic_format` on its line in *Files changed*, with no flag; upload `--sarif hk.sarif`
  via `github/codeql-action/upload-sarif` (`security-events: write`, skip fork PRs) to aggregate all
  linter findings in the GitHub Security tab. For custom steps, emit SARIF/JSON/GCC output and set
  `diagnostic_format` so they join both surfaces.
- **File/line via the tool's own GitHub format** (when not running through hk). Most linters ship one
  (e.g. `ruff --output-format github`, golangci-lint's `github-actions` format); turn it on in CI so
  errors annotate the exact line in the PR diff. Scoping stays in the task; the format flag can be
  CI-only (env-gated).
- **Problem matcher** when the tool has no native format: register a regex matcher with
  `::add-matcher::path/matcher.json` at step start (and `::remove-matcher::` after) to turn plain output
  into file/line annotations.
- **`::error`/`::warning` workflow commands** for hand-rolled steps: `::error file=x,line=1,title=T::msg`
  anchors to code; bare `::error::msg` annotates the run. The check workflows emit the run-level summary
  this way.
- **SARIF upload** for security and supply-chain findings (Trivy in `build-test-scan.yml`, `arbitre`,
  `trivy sbom` on `mise sbom`): they aggregate in the Security tab and annotate PR diffs.

## Gotchas

- **`GITHUB_TOKEN` events don't recurse.** A tag or release created with the workflow token fires no
  other workflow (`on: push: tags`, `on: release` stay silent).
- **Fork PRs get a read-only token** regardless of declared permissions, so label/comment steps 403.
  Detect and skip, or accept the red step; `pull_request_target` lifts it but runs with elevated
  permissions against the base, avoid unless you know exactly why.
- **`pull_request` default types miss `edited`**, so title-regex autolabels go stale on retitle. Add
  `types: [opened, reopened, synchronize, edited]` where labels come from titles (plus
  `labeled, unlabeled` where a job reacts to label changes, like the bump gate/preview).
- **A run cancelled mid-job leaves a cancelled check run** on its commit, and a required check fails on
  it even when a later run of the same check on that commit passes. A burst of events on one commit
  (e.g. Dependabot adds labels right after `opened`) cancels one under `cancel-in-progress: true`, so a
  workflow behind a required check that runs on label or edit events queues. A new commit moves the
  required check to the new head, so a run that it supersedes is safe to cancel.
  A run cancelled while still pending leaves no check run. Read state the job depends on (labels)
  live from the API, not from the event payload: a re-run replays the old payload.
- **One pending run per concurrency group, unless it sets `queue: max`.** By default, on rapid merges a
  superseded queued release run is dropped, not queued behind: its changes still land in the next
  release's notes, but its bump label isn't consumed. Re-run the dropped run from the UI if that bump
  mattered. `queue: max` keeps up to 100 pending runs, but only in a group whose `cancel-in-progress` is
  false or unset.
- **The pin comment is machine-owned; nothing shares its line.** Text appended after `# vX.Y.Z` (a
  `zizmor: ignore[...]`, a note) stops Dependabot's comment rewrite on bump: stale comment, and
  `pinact --verify` fails the line. Suppressions go on their own line inside the finding's span
  (between `name:` and `uses:`, or in the `with:` block); above the step they do nothing.
- **GHCR image names must be lowercase.** `${{ github.repository }}` breaks the push when the owner or
  repo has capitals; hardcode a lowercase image name instead.
- **Release builds use no cache**: `cache: false` on tool setup, and no `cache-from` / `cache-to` on the
  image build. A poisoned cache would taint the artifact (`cache-poisoning` in arbitre and zizmor).

## Check workflows

Notes for [`check.yml`](../../assets/.github/workflows/check.yml) /
[`check.autofix.yml`](../../assets/.github/workflows/check.autofix.yml) (ship one, not both):

- **Report-only** (`check.yml`) needs `contents: read` (the `check` job) + `pull-requests: write` (the `comment` job) and suits any repo: it
  fails with a `::error::` and keeps one sticky marker comment pointing at `mise run check --fix --pr`,
  deleted when green.
- **Auto-fix** (`check.autofix.yml`) additionally needs `contents: write`: fixes force-push to a
  `bot/ci/<target>` branch as a self-closing PR with a frozen commit identity+date, so an unchanged fix
  is a no-op push that doesn't re-notify. It still fails the run: a fix PR doesn't green the check.
  The fixer runs read-only; a second job applies its patch with the write token, running nothing from the PR.
- **No fork support in auto-fix** (by design): fork tokens are read-only, so it detects the fork and
  falls back to the annotation instead of reaching for `pull_request_target`.
- **The fix PR triggers no CI of its own**: `GITHUB_TOKEN`-created PRs don't fire `on: pull_request`
  (same recursion rule as above), which also blocks loops; a `bot/ci/*` guard backs that up for PAT users.
