# cicd-fy

![Auto][trigger-auto] ![1,875 tokens][tokens-skill]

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

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-1%2C875-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
