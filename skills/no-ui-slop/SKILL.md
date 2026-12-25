---
name: no-ui-slop
description: What not to do in UI. Load when the user says "no ui slop", or when another skill names it.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.1.2"
---

# no-ui-slop

The rules live in the **ui** skill. Load it first and read its audit page: this skill runs that pass at `finish` scope and leads with the mistakes agents make most.

Scope: the UI you were given, else the UI files and strings in the current diff against the base branch, working tree included. A diff with no UI: report "no UI changed" and stop.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each fix as a finding.

1. **Hunt the AI tells first**, across the scope. Noise leads: the ui skill's tells table (copy page), titles that say more than the name of the thing, subtitles that restate headings, intros, helper
   text that repeats labels, happy talk, toasts for every success, and the deletion test on every line that is not a label, a value, or an action. Then the defaults to refuse (visual page), a
   hand-built widget where a native element or the project's primitive library fits, a mouse-only flow, a view with only its happy state, a slogan or a contrast where a plain name belongs ("Less
   noise. More signal."), generic labels ("Submit", "OK", "Something went wrong"), invented content (fake metrics, testimonials, lorem ipsum), and raw values where the project has a token.
2. **Run the ui skill's audit page at `finish` scope** on the same files.
3. **Report**: what you fixed, what you left and why, and the calls left to the person.
