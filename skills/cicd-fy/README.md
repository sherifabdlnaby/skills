# cicd-fy

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** ask it to set up, audit, or reshape CI/CD. "Cicd-fy this repo" moves the whole pipeline to its shape.

- CI runs the same commands you run locally, with tight permissions and pinned actions.
- Releases cut themselves from a merged PR's label; published artifacts are signed, with provenance and an SBOM.
- Example asks: "audit our CI/CD", "add PR checks", "add a release pipeline with release candidates", "publish this image signed".

GitHub Actions is the reference; the ideas hold on other CI. Works with [`mise-fy`](../mise-fy/README.md) for the local toolchain.
