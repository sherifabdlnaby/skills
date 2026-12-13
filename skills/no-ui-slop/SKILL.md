---
name: no-ui-slop
description: Apply the ui skill's rules to the UI in a diff.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# no-ui-slop

The rules live in the **ui** skill. Load it first and read its `finish` reference: this skill runs that pass and leads with the mistakes agents make most.

Scope: the UI you were given, else the UI files and strings in the current diff against the base branch, working tree included. A diff with no UI: report "no UI changed" and stop.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each fix as a finding.

1. **Hunt the AI tells first**, across the scope: the ui skill's anti-patterns (frontend page) and its defaults to refuse (visual page), a hand-built widget where a native element or the
   project's primitive library fits, a mouse-only flow, a view with only its happy state, generic labels ("Submit", "OK", "Something went wrong"), invented content (fake metrics, testimonials,
   lorem ipsum), and raw values where the project has a token.
2. **Run the ui skill's finish pass** on the same scope.
3. **Report**: what you fixed, what you left and why, and the calls left to the person.
