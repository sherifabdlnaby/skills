# Tools and runtimes

## Adding, changing or removing a tool

1. Use `mise use` / `mise unuse` rather than a hand edit (`mise use` writes to the closest config, which in a nested tree may not be the one you mean). Then re-read `mise.toml` and move the new
   entry into its group. A lazy tool: `mise use 'foo[lazy=true]@1'`, then add `lazy_bins` by hand where needed.
2. **Pin by policy, never floating:** a `>=1.0` tool at the **major** (`node = "24"`); a `0.x` tool at the **minor** (`ruff = "0.15"`); a runtime whose minors break (python) at the minor; a
   Node package manager exactly, matching `packageManager` ([`runtimes/node.md`](runtimes/node.md)). Get it with `mise use <tool>@$(mise latest <tool> | cut -d. -f1)` (`-f1,2` for 0.x).
   **Never `latest`** unless the user asks for it, lockfile or not.
3. Run `mise lock`, and commit `mise.lock` with everything `mise lock --sidecars` lists (e.g. `.mise/locks/`).
4. Check the floor in [SKILL.md](../SKILL.md#always-applies): `min_version` still covers what the config uses, `github.use_git_credentials = true` is set. If `minimum_release_age` is missing,
   suggest it (`"7d"`, above mise's 24h default; months are `6mo`), with `minimum_release_age_excludes` for fast movers. The cutoff can hold a tool below a release that a
   page needs (a key of fnox, hk or pitchfork that is days old): keep that tool's version and give it `minimum_release_age = "0s"`
   (`fnox = { version = "1", minimum_release_age = "0s" }`), and say so in the summary.

**Layout in `[tools]`:** runtimes, then anything else, then linters and formatters, then hk. With more than 6 tools, group them under a one-line comment title. A tool whose purpose isn't obvious
gets a 3–4 word comment on its line. Don't author `.tool-versions`, idiomatic files (`.nvmrc`) or asdf/vfox plugins; keep existing ones only while a migration is underway.

## Lockfile

- Enable it (`lockfile = true`) unless the user said no. Set `lockfile_platforms` to where the project runs (the asset's macOS arm64 + Linux; add `windows-x64` or `linux-x64-musl` only when used).
  The lockfile also backs CI toolchain auditing and SBOMs ([SBOM and supply-chain layers](ci.md#sbom-and-supply-chain-layers)).
- **An existing `mise.lock` is rewritten** by plain installs, `mise use` and the first-run installs of `mise run`/`mise x`; only locked mode (`--locked`, `MISE_LOCKED=1`) leaves it alone. A
  diff after `mise install` belongs in the commit.
- **Locked mode stops on a tool that `mise.lock` lacks** (2026.12.22+): `mise run`, `mise x`, `mise env` and the shims fail, where an older mise took the program from `PATH`. Fix: `mise lock`.
- **The `mise-lock` commit gate** ([assets/.config/hk.pkl](../assets/.config/hk.pkl)) runs `mise lock --check` (2026.11.10+): offline, it fails a `[tools]` change without `mise lock`, for every
  target platform. From 2026.11.12 a platform a tool has no build for goes under `unsupported_platforms`; an older mise fails `--check` on it and drops the list, so keep `min_version` ≥ 2026.11.12
  when it is present.
- **`[tool_config] locked = true`** makes `mise use` fail for a tool not yet locked (`MISE_LOCKED=0` doesn't help): edit `[tools]`, `mise lock`, `mise install`. Suggest it only to a repo that
  wants the friction.
- **`lockfile_version` is versioned.** An older mise fails `install --locked` on a newer revision (4 needs 2026.11.1, 5 needs 2026.11.15), so keep `min_version` and CI's mise at or above the
  writer. mise keeps an existing revision and warns; `mise lock --upgrade` moves it. From revision 2, `npm:`/`pypi:` tools get a dependency lock in `.mise/locks/` (commit it), and a `pypi:` tool
  installs only from wheels for the pinned Python.
- **A misspelled tool option fails the install** (`option … is not used by the <backend> backend`).
- **A locked tool keeps its locked backend** when the registry moves the short name (a warning, or `would change the recorded signer`); `mise backends switch` moves it.

## Backends

Prefer the most verified backend that has the tool:

1. **`packslip`**: the vendor signs a manifest of every artifact; mise pins the signer. Write the registry short name, which picks it when available.
2. **`core`** for runtimes, then **`aqua`** for everything else, then **`github`/`gitlab`**. `ubi:` is gone (2026.11.15): move it to `github:` and `mise lock`.
3. **`http`**: only as safe as the checksum you record (tool stubs).
4. **`cargo`/`npm`/`pypi`/`go`/`gem`**: need the runtime; `pypi:` (not `pipx:`, a separate identity). Only `npm:` verifies provenance (Sigstore; a network that blocks it fails, opt out with
   `npm.provenance = false`) and `pypi:` gets hashes through its lock; the rest have none. Only when the tool ships nowhere else.
5. **`vfox`**: plugin code, attestation only when a tool plugin opts in. Then **`asdf`**, last resort.

Set `disable_backends = ["asdf", "vfox"]` (as the asset does). Suggest, never default, the allowlist `enable_backends = ["core", "packslip", "aqua", "github", …]` (2026.11.10+); it must name
every backend in use, and always `packslip`, or hk and pitchfork fall back to `aqua`.

Runtimes: mise doesn't install project deps; that is the cached `deps` task or the experimental `[deps]` providers ([`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#deps)).

## External services

mise owns user-space client binaries: `docker compose` (`aqua:docker/compose`), `buildx`, `kubectl`, `helm`, `psql`, `hadolint`, `dive`. Let the engine (Desktop, Colima, OrbStack) provide the bare
`docker` CLI, so it can't drift from the daemon. The Docker engine and a cluster are not mise's: declare them as prerequisites in the docs ([`docs.md`](docs.md)) and as `[doctor.checks.<name>]`
([prerequisite checks](reference-setup-and-patterns.md#prerequisite-checks)). Databases and caches the project runs locally are `[daemons]` ([`dev.md`](dev.md)).

## Lazy-install for uncommon tools

A tool only some workflows touch stays out of everyone's `mise install`. All options stay pinned and locked; pick in this order:

1. **Lazy tool (prefer):** `foo = { version = "1", lazy = true }`. A bare `mise install` skips it; the first call installs it. Non-registry backends name commands in `lazy_bins = ["foo"]`.
2. **Task-scoped tool**, when exactly one task needs it: `[tasks.x] tools.foo = "1"`. Several tasks: option 1, or the pins drift.
3. **Tool stub**, for an off-registry binary or one run by path: `mise generate tool-stub ./bin/x --lock` (needs a project config above it; records under `tool-stubs` in `mise.lock`), committed
   and executable (`chmod +x`), with `_.path = ["./bin"]` if needed on `PATH`. Stubs work with any backend (`tool = "github:..."`, `"aqua:..."`, etc.) or per-platform HTTP URLs; generate
   rather than hand-authoring HTTP stubs (re-running appends new platforms without overwriting existing ones).

A tool everyone uses (every pre-commit linter) is a plain entry. Keep lazy tools out of hooks and routine tasks: first use needs the network. Install everything at once (laptop before going
offline, CI image, devcontainer): `mise install --include-lazy --include-task-tools`.
