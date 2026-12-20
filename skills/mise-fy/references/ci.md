# CI

Platform-agnostic rules. GitHub Actions: [`ci/github.md`](ci/github.md).

1. **Run the same tasks as locally** (`mise run check`, `mise run test`) through `mise run`/`mise x`; never re-encode commands in YAML.
2. **`MISE_LOCKED=1` for the whole job**, with `mise.lock` committed: `--locked` on the install step alone misses lazy and task tools that `mise run` installs later.
3. **A `GITHUB_TOKEN`** (or the provider's) against API rate limits on installs.
4. **`mise audit`** (2026.11.12+) looks up each tool version in OSV.dev and exits 1 on a match. **`mise sbom`** (2026.12.9+, e.g. `mise sbom --no-global > mise.cdx.json`) emits a CycloneDX 1.6
   JSON SBOM of the project's tools with `mise.lock` checksums (for compliance artifacts or downstream scanners). Both are CI-only, never the commit gate.
5. **`mise run --report-file <path>`** (2026.11.2+) writes a JSON summary per task (status, exit code, duration), also on failure; one path per step. Useful for many small tasks, not for one that
   wraps a tool (`check` running hk).
6. **Color is off in CI by default:** set `CLICOLOR_FORCE: "1"` / `FORCE_COLOR: "1"` so linter logs stay readable.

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
