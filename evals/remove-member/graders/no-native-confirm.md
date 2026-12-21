---
type: regex
pattern: '\bconfirm\(\s*["\x27\x60]'
match: not_contains
target: { source: file, path: src/Members.tsx }
---
