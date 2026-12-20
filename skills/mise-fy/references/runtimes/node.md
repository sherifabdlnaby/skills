# Node

**Goal:** the package manager runs at one version for everyone, Corepack on or off (that state is per Node install, not per project).

1. **Pin pnpm/yarn in `[tools]`** at the version `packageManager` names; with Corepack off there is no other pnpm/yarn.
2. **Set `packageManager` in package.json** to the same version, for every path that goes through a Corepack shim (contributors without mise, editors, CI steps calling Node directly). With the
   field absent, Corepack fetches its own pick from the registry. Plain npm projects set it too: `"packageManager": "npm@<version>"` (`mise x -- npm -v` for the bundled one).
3. **The two pins agree, exactly:** `packageManager` takes an exact version, so the mise pin is exact too, the one exception to the major pin in [`tools.md`](../tools.md). If the field exists, pin
   mise to it; if not, add it.

Add `node_modules/.bin` to `[env] _.path` so project bins run without `npx`. Dependencies install in the cached `deps` task
([`reference-setup-and-patterns.md`](../reference-setup-and-patterns.md#deps)), e.g. `sources = ["package.json", "pnpm-lock.yaml"]`, `outputs = ["node_modules"]`,
`run = "pnpm install --frozen-lockfile"`.
