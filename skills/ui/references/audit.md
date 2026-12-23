# Audit and finish UI work

Covers: scope, sweep, passes, render check, report, conventions note.

One pass with two scopes. Findings first: fix them in your own work, report them on someone else's.

## Scope

- **Finish** (`finish`): the UI files and strings in the target you were given, else those in the current diff against the base branch, working tree included. Review what changed and what it
  touches; leave the rest of the app alone. **Sibling screens** that show the same pattern and now differ: name them and offer to update them (unattended: list them in the report).
- **Audit** (`audit`): the screen, flow, or app the person named. For more than a few screens, list the routes first and agree the order with the person (unattended: the most used flow first, and
  the report lists what was not covered).

## Sweep

One wide search into a temp file, run from the folder the scope lives in, then read each hit in context. A hit is a lead, not a finding: the search cannot see a component library, a computed style, or
the render.

```sh
rg -n --no-heading -g '*.{tsx,jsx,ts,js,vue,svelte,astro,html,css,scss}' -f - . > "${TMPDIR:-/tmp}/ui-sweep.txt" <<'EOF'
outline(:\s*|-)(none|0)\b
<(div|span|li|td|tr|img)\b[^>]*\bon[Cc]lick
transition(:\s*|-)all\b
\b100vh\b|\bh-screen\b
scale\(0\)|\bscale-0\b
key=\{(i|idx|index)\}
\b(confirm|alert)\(
toLocale(Date|Time)?String\(\)|\.toFixed\(
new Date\(.\d{4}-\d{2}-\d{2}.\)
\?\?\s*0\b
\b(error|err|e)\.message\b
\btitle=
user-scalable=no|maximum-scale=1
Are you sure|Something went wrong|Success!
EOF
```

In order, the patterns point at: a removed focus ring, a clickable non-button, `transition: all`, a full height that ignores the mobile toolbar, an entrance from nothing, an index key, a native
dialog, an unformatted number or date, a plain date parsed as an instant, an unknown value shown as zero, raw error text, a `title` tooltip, blocked zoom, and stock copy.

## Passes

Each topic page ends with a `## Checklist`. Run the checklist of every page the scope touches; a build run runs the ones of the pages it read. A box that does not apply is "n/a" in the report,
never dropped in silence.

1. **Code**: the sweep hits, then the anti-patterns in [`frontend.md`](frontend.md#anti-patterns).
2. **States and waiting**: [`states.md`](states.md#checklist). A state the code cannot reach is fine; a reachable one with no design is a finding.
3. **Data**: [`data.md`](data.md#checklist), where the scope shows numbers, money, dates, or a table.
4. **Keyboard**: [`keyboard.md`](keyboard.md#checklist).
5. **Text**: [`copy.md`](copy.md#checklist), then each changed string against the **coding** skill's rules for text people read.
6. **Accessibility**: [`accessibility.md`](accessibility.md#checklist).
7. **Visual**: [`visual.md`](visual.md#checklist), on the render at each supported size and theme.
8. **Motion**: [`motion.md`](motion.md#checklist), where the scope animates, drags, or opens on hover.
9. **Widgets**: [`widgets.md`](widgets.md#checklist), only where the scope holds one.

## Render check

On each changed view in the browser or device tool, after you exercise it (load, open and close each surface, delete a row, submit with an error):

- **Nothing moved under the person.** The browser's `layout-shift` performance entries (not caused by input) name the nodes that moved; each one is a finding.
- **Focus is not on the page body** after a close, a delete, or a route change (`document.activeElement`).
- **No horizontal scroll at 320 CSS px wide** (`documentElement.scrollWidth` is not larger than the viewport). That width stands in for 400% zoom of a 1280 px window.

No way to run the UI: say so, and mark the passes that need the render as skipped.

## Report

Findings grouped by file, one per line: `path:line: problem. Fix: change`. Then one line each:

- pages read
- checklists run, and the boxes marked "n/a"
- passes skipped and why (e.g. no way to run the UI)
- sibling screens that now differ
- the calls left to the person

## Conventions note

Audit scope only, and only when the project has no written UI conventions. Propose 3 to 5 lines for the project's own agent instructions (`AGENTS.md` or `CLAUDE.md`): the casing per role, the
one word per concept, the formatting helper, the primitive library.

- **Record what the project already does**, never a choice of yours. A role with a split convention is an open call for the person, not a majority vote.
- **Write it only on approval.** No new config file. The text must not mention this skill.
