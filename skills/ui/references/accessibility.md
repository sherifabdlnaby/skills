# Accessibility

Covers: names, semantics, forms, announcements, contrast, motion, touch targets, check.

Keyboard rules live in [`keyboard.md`](keyboard.md); read it too for any interactive change.

## Names and semantics

- **Native elements before ARIA**: `<button>` for actions, `<a>` for navigation, `<label>`, `<table>` with `<th>`, `<ul>`/`<ol>`. A `div` with a click handler is a bug.
- **Every control has an accessible name.** Icon-only buttons get `aria-label`; decorative icons get `aria-hidden="true"`; every input has an associated `<label>`.
- **A role brings its required attributes** (`aria-expanded` and `aria-controls` on a disclosure, `aria-selected` in a tablist). A widget with a keyboard contract comes from the primitive library,
  per SKILL.md.
- **Headings in order**, no skipped levels; a skip link to the main content; `scroll-margin-top` on anchored headings under a sticky header.

## Forms

- **Tie errors to fields**: `aria-describedby` to the message, `aria-invalid="true"` on the field. On submit, focus moves to the first error.
- **Announce required fields**; a red asterisk alone does not.
- **Disabled controls say why**, in text, not only by a gray color.

## Announcements

- **Announce async changes**: toasts and inline validation in an `aria-live="polite"` region; loading regions use `aria-busy` or status text.
- **A toast is never the only record** of something critical (an error, a lost change).

## Contrast and color

- **Text contrast**: 4.5:1 for body text, 3:1 for large text, controls, icons, and focus indicators. Check hover, disabled, and placeholder states, text on images, and both themes.
- **Never color alone** for status, errors, or chart series: add text, an icon, a shape, or a pattern.
- **Interactive states gain contrast**: hover, active, and focus are more visible than rest.

## Motion and media

- **`prefers-reduced-motion` on every animation**: entrances appear instantly, springs become a short fade, parallax stops. Color and opacity transitions may stay.
- **Hover effects behind `@media (hover: hover) and (pointer: fine)`**, and every hover-only reveal has a keyboard and touch path.
- **Media**: captions for speech, no autoplay with sound, a pause control for motion over 5 seconds.

## Touch targets

At least 44 by 44 px. A smaller visible mark keeps the size and grows its hit area with padding or a pseudo-element. A checkbox and its label share one target.

## Check

Run an automated pass (axe, Lighthouse, or the browser's accessibility tree) on each changed view, then the keyboard check in [`keyboard.md`](keyboard.md#check). An automated pass finds the
missing names; only the walk finds a broken flow.
