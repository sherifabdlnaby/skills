# CI: GitHub Actions

Two workflow assets exist: **report-only** ([check.yml](../../assets/.github/workflows/check.yml), the default: fails with annotations and a sticky PR comment telling the author to run
`mise run check --fix`) and **auto-fix PR** ([check.autofix.yml](../../assets/.github/workflows/check.autofix.yml), opt-in: opens/updates a `bot/ci/<target>` PR with fixes). Copy and adapt the
chosen workflow and replace its mise `version:` with the version current at setup time. Both use `jdx/mise-action@v5`, which installs mise and runs `mise install`.

## Rules

1. **Pin every action to a commit SHA** with the version in a trailing comment (`@<sha> # v5.1.0`), and pin mise itself with the action's `version:` input. Unpinned, the action takes the newest
   mise release older than 24h on a cache miss, and keeps an older cached one until its cache expires (up to 30 days).
2. **`MISE_LOCKED: "1"` in the job env.** The action adds `--locked` to its own install only, so tools that `mise run` installs later go unlocked and rewrite `mise.lock`.
3. **`cache: false` on the action, and cache `~/.cache/mise/downloads-cas` with `actions/cache` before it** ([`../ci.md`](../ci.md#caching)): `cache: true` caches installed tools, which
   `--locked` never re-checks.
4. **`permissions: {}` at the workflow level**, the minimum per job. The job that runs PR code gets `contents: read` only; `pull-requests: write` goes to a separate job that runs no PR code.
5. **Tests run in their own job.** `test` runs `mise run test` with the steps of `check` up to "Setup mise", `contents: read` and `MISE_LOCKED`. The `test` task depends on `deps`, so the job installs
   the project's dependencies. A project with no tests deletes the job, and only the job: the `test` task and its push gate stay
   ([Test, build, dev](../reference-setup-and-patterns.md#test-build-dev)).
6. **`persist-credentials: false`** on checkout unless a later step pushes with its token. **`timeout-minutes`** on every job.
7. **`GITHUB_TOKEN`** via env or the `github_token` input; `persist_github_token: true` only when a later `mise run` install hits the rate limit.

## The lint workflow

- **Scope by event:** PRs run `mise run check --pr`; pushes to the default branch and the daily `schedule` run `--all`; `workflow_dispatch` defaults to `--all` with a `scope` input. Checkout with
  `fetch-depth: 0`.
- **`--pr` needs `origin/HEAD`**, which the Actions checkout never sets; hk 2 then diffs against the empty tree and checks every file. Before the check, run
  `git remote set-head origin "$BASE_REF" >/dev/null 2>&1 || true`, with `BASE_REF` from `github.event.pull_request.base.ref || github.event.repository.default_branch` passed through `env`.
- **Report only:** on failure, a `::error::` annotation tells the author to run `mise run check --fix`. A separate `comment` job keeps one sticky PR comment with that hint and deletes it when green.
- **Maximize GitHub-native reporting across all linters:** in GitHub Actions hk annotates each finding of a `diagnostic_format` step on its line in *Files changed* and writes a job summary (hk
  2.19.0+, no flag; a problem matcher of your own then shows them twice), and offer `--sarif hk.sarif` uploaded via `github/codeql-action/upload-sarif` (needs `security-events: write`; skip fork PRs)
  to aggregate all `diagnostic_format` linters in the GitHub Security tab alongside CodeQL and Trivy. Audit `diagnostic_format` coverage per [`../hk.md`](../hk.md#gotchas), and see
  [SBOM and supply-chain layers](../ci.md#sbom-and-supply-chain-layers) for feeding `mise sbom` into Trivy SARIF.

## Optional: auto-fix PRs

[check.autofix.yml](../../assets/.github/workflows/check.autofix.yml) replaces `check.yml` and opens a PR with the `--fix` output on `bot/ci/<target>`. It needs `contents: write` and
`pull-requests: write`, so it is the user's call: default to report-only; offer it when planning interactively; when autonomous, install the default and mention the variant. No fork support, and
the fix PR runs no CI of its own.
