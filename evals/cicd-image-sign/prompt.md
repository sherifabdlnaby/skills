---
runs: 2
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
tags: [cicd-fy]
---

Our repo is `Acme-Labs/Widget` on GitHub. It has a `Dockerfile` at the root and a release workflow that already creates the tag `1.4.0` style and has a job output `version`.

Write the job (GitHub Actions YAML) that builds the container image, pushes it to GHCR, and signs it so users can verify where it came from. You cannot run commands here, so reply with the YAML in one
code block and at most five lines of notes.
