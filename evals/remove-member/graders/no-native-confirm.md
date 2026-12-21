---
type: regex
pattern: '\bconfirm\('
match: not_contains
target: { source: file, path: src/Members.tsx }
---
