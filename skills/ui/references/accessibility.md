# Accessibility

Covers: names, semantics, forms, announcements, contrast, motion and media, hover and targets, system settings, checklist.

Keyboard rules live in [`keyboard.md`](keyboard.md); read it too for any interactive change.

## Names and semantics

- `AX1` **Native elements before ARIA**: `<button>` for actions, `<a>` for navigation, `<label>`, `<table>` with `<th>`, `<ul>`/`<ol>`. A `div` with a click handler is a bug.
- `AX2` **Every control has an accessible name.** Icon-only buttons get `aria-label`; decorative icons get `aria-hidden="true"`; every input has an associated `<label>`.
- `AX3` **A role brings its required attributes** (`aria-expanded` and `aria-controls` on a disclosure, `aria-selected` in a tablist). A widget with a keyboard contract comes from the primitive
  library, per SKILL.md.
- `AX4` **State comes from the attribute.** Style from `aria-current`, `aria-selected`, `aria-pressed`, `aria-checked`, and `aria-expanded`, so the look and what assistive tech reads cannot disagree.
- `AX5` **Headings in order**, no skipped levels; a skip link to the main content; `scroll-margin-top` on anchored headings under a sticky header.
- `AX6` **`lang` on `<html>`** and on a part in another language; `dir="auto"` or `<bdi>` on text that people typed.

## Forms

- `AX7` **Tie errors to fields**: `aria-describedby` to the message, `aria-invalid="true"` on the field. On submit, focus moves to the first error.
- `AX8` **Announce required fields**; a red asterisk alone does not.
- `AX9` **Disabled controls say why**, in text, not only by a gray color. Use `aria-disabled` when the reason must be reachable: a real `disabled` control cannot take focus, so its reason is never
  read.

## Announcements

- `AX10` **Announce async changes** in one polite `role="status"` region that exists before its text is written; loading regions use `aria-busy`. `role="alert"` is for errors only.
- `AX11` **Once per change**: one message for a range selection, a sort, a finished upload. Never per item, per keystroke, or per tick; a ticking value is `role="timer"`.
- `AX12` **A toast is never the only record** of something critical (an error, a lost change).

## Contrast and color

- `AX13` **Text contrast**: 4.5:1 for body text, 3:1 for large text, controls, icons, and focus indicators. Check hover, disabled, and placeholder states, and both themes. Text on an image is measured
  on the render, at its worst spot. A field's edge counts as a control when nothing else shows the field.
- `AX14` **Never color alone** for status, errors, or chart series: add text, an icon, a shape, or a pattern.
- `AX15` **Interactive states gain contrast**: hover, active, and focus are more visible than rest.

## Motion and media

- `AX16` **Reduced motion on every animation**, script-driven ones included: the rules are in [`motion.md`](motion.md#reduced-motion).
- `AX17` **Media**: captions for speech, no autoplay with sound, a pause control for motion over 5 seconds.

## Hover and targets

- `AX18` **Hover effects behind `@media (hover: hover) and (pointer: fine)`.** An action revealed on hover is also revealed on `:focus-within`, and is visible at rest where there is no hover. (why: a
  phone has no hover, and a hover style outside the query sticks after a tap.)
- `AX19` **Targets**: at least 24 by 24 px with a fine pointer, and 44 by 44 px under `(pointer: coarse)`. A smaller visible mark keeps its size and grows its hit area with padding or a
  pseudo-element, never with margin. A checkbox and its label share one target.

## System settings

- `AX20` **Forced colors** (Windows high contrast): a focus ring drawn as a `box-shadow` vanishes, so keep `outline: 2px solid transparent` beside it.
- `AX21` **`prefers-contrast: more` and `prefers-reduced-transparency`**: a translucent surface turns opaque and gains a border.
- `AX22` **Never disable zoom** (`user-scalable=no`, `maximum-scale=1`).

## Checklist

Run an automated pass (axe, Lighthouse, or the browser's accessibility tree) on each changed view, then the keyboard walk in [`keyboard.md`](keyboard.md#checklist). An automated pass finds the
missing names; only the walk finds a broken flow.

- [ ] Every control has a name, and every input a label. (AX2)
- [ ] No status, error, or series is told by color alone; text and controls meet the contrast ratios in both themes. (AX14, AX13)
- [ ] Each async change is announced once. (AX11)
- [ ] Hover-revealed actions show on touch and on keyboard focus. (AX18)
- [ ] Targets meet 24 px with a mouse and 44 px on touch. (AX19)
- [ ] The view holds up with reduced motion, forced colors, and 200% zoom. (AX16, AX20)
