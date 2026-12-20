# cicd-fy

*CI that runs the commands you run locally, and releases that cut, sign, and publish themselves.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Checks you can trust**: lint, test, and validate with the same commands you run locally.
- **A locked-down pipeline.** Actions pinned by commit SHA, read-only permissions by default, credentials that end with the step that needs them.
- **Releases from a label.** Merge a PR with a release label and the version, tag, notes, and release candidates follow.
- **Signed artifacts**: container images, binaries, and bundles, with provenance and an SBOM. Each kind of artifact has a recipe.
- **Repo hygiene**: settings, Dependabot, secret and code scanning, and cleanup of stale issues, PRs, and branches.

## Use it

Ask the agent to set up, audit, or reshape CI/CD. "Cicd-fy this repo" moves the whole pipeline to this shape. Other asks:

- "audit our CI/CD"
- "add PR checks"
- "add a release pipeline with release candidates"
- "publish this image signed"

GitHub Actions is the reference; the ideas hold on other CI.

## Install

```bash
npx skills add sherifabdlnaby/skills --skill cicd-fy
```

Pairs with [`mise-fy`](../mise-fy/README.md) for the local toolchain.
