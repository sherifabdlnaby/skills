# States and real data

Covers: the state list, long and short content, translation and RTL, errors, forms, concurrency, gestures, check.

A UI that works only with the demo data is not done. Design the unhappy states before you polish the happy one.

## The state list

Every view that loads or edits data has: loading, empty (by cause, see [`copy.md`](copy.md#loading-empty-success)), error, partial (some items failed), offline or slow, no permission, and
success. A reachable state with no design is a bug.

## Content extremes

- **Long and short**: names, titles, and descriptions at 1 character and at 200; numbers in the billions; lists of 1,000 and option lists of 50. Text containers truncate (`text-overflow`,
  `line-clamp`) or wrap (`overflow-wrap: anywhere`), and a truncated value shows in full on hover or focus.
- **Flex and grid children get `min-width: 0`**, or long content pushes the layout wider than the screen.
- **No fixed widths on text containers** and buttons; padding, not width.
- **Large data**: paginate or virtualize past about 50 rows; search and filter before the list gets long.
- **Zoom to 200%** and the layout still works.

## Translation and RTL

- **Logical properties** (`margin-inline-start`, `padding-inline`, `inset-inline-end`) over left and right; mirror direction icons under `[dir="rtl"]`.
- **`Intl.DateTimeFormat`, `Intl.NumberFormat`, and the i18n library's plurals**, never hard-coded formats. Locale digits and calendars follow from the locale.
- **Brand names, code, and identifiers** get `translate="no"`.
- **Leave text alone that you do not understand**: stripping a zero-width joiner or normalizing letter variants changes words in some scripts.

## Errors

- **Map each failure to a state**: validation (inline, input kept), unauthenticated (to sign-in, then back), forbidden (permission state), not found, rate limited (when to retry), server error
  (retry, and a way to reach support).
- **Keep the person's input** through every error, and offer retry where retry can work.
- **Network**: a timeout ends in an error state, never an endless spinner.

## Forms

- **Never block paste.** Accept free typing and validate after; trim pasted whitespace.
- **The submit button stays enabled** until the request starts, then shows progress and keeps its label; a double click sends one request.
- **Correct `type`, `inputmode`, and `autocomplete`**; inputs at 16 px or more on mobile (iOS zooms smaller ones).
- **Warn before leaving** with unsaved changes.

## Concurrency

Optimistic updates roll back on failure and say so. Two tabs or two people editing the same record get a conflict state, not a silent overwrite.

## Gestures

A drag or slider survives interruption: a second pointer, `pointercancel`, lost pointer capture, or window blur clears the dragging state and releases capture, and the next tap works. Every
gesture has a click and a keyboard path.

## Check

Load each changed view with empty data, one item, many items, very long strings, a failed request, and a slow network (the browser's throttling), in a long language or a pseudo-locale.
