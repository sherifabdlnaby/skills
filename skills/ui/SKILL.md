---
name: ui
description: >
  Load before you build, change, or review anything a person sees or clicks: a screen, a component, a form, a button, a list or a table and its row actions, a chart, a dialog, a toast, styles, or the text, numbers and dates on them.
  Load also for a one-line UI fix and when the request does not say "UI" ("add a loading state", "show the price", "fix the layout"), and after UI work, for the finishing pass or an audit.
  UI built without it is sent back: focus, wait states and data formats break first.
license: MIT
argument-hint: "[audit | finish | states | data | keyboard | copy | visual | motion | widgets | a11y | frontend] [target]"
metadata:
  author: sherifabdlnaby
  version: "0.2.1"
---

# ui

Read the matching page below **before** you plan or act, not after. SKILL.md names the traps; the pages hold the rules, so SKILL.md alone is not enough. Match by what the task touches: a task
that touches several rows reads several pages.

**The last edit is not the end.** After it, always, also for a one-line fix:

1. Open each changed file again, and go through every rule ID of the pages you read, in order.
2. Fix what breaks.
3. End your reply with one line: `UI check: <pages>. Fixed: <what this pass changed, or nothing>. Open: <what still breaks a rule, or nothing>.`

`/ui <mode> [target]` names the page to read; with no mode, pick from the router.

## How rules work

**Rule IDs** (`ST12`, `CP3`): every rule on a page has one, and the two letters name the page. They are for the audit, which goes through a page ID by ID so that no rule is skipped. IDs stay inside
the skill: never write one in a report, a commit, a PR, code, or chat; say the rule in plain words. A new rule takes the next free number of its page, and a retired ID is never reused.

## Router

- **A button, a form submit, anything that loads or saves** (`states`) -> [`states.md`](references/states.md). Traps: a spinner that flashes, a button that changes width or loses focus while it
  works, a table that goes blank on a refetch, a view with only its happy state.
- **Numbers, money, dates, a date picker, a table** (`data`) -> [`data.md`](references/data.md). Traps: a date one day early, `"$" + n.toFixed(2)`, `value ?? 0` for an unknown value, "1 items",
  a sort that a refetch undoes.
- **A dialog, a menu, a shortcut, a selection, a row that can be removed** (`keyboard`) -> [`keyboard.md`](references/keyboard.md). Traps: focus lost on the page body after a close or a delete,
  a hand-built focus trap, a shortcut that fires while the person types.
- **Text on screen** (`copy`) -> [`copy.md`](references/copy.md). Traps: a slogan or a contrast where a plain name belongs, a subtitle under every heading, a raw server error, "Are you sure?", a toast
  after every click.
- **A new screen, a layout, phone sizes, type or color** (`visual`) -> [`visual.md`](references/visual.md). Traps: `100vh` under the mobile toolbar, cards inside cards, a breakpoint at a device
  width, decoration nobody asked for.
- **Any animation, transition, drag, hover menu, or tooltip** (`motion`) -> [`motion.md`](references/motion.md). Traps: an exit that never plays, a menu that grows from nothing, motion that
  ignores the reduced-motion setting, a drag that breaks when the pointer leaves.
- **A chart, a splitter, a rich text editor, a canvas, a media player, AI chat or agent output** (`widgets`) -> [`widgets.md`](references/widgets.md). Trap: a hand-built widget where a library
  exists, and the settings that library needs. Read it also when a chart skill is loaded: that skill sets the look, this page the behavior.
- **Names, contrast, target sizes, announcements** (`a11y`) -> [`accessibility.md`](references/accessibility.md). Traps: an icon button with no name, status by color alone, a 16 px target.
- **URL state, links, images, hydration, performance** (`frontend`) -> [`frontend.md`](references/frontend.md). Traps: a filter lost on reload, a `div` that navigates, an image with no size.

## Always applies

- `UI1` **The project's system first.** Use its tokens, components, and patterns from neighboring screens before a new value or a new component.
- `UI2` **Native element, then the project's primitive library, then build.** Use `<button>`, `<a>`, `<dialog>`, `<details>`, `<select>`, and the `popover` attribute where they meet the need. For a
  widget with a keyboard contract (dialog, menu, combobox, listbox, tabs, tooltip, toast, date picker), use the accessible primitive library the project has (e.g. Radix, React Aria, Base UI, Ark UI,
  Headless UI, Reka UI, Bits UI). Base UI has no `asChild`: it takes `render`. A project with none: propose one before you hand-roll. (why: focus trapping, roving focus, typeahead, Escape layering,
  and screen-reader wiring are where hand-rolled widgets fail.)
- `UI3` **Keyboard is a first-class input.** Every flow works with the keyboard alone.
- `UI4` **Design every state**: loading, empty, error, partial, and long content.
- `UI5` **Less is the default.** Agents over-build UI: a subtitle under every heading, helper text that repeats the label, a toast after every click, a badge or icon on every row, motion that carries
  no information. Each word and element passes the deletion test in [`copy.md`](references/copy.md#noise-first): delete it, and if the person loses nothing they need, it stays deleted. (why: noise
  buries the one line or control the person came for.)
- `UI6` **A control stays focusable and keeps its width while it works**: `aria-busy` and `aria-disabled`, not `disabled`, and a spinner over the label
  ([`states.md`](references/states.md#controls-while-they-work)).
- `UI7` **Never flash, never blank.** No loading indicator under about 300 ms, and a refetch keeps the old content on screen ([`states.md`](references/states.md#waiting)).
- `UI8` **Format through `Intl` with an explicit locale.** Never `new Date("YYYY-MM-DD")` for a calendar day, and an unknown value is not `0` ([`data.md`](references/data.md)).
- `UI9` **UI text** follows [`copy.md`](references/copy.md) and the **coding** skill's rules for text people read.
- `UI10` **Prove it on the render.** Look at the running UI at the sizes it ships, in every state you touched, before you call it done. No way to run it: say so and review the code only. The pass is
  in [Audit and finish](#audit-and-finish).

## Audit and finish

- **Finish a change of more than one component, or review someone's diff** (`finish`) -> [`audit.md`](references/audit.md) at diff scope. The three steps on top are the finish of a smaller one.
- **Audit a screen, a flow, or the app** (`audit`) -> [`audit.md`](references/audit.md) at audit scope: a look at the render, a sweep, a walk through every rule ID of each page in scope, then a report
  by `path:line`.

**When you open the audit page, open a to-do list first**, with your harness's to-do or task tool; with none, write the checklist in the chat. One item for the [look](references/audit.md#look-first),
one for the [sweep](references/audit.md#sweep), and one per page that the scope touches ([the walk](references/audit.md#walk-the-rules)). Close an item only with its proof: a command and its result,
the rule IDs you went through, or why it does not apply. An item you did not do stays open, and the final report names it.

## Unattended

A cron, a trigger, an afk run. Where a rule says propose a library, ask before changing factual copy, or propose a conventions note: build with native elements, keep the copy, write no note,
and put the open call in the final report. An audit of someone else's work reports and edits nothing.

## Compatibility

Assume everything below is present; do not probe for it.

Needs: a way to run and look at the UI (a dev server and the harness's browser or device tools) for the render check.
Hosts: Claude Code yes. Hosts without a browser or device tool: partly (code review only, said in the report).
