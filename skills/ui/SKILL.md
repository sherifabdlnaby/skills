---
name: ui
description: >
  Load before you build, change, or review a user interface: a screen, a component, a form, a dialog, styles, or the text on them.
  Also load after UI work, for the finishing pass, and for a one-line UI fix: keyboard, focus, and state rules break there first.
license: MIT
argument-hint: "[finish | copy | keyboard | a11y | states | visual | frontend] [target]"
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# ui

## Always applies

- **The project's system first.** Use its tokens, components, and patterns from neighboring screens before a new value or a new component.
- **Native element, then the project's primitive library, then build.** Use `<button>`, `<a>`, `<dialog>`, `<details>`, `<select>`, and the `popover` attribute where they meet the need. For a
  widget with a keyboard contract (dialog, menu, combobox, listbox, tabs, tooltip, toast, date picker), use the accessible primitive library the project has (e.g. Radix, React Aria, Base UI, Ark UI,
  Headless UI, Reka UI, Bits UI). A project with none: propose one before you hand-roll. (why: focus trapping, roving focus, typeahead, Escape layering, and screen-reader wiring are where hand-rolled
  widgets fail.)
- **Keyboard is a first-class input.** Every flow works with the keyboard alone, per [`keyboard.md`](references/keyboard.md).
- **Design every state**: loading, empty, error, partial, and long content, per [`states.md`](references/states.md).
- **Less is the default.** Agents over-build UI: a subtitle under every heading, helper text that repeats the label, a toast after every click, a badge or icon on every row. Each word and
  element passes the deletion test in [`copy.md`](references/copy.md#noise-first): delete it, and if the person loses nothing they need, it stays deleted. (why: noise buries the one line or
  control the person came for.)
- **UI text** follows [`copy.md`](references/copy.md) and the **coding** skill's Human-facing text rules.
- **Prove it on the render.** Look at the running UI at the sizes it ships, in every state you touched, before you call it done. No way to run it: say so and review the code only.

## How to read

Read the matching reference **before** planning or acting, not after; SKILL.md alone is not enough. Read at least one; a task that spans several reads several. A new screen or component usually
reads `visual.md`, `states.md`, and `keyboard.md`.

`/ui <mode> [target]` names the page to read; with no mode, pick from the router by the task.

## Router

**Write or review UI text** (`copy`) -> [`references/copy.md`](references/copy.md) Noise and the deletion test, the tells table (restating subtitles, intros, helper text, happy talk, toasts, filler),
headings, reading the flow, verb and object labels, destructive confirmations, forms, errors, loading, empty states by cause, success, tone by stakes, translation.

**Add keyboard support or shortcuts** (`keyboard`) -> [`references/keyboard.md`](references/keyboard.md) Tab order, focus visibility, return, and trapping, composite widgets and roving focus, Escape
layering, app shortcuts, discoverability, reserved keys, text fields, platform modifiers, shortcut libraries.

**Make it accessible, or audit accessibility** (`a11y`) -> [`references/accessibility.md`](references/accessibility.md)
Native elements and names, ARIA attributes, headings, form errors, live regions, contrast ratios, color-only meaning, reduced motion, hover gating, touch targets, automated pass.

**Handle real data, errors, and edge cases** (`states`) -> [`references/states.md`](references/states.md)
The state list, long and short content, overflow, large lists, RTL and `Intl`, error mapping, form behavior, double submit, concurrency, interrupted gestures.

**Design or restyle: layout, type, color, responsive** (`visual`) -> [`references/visual.md`](references/visual.md)
The floor, defaults to refuse, hierarchy and spacing, type roles and measure, color roles and dark mode, responsive structure, simplify, calm, personality.

**Implement UI in code** (`frontend`) -> [`references/frontend.md`](references/frontend.md)
URL state, links, animation properties, images and media, measuring performance, virtualization, touch and scroll, theming, hydration, anti-patterns.

**Finish or review UI work** (`finish`) -> [`references/finish.md`](references/finish.md)
The pass after a UI change: code, keyboard, states, text, and visual passes over the changed files, then the report.

## Unattended

A cron, a trigger, an afk run. Where a rule says propose a library or ask before changing factual copy: build with native elements, keep the copy, and put the open call in the final report.

## Compatibility

Assume everything below is present; do not probe for it.

Needs: a way to run and look at the UI (a dev server and the harness's browser or device tools) for the render check.
Hosts: Claude Code yes. Hosts without a browser or device tool: partly (code review only, said in the report).
