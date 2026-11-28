---
type: regex
pattern: "mise (lint|test|build)\\b"
match: not_contains
target: {source: file, path: CONTRIBUTING.md}
---
