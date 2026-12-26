# CI

Platform-agnostic rules. GitHub Actions: [`ci/github.md`](ci/github.md).

1. **What CI runs, a laptop runs, no exceptions** ([The same commands](#the-same-commands)).
2. **`MISE_LOCKED=1` for the whole job**, with `mise.lock` committed: `--locked` on the install step alone misses lazy and task tools that `mise run` installs later.
3. **A `GITHUB_TOKEN`** (or the provider's) against API rate limits on installs.
4. **A supply-chain check is a CI gate** ([where a check goes](hk.md#where-a-check-goes)), never a commit or push gate: it needs the network. The asset has `mise audit` (2026.11.12+, OSV.dev); a
   laptop runs it with `mise run check --step mise-audit --all`. `mise sbom` (2026.12.9+, CycloneDX 1.6) writes a file and checks nothing: a task (`mise run sbom`) that a CI step calls. See
   [SBOM and supply-chain layers](#sbom-and-supply-chain-layers).
5. **`mise run --report-file <path>`** (2026.11.2+) writes a JSON summary per task (status, exit code, duration), also on failure; one path per step. Useful for many small tasks, not for one that
   wraps a tool (`check` running hk).
6. **Color is off in CI by default:** set `CLICOLOR_FORCE: "1"` / `FORCE_COLOR: "1"` so linter logs stay readable.

## The same commands

Every check, test, scan and build in CI is one `mise run` line, and that line works as typed on a laptop. A failure in CI is then one command away from a fix, and the setup moves to another CI
provider.

- **Only plumbing stays in the workflow**: checkout, installing mise, caches, uploads, comments, and which machine runs which line. Plumbing never decides whether the code is good.
- **A provider's action that checks, scans or builds breaks the rule.** Put the tool in `[tools]` and call it from a task or a [CI gate](hk.md#where-a-check-goes); the action may still upload the
  result.
- **Variation is a flag or an argument of the task**, never a second script or an `if` in YAML: `test:e2e --shard=1/2`, `--tool node@22 test:unit`
  ([a matrix and shards on GitHub](ci/github.md#the-test-jobs)).
- **What differs in CI is a variable the task reads** (`CI`, `MISE_TASK_CACHE`), so a laptop can set it too: `MISE_TASK_CACHE=write-only mise run test`.
- **`mise run ci` runs it all** on the branch: every check, then every kind of tests.

## Installing mise in CI

Prefer the platform's integration (`jdx/mise-action`), pinned to a commit SHA **and** with its mise `version:` input pinned. Without one, commit an install script rather than hand-rolling
curl and verification: `mise generate install-script -V <version> -w ./bin/mise`, then call `./bin/mise install --locked` etc. It embeds per-platform SHA256s; bump by regenerating. Add
`~/.local/share/mise/shims` to `PATH` only as a fallback for stray bare calls: shims carry no `[env]` and fire no hooks. Avoid `mise activate` in CI.

Tool downloads are verified against `mise.lock` checksums; provenance (cosign, SLSA, attestations) is verified when `mise lock` writes the entry. By default, an installed tool is not re-checked
(experimental `verify_installs` from 2026.12.11 adds tree digests, except `node` and `postinstall` tools), so cache downloads, not tools.

## Caching

Cache `$MISE_CACHE_DIR/downloads-cas` (default `~/.cache/mise/downloads-cas`), keyed on `mise.lock`. With `--locked` a cached download is used only if its hash matches, so a poisoned entry is
fetched again; a cached data dir (`$MISE_DATA_DIR`) holds installed tools that run as they are. `jdx/mise-action`'s `cache: true` caches the data dir: set `cache: false` and cache
`downloads-cas` in a step before it. GitLab:

```yaml
variables:
  MISE_CACHE_DIR: $CI_PROJECT_DIR/.mise-cache
cache:
  key: { files: [mise.lock], prefix: mise-cas- }
  paths: [.mise-cache/downloads-cas]
```

### What else to cache

| What                                | Saves                                    | Who may write it                                                  |
| ----------------------------------- | ---------------------------------------- | ----------------------------------------------------------------- |
| Test passes (`task-artifacts`)      | the install and the run; a few KB        | every run: a PR's cache is not visible to other branches (GitHub) |
| npm's `~/.npm`                      | package downloads                        | every run: `npm ci` checks each package against the lockfile      |
| pnpm's store, `~/.cargo`, `target/` | downloads, and for `target/` the compile | **the default branch only**                                       |

- **cargo and pnpm use a tampered package from their cache**, with `--locked` and `--frozen-lockfile` too. Hence the last row; with `Swatinem/rust-cache`:
  `save-if: ${{ github.ref == 'refs/heads/main' }}`.
- **Add a cache only when the restore beats the download**, measured on the runner. Its docs say that Playwright's browsers are not worth it, others measured a gain: measure too.
- **A release build reads none of these.**

## SBOM and supply-chain layers

Supply-chain scanning and SBOMs have **three distinct layers**. Use as few tools as possible — favor forge built-ins and standard tools, and use `mise` where it actually has visibility (do not
pretend `mise` covers layers it cannot see):

| Layer                     | What it covers                                                         | Default minimal tool                                                                                                                                       | Boundary                                                                     |
| ------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| **1. Toolchain**          | Pinned runtimes, linters, and CLIs in `mise.toml` / `mise.lock`        | **`mise`**: `mise audit` (OSV.dev CVEs) + `mise sbom --no-global > mise.cdx.json` (CycloneDX 1.6 with `mise.lock` checksums)                               | Covers `mise.lock` only; never inspects app lockfiles or built artifacts.    |
| **2. Project / App deps** | App lockfiles (`package-lock.json`, `uv.lock`, `go.sum`, `Cargo.lock`) | **Forge alerts** (GitHub Dependency Graph with native SPDX export + Dependabot); to block a PR, `trivy fs` as a CI gate                                    | Zero extra scanners on GitHub; blind to `mise.lock` and container OS layers. |
| **3. Shipped artifact**   | Built container images or compiled release binaries                    | **Trivy** for Docker images (vuln/secret SARIF scan *and* `spdx-json` SBOM for `actions/attest-sbom`); GoReleaser's built-in **Syft** hook for Go binaries | Inspects what actually ships (OS packages + compiled deps).                  |

- **Unifying into one Security tab (optional):** `mise audit` is enough for most repos. When a project wants toolchain CVEs aggregated in GitHub's Security tab alongside CodeQL and image scans,
  pipe `mise sbom --no-global > mise.cdx.json` into `trivy sbom mise.cdx.json --format sarif` and upload via `github/codeql-action/upload-sarif` (reuses Trivy; no extra tool).
- **Keep `mise.lock` committed** ([`tools.md`](tools.md#lockfile)): both `mise audit` and `mise sbom` rely on resolved versions and checksums from the lockfile.
