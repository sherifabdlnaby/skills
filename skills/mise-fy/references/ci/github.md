# CI: GitHub Actions

Two lint workflows exist, take one: **report-only** ([check.yml](../../assets/.github/workflows/check.yml), the default: fails with annotations and a sticky PR comment telling the author to run
`mise run check --fix`) and **auto-fix PR** ([check.autofix.yml](../../assets/.github/workflows/check.autofix.yml), opt-in: opens/updates a `bot/ci/<target>` PR with fixes). A project with tests adds
[test.yml](../../assets/.github/workflows/test.yml) beside it ([the test jobs](#the-test-jobs)). Copy, adapt, and replace the mise `version:` with the version current at setup time. All use
`jdx/mise-action@v5`, which installs mise and runs `mise install`.

## Rules

1. **Pin every action to a commit SHA** with the version in a trailing comment (`@<sha> # v5.1.0`), and pin mise itself with the action's `version:` input. Unpinned, the action takes the newest
   mise release older than 24h on a cache miss, and keeps an older cached one until its cache expires (up to 30 days).
2. **`MISE_LOCKED: "1"` in the job env.** The action adds `--locked` to its own install only, so tools that `mise run` installs later go unlocked and rewrite `mise.lock`.
3. **`cache: false` on the action, and cache `~/.cache/mise/downloads-cas` with `actions/cache` before it** ([`../ci.md`](../ci.md#caching)): `cache: true` caches installed tools, which
   `--locked` never re-checks.
4. **`permissions: {}` at the workflow level**, the minimum per job. The job that runs PR code gets `contents: read` only; `pull-requests: write` goes to a separate job that runs no PR code.
5. **Every `run:` is a `mise run` line or plumbing** ([the same commands](../ci.md#the-same-commands)).
6. **`persist-credentials: false`** on checkout unless a later step pushes with its token. **`timeout-minutes`** on every job.
7. **`GITHUB_TOKEN`** via env or the `github_token` input; `persist_github_token: true` only when a later `mise run` install hits the rate limit.

## The lint workflow

- **Scope by event:** PRs run `mise run check --ci --pr`; pushes to the default branch and the daily `schedule` run `--ci --all`; `workflow_dispatch` defaults to `--all` with a `scope` input. Checkout
  with `fetch-depth: 0`.
- **`--pr` needs `origin/HEAD`**, which the Actions checkout never sets; hk 2 then diffs against the empty tree and checks every file. Before the check, run
  `git remote set-head origin "$BASE_REF" >/dev/null 2>&1 || true`, with `BASE_REF` from `github.event.pull_request.base.ref || github.event.repository.default_branch` passed through `env`.
- **Report only:** on failure, a `::error::` annotation tells the author to run `mise run check --fix`. A separate `comment` job keeps one sticky PR comment with that hint and deletes it when green.
- **Maximize GitHub-native reporting across all linters:** in GitHub Actions hk annotates each finding of a `diagnostic_format` step on its line in *Files changed* and writes a job summary (hk
  2.19.0+, no flag; a problem matcher of your own then shows them twice), and offer `--sarif hk.sarif` uploaded via `github/codeql-action/upload-sarif` (needs `security-events: write`; skip fork PRs)
  to aggregate all `diagnostic_format` linters in the GitHub Security tab alongside CodeQL and Trivy. Audit `diagnostic_format` coverage per [`../hk.md`](../hk.md#gotchas), and see
  [SBOM and supply-chain layers](../ci.md#sbom-and-supply-chain-layers) for feeding `mise sbom` into Trivy SARIF.

## The test jobs

In [test.yml](../../assets/.github/workflows/test.yml), one line of the matrix is one machine, and its `run` goes to `mise run` as it is. The kinds, and what a skipped test means:
[`../tests.md`](../tests.md).

```yaml
include:
  - run: test:unit
  - run: test:integration
    setup: true # runs `mise run setup` first, for the local services
  - run: test:e2e --shard=1/2
    setup: true
  - run: --tool node@22 test:unit
```

- **The matrix lists the kinds of `test:all`**, but a kind that is too slow for a PR (`test:slow`): that one is a job of its own that `test` does not need, with
  `if: ${{ github.event_name == 'schedule' }}` for daily.
- **A project with no tests leaves the file out.** The `test` task and the push hook stay.
- **Require the check `test`, not the matrix lines.** It passes only when every line did, and its name stays when you split a kind. (why: a renamed or removed required check blocks each PR, and a
  check that is skipped counts as passed.) Moving a repo here: keep a job name that a ruleset requires, or name the new one in the report.
- **PRs skip what already passed; the default branch and the daily run test everything**, with `MISE_TASK_CACHE=write-only`: the safety net for a `sources` list that misses a file, and for a flaky
  pass. Not with `--force`, which does not reach a nested `mise run`. The user wants no repeat there either? Their call: say that a wrong skip then stays unnoticed.
- **Split a kind when its tests take longer than the setup**, one line per share. Each machine pays for checkout and install again.
- **Another version** needs its entry in `[tools]` (`node = ["24", "22"]`, the first is the default): one that `mise.lock` lacks fails under `MISE_LOCKED`. **Another version of a package** (React 18
  and 19): a task that takes the version, installs it in a temporary copy of the repo and tests there, so a laptop's checkout stays clean. **Another system**: an `os` on every line,
  `runs-on: ${{ matrix.os }}`, and on macOS the cache paths under `~/Library/Caches/mise`.
- **A merge queue** needs `merge_group:` under `on:`, else the required check never reports. **A job in a container** needs `libnss-myhostname`, else names under `*.localhost` do not resolve.

## Optional: auto-fix PRs

[check.autofix.yml](../../assets/.github/workflows/check.autofix.yml) replaces `check.yml` and opens a PR with the `--fix` output on `bot/ci/<target>`. It needs `contents: write` and
`pull-requests: write`, so it is the user's call: default to report-only; offer it when planning interactively; when autonomous, install the default and mention the variant. No fork support, and
the fix PR runs no CI of its own.
