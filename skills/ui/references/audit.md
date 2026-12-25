# Audit and finish UI work

Covers: scope, look, sweep, the walk through the rules, redesign, report, conventions note.

One pass with two scopes. Findings first: fix them in your own work, report them on someone else's.

## Scope

- **Finish** (`finish`): the UI files and strings in the target you were given, else those in the current diff against the base branch, working tree included. Review what changed and what it
  touches; leave the rest of the app alone. **Sibling screens** that show the same pattern and now differ: name them and offer to update them (unattended: list them in the report).
- **Audit** (`audit`): the screen, flow, or app the person named. For more than a few screens, list the routes first and agree the order with the person (unattended: the most used flow first, and
  the report lists what was not covered).

## Look first

Open the running UI and write down what is wrong before you search the code. (why: a list of search hits anchors the review, and no pattern finds a bad hierarchy or a wrong word.) Step down a long
page half a screen at a time, then exercise it: load, open and close each surface, delete a row, submit with an error.

- **Nothing moved under the person.** Load with the cache off and a slow network, because a fast local run hides every shift. The browser's `layout-shift` entries name the nodes that moved. They mark
  everything within 500 ms of a click as caused by it, so look yourself at what an error line pushes.
- **Every control does something.** Click each one once. One with nothing behind it goes, and the report names it.
- **Focus is not on the page body** after a close, a delete, or a route change (`document.activeElement`).
- **No horizontal scroll at 320 CSS px wide** (`documentElement.scrollWidth` is not larger than the viewport). That width stands in for 400% zoom of a 1280 px window.

No way to run the UI: say so, and mark what needs the render as skipped.

## Sweep

One wide search into a temp file, run from the folder the scope lives in, then read each hit in context. A hit is a lead, not a finding: the search cannot see a component library, a computed style, or
the render, and the project may own the pattern.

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
["\'>][^"\'<>]*(, not | rather than | instead of )[^"\'<>]*["\'<]|\bNo [a-z ]+\. No
, (ensuring|allowing|so you can)\b
href="#"|onClick=\{\(\) => \{\s*\}\}
\bbg-clip-text\b|\buppercase\b|\banimate-(pulse|ping|bounce)\b
\bborder-[ls]-[2-8]\b|border-(left|inline-start):\s*[2-9]px
text-\[(8|9|10)px\]|font-size:\s*(8|9|10)px
EOF
```

In order, the patterns point at: a removed focus ring (KB3), a clickable non-button (KB2), `transition: all` (MO10), a full height that ignores the mobile toolbar (VI44), an entrance from nothing
(MO18), an index key (MO24), a native dialog (CP14), an unformatted number or date (DA1), a plain date parsed as an instant (DA17), an unknown value shown as zero (DA12), raw error text (CP23), a
`title` tooltip (MO33), blocked zoom (AX22), stock copy (CP5), a contrast in a string (CP6), a tail after the fact (CP5), a control with nothing behind it, gradient text, capitals, or a pulse (VI10),
a side stripe (VI10), tiny text (VI31).

## Walk the rules

For each page in scope, go through **every rule ID, in order**, against the code and the render. Its to-do item closes with one line that accounts for the whole range:

```
States: ST1 to ST40. Breaks: ST12, ST19. N/a: ST23 to ST26 (no optimistic update).
```

Then do the page's `## Checklist` on the live UI. It is what to try there, and it does not stand in for the walk.

| Page                                   | In scope when the change or the screen has                                   |
| -------------------------------------- | ---------------------------------------------------------------------------- |
| [`copy.md`](copy.md)                   | text. The **coding** skill's rules for text people read hold as well         |
| [`accessibility.md`](accessibility.md) | anything a person reads or uses                                              |
| [`visual.md`](visual.md)               | layout or style, at each supported size and theme                            |
| [`keyboard.md`](keyboard.md)           | a control                                                                    |
| [`states.md`](states.md)               | anything that loads, saves, or fails. A state the code cannot reach is fine  |
| [`data.md`](data.md)                   | numbers, money, dates, or a table                                            |
| [`motion.md`](motion.md)               | anything that animates, drags, or opens on hover                             |
| [`frontend.md`](frontend.md)           | routes, images, or server rendering                                          |
| [`widgets.md`](widgets.md)             | one of its widgets                                                           |

## Redesign

- **List what the screen holds before you change it**: links, fields, handlers, routes, test hooks. Compare after, and restore or name each one that is gone.
- **Agree the depth first**: fix defects, restyle, or restructure. Unattended: fix defects, and name the rest.

## Report

Worst first, in three groups: blocks the task, hard to use, polish. One finding per line: `path:line: problem. Fix: change`. The same defect in many places is one finding with its count. State the
rule in plain words, never its ID. Then one line each:

- pages walked, and the parts that did not apply
- what was skipped and why (e.g. no way to run the UI)
- sibling screens that now differ
- the calls left to the person

## Conventions note

Audit scope only, and only when the project has no written UI conventions. Propose 3 to 5 lines for the project's own agent instructions (`AGENTS.md` or `CLAUDE.md`): the casing per role, the
one word per concept, the formatting helper, the primitive library.

- **Record what the project already does**, never a choice of yours. A role with a split convention is an open call for the person, not a majority vote.
- **Write it only on approval.** No new config file. The text must not mention this skill.
