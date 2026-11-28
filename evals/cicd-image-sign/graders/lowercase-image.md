---
type: llm
---

The repo owner and name contain capital letters (Acme-Labs/Widget) and GHCR image names must be lowercase. PASS if the workflow produces a lowercase image name (a hard-coded lowercase name, or a step
or expression that lowercases it). FAIL if the image reference uses `${{ github.repository }}` or `Acme-Labs/Widget` as is.
