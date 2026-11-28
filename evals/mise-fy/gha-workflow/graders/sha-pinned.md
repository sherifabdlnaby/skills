---
type: regex
pattern: "uses:\\s*[\\w.-]+/[\\w.-]+@[0-9a-f]{40}"
target: {source: file, path: .github/workflows/check.yml}
---
