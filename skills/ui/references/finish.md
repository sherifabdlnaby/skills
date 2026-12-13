# Finish UI work

Covers: scope, the passes, the report.

The pass after a UI change, or a review of someone's UI change.

## Scope

The UI files and strings in the target you were given, else those in the current diff against the base branch, working tree included. Review what changed and what it touches; leave the rest of
the app alone.

## Passes

1. **Code.** The anti-patterns in [`frontend.md`](frontend.md#anti-patterns) and the names and semantics in [`accessibility.md`](accessibility.md#names-and-semantics), over the changed files.
2. **Keyboard.** The check in [`keyboard.md`](keyboard.md#check).
3. **States.** The check in [`states.md`](states.md#check). A state the code cannot reach is fine; a reachable one with no design is a finding.
4. **Text.** The check in [`copy.md`](copy.md#check): word count, the deletion test, and the tells table, then each changed string against the **coding** skill's Human-facing text rules.
5. **Visual.** The floor and the refuse list in [`visual.md`](visual.md), on the render at each supported size and theme.

Fix findings in your own work. On someone else's change, report them.

## Report

Findings grouped by file, one per line: `path:line: problem. Fix: change`. Then one line each: passes run, passes skipped and why (e.g. no way to run the UI), and the calls left to the person.
