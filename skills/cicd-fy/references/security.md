# Security

The repo-side security features watching the code and its dependencies: Dependabot (alerts + update
PRs), secret scanning, and code scanning. The concepts (dep vulnerability alerts, automated updates,
leak detection, SAST) port to any forge; the features named are GitHub's. Complements the per-workflow
hardening in [SKILL.md's `## Always`](../SKILL.md#always) and the artifact scan in
[`artifacts/docker.md`](artifacts/docker.md#scan).

## Rules and best practices:

1. **Report-only by default; offer the gates to the user.** Scanners report to the Security tab without
   failing PRs. why: findings in existing code must not brick unrelated work. The blocking upgrades
   (push protection, a dependency-review check failing PRs that add a known-vulnerable dep, CodeQL as a
   required check) are worth having: suggest them, let the user consciously arm each.
2. Version and Deps Upkeep:
   - **Use Dependabot: for alerts, security updates, version updates.** Enable alerts + security
     updates and configure version updates in `.github/dependabot.yml` per ecosystem including `github-actions` itself for action pin upkeep.
   - Renovate is the alternative to Dependabot when its grouping rules or regex managers
     are needed.
   - Regardless of tool you use, make it open PR according to Label taxonomy of the repo (so deps PR don't get auto-closed, etc)..
     check ([`hygiene.md`](hygiene.md)).
3. **Cooldown new releases; group the noise.** `cooldown` (days, settable per semver level) waits out
   the compromised-fresh-release window before adopting a version; `groups` collapse related bumps into
   one PR. why: day-zero adoption is how supply-chain attacks spread, and a flood of single-dep PRs
   gets rubber-stamped, not reviewed.
4. **Secret scanning on; push protection is the strongest gate to suggest.** Scanning alerts after a
   leak; push protection blocks the push itself. why: a secret that reaches a commit is burned
   (revoke and rotate; deleting the commit un-leaks nothing), so the push is the only cheap moment to
   stop it. (A core pattern set is push-blocked by default wherever secret scanning is on.)
5. **Code scanning & GitHub-native aggregation:** start with CodeQL default setup (it picks languages, query suite, and triggers on its own; move to the advanced workflow only for a custom
   build, extra query packs, or path excludes). Maximize GitHub-aggregated reporting across **all** linters and scanners via SARIF upload (`github/codeql-action/upload-sarif`, skipping fork PRs):
   `hk check --sarif hk.sarif` (covers every `diagnostic_format` linter at once), Trivy image scans ([`artifacts/docker.md`](artifacts/docker.md#scan)), `arbitre` (or `zizmor` as fallback), and
   `trivy sbom` when unifying `mise sbom` into the Security tab.

## SBOM and supply-chain layers

Supply-chain scanning and SBOMs have **three distinct layers**. Default to as few tools as possible — favor forge built-ins and standard tools, and use `mise` where it has visibility without
expecting it to cover layers it cannot see:

| Layer                     | What it covers                                                         | Default minimal tool                                                                                                                                                                                                                                       | Boundary                                                                                                          |
| ------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| **1. Toolchain**          | Pinned runtimes, linters, and CLIs in `mise.toml` / `mise.lock`        | **`mise`**: `mise audit` (OSV.dev CVEs) + `mise sbom --no-global > mise.cdx.json` (CycloneDX 1.6 with `mise.lock` checksums)                                                                                                                               | Covers `mise.lock` only; blind to app lockfiles and built artifacts.                                              |
| **2. Project / App deps** | App lockfiles (`package-lock.json`, `uv.lock`, `go.sum`, `Cargo.lock`) | **GitHub built-ins** (Dependency Graph with native SPDX export + Dependabot + `dependency-review-action`); non-GitHub: `trivy fs`                                                                                                                          | Zero extra scanners on GitHub; blind to `mise.lock` and container OS layers.                                      |
| **3. Shipped artifact**   | Built container images or compiled release binaries                    | **Trivy** for Docker images (PR vuln/secret SARIF scan *and* release `spdx-json` SBOM for `actions/attest-sbom`, [`artifacts/docker.md`](artifacts/docker.md)); GoReleaser's built-in **Syft** hook for Go binaries ([`artifacts/go.md`](artifacts/go.md)) | Inspects what actually ships (OS packages + compiled deps); see [`publish.md`](publish.md) for attestation rules. |

- **Unifying into one Security tab (optional):** `mise audit` is enough for most repos. To surface toolchain CVEs in GitHub's Security tab alongside CodeQL and image scans, pipe
  `mise sbom --no-global > mise.cdx.json` into `trivy sbom mise.cdx.json --format sarif` and upload via `upload-sarif` (reuses Trivy; no new tool).

## Notes & gotchas:

- **First enable on an existing repo meets the whole backlog**: expect a burst of alerts and
  security-update PRs; triage before enabling any gate.


## Dependency Review Action

[`dependency-review.yml`](../assets/.github/workflows/dependency-review.yml) is an example of action that reviews the dependency
delta a PR introduces and show vulnerabilities and licenses diff against the dependency graph. Helpful to eliminate vulns being added in.
- **Declarative:** Wire using a config-file, make the file set where it's most intuitive (in .config or in .github depending on where the repo has most related config)
- Shipped `warn-only` + `comment-summary-in-pr: on-failure` (need write access); unless user requested otherwise.
- **License policy: `allow-licenses` / `deny-licenses` are mutually exclusive** (SPDX ids). Derive
  the choice from the repo's own LICENSE.
- **Needs the dependency graph**: default-on for public repos; private repos need GitHub Code
  Security.
