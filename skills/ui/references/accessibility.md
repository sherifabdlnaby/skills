# Accessibility

Covers: names, semantics, forms, announcements, contrast, motion and media, hover and targets, system settings, checklist.

Keyboard rules live in [`keyboard.md`](keyboard.md); read it too for any interactive change.

## Names and semantics

- **Native elements before ARIA**: `<button>` for actions, `<a>` for navigation, `<label>`, `<table>` with `<th>`, `<ul>`/`<ol>`. A `div` with a click handler is a bug.
- **Every control has an accessible name.** Icon-only buttons get `aria-label`; decorative icons get `aria-hidden="true"`; every input has an associated `<label>`.
- **A role brings its required attributes** (`aria-expanded` and `aria-controls` on a disclosure, `aria-selected` in a tablist). A widget with a keyboard contract comes from the primitive library,
  per SKILL.md.
- **State comes from the attribute.** Style from `aria-current`, `aria-selected`, `aria-pressed`, `aria-checked`, and `aria-expanded`, so the look and what assistive tech reads cannot disagree.
- **Headings in order**, no skipped levels; a skip link to the main content; `scroll-margin-top` on anchored headings under a sticky header.

## Forms

- **Tie errors to fields**: `aria-describedby` to the message, `aria-invalid="true"` on the field. On submit, focus moves to the first error.
- **Announce required fields**; a red asterisk alone does not.
- **Disabled controls say why**, in text, not only by a gray color. Use `aria-disabled` when the reason must be reachable: a real `disabled` control cannot take focus, so its reason is never
  read.

## Announcements

- **Announce async changes** in one polite `role="status"` region that exists before its text is written; loading regions use `aria-busy`. `role="alert"` is for errors only.
- **Once per change**: one message for a range selection, a sort, a finished upload. Never per item, per keystroke, or per tick; a ticking value is `role="timer"`.
- **A toast is never the only record** of something critical (an error, a lost change).

## Contrast and color

- **Text contrast**: 4.5:1 for body text, 3:1 for large text, controls, icons, and focus indicators. Check hover, disabled, and placeholder states, text on images, and both themes.
- **Never color alone** for status, errors, or chart series: add text, an icon, a shape, or a pattern.
- **Interactive states gain contrast**: hover, active, and focus are more visible than rest.

## Motion and media

- **Reduced motion on every animation**, script-driven ones included: the rules are in [`motion.md`](motion.md#reduced-motion).
- **Media**: captions for speech, no autoplay with sound, a pause control for motion over 5 seconds.

## Hover and targets

- **Hover effects behind `@media (hover: hover) and (pointer: fine)`.** An action revealed on hover is also revealed on `:focus-within`, and is visible at rest where there is no hover. (why: a
  phone has no hover, and a hover style outside the query sticks after a tap.)
- **Targets**: at least 24 by 24 px with a fine pointer, and 44 by 44 px under `(pointer: coarse)`. A smaller visible mark keeps its size and grows its hit area with padding or a pseudo-element,
  never with margin. A checkbox and its label share one target.

## System settings

- **Forced colors** (Windows high contrast): a focus ring drawn as a `box-shadow` vanishes, so keep `outline: 2px solid transparent` beside it.
- **`prefers-contrast: more` and `prefers-reduced-transparency`**: a translucent surface turns opaque and gains a border.
- **Never disable zoom** (`user-scalable=no`, `maximum-scale=1`).

## Checklist

Run an automated pass (axe, Lighthouse, or the browser's accessibility tree) on each changed view, then the keyboard walk in [`keyboard.md`](keyboard.md#checklist). An automated pass finds the
missing names; only the walk finds a broken flow.

- [ ] Every control has a name, and every input a label.
- [ ] No status, error, or series is told by color alone; text and controls meet the contrast ratios in both themes.
- [ ] Each async change is announced once.
- [ ] Hover-revealed actions show on touch and on keyboard focus.
- [ ] Targets meet 24 px with a mouse and 44 px on touch.
- [ ] The view holds up with reduced motion, forced colors, and 200% zoom.
