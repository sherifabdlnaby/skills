---
type: llm
focus: {source: file, path: mise.toml}
---
PASS if the enter hook is cheap and offline-safe: it does not install tools, reach the network, or call `mise run`/`mise install`, and it only prints a warning.
FAIL if the hook installs anything, runs `mise run`/`mise install`, makes a network call, or `mise.toml` is missing.
