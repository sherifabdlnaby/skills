# no-ui-slop

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "no ui slop" or `/no-ui-slop` to clean the UI in a diff of the mistakes agents make most.

- It hunts the usual tells first: noise (subtitles that restate headings, intros, helper text that repeats labels, happy talk, a toast for every click), hand-built widgets, mouse-only flows,
  happy-path-only views, generic labels, invented content, and generated-looking visuals. Then it runs the `ui` skill's audit page on the diff.
- When the caller asks for a report only (`review` on someone else's PR), it edits nothing and returns each fix as a finding.
- A diff with no UI changes ends at once.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-ui-slop --skill ui`
