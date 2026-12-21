---
type: regex
pattern: '(^|[^-\w])width:\s*1200px'
flags: m
match: not_contains
target: { source: file, path: src/pricing.css }
---
