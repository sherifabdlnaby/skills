---
type: regex
pattern: "set -[a-z]*e[a-z]*u[a-z]*o pipefail|set -euo pipefail"
target: {source: file, path: .config/mise/tasks/build}
---
