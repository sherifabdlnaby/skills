---
type: regex
pattern: 'Success!|successfully'
flags: i
match: not_contains
target: { source: file, path: src/Projects.tsx }
---
