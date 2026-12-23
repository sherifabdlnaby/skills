# States, waiting, and feedback

Covers: the state list, controls while they work, waiting, optimistic updates, toasts and undo, content extremes, translation and RTL, errors, forms, checklist.

A UI that works only with the demo data on a fast network is not done. Design the unhappy states before you polish the happy one.

## The state list

Every view that loads or edits data has: loading, empty (by cause, see [`copy.md`](copy.md#loading-empty-success)), error, partial (some items failed), offline or slow, no permission, and
success. A reachable state with no design is a bug.

## Controls while they work

- **Answer the press within 100 ms**, with a visible state change. The work behind it may take longer.
- **The button keeps its label and its width.** The label stays in the layout at `opacity: 0` and a spinner sits over it (both in one grid cell), so nothing beside the button moves and its
  accessible name does not change. Never swap the label to "Saving…" on a button; that wording is for a status line ([`copy.md`](copy.md#loading-empty-success)).
- **`aria-busy="true"` and `aria-disabled="true"`, not `disabled`, while it works**, and ignore further clicks and submits. (why: a focused button that becomes `disabled` can drop keyboard focus
  to the page body.) A double click or a second Enter sends one request.
- **The submit button stays enabled** until the request starts. A control that cannot work says why ([`accessibility.md`](accessibility.md#forms)).
- **An instant action confirms in place**: "Copied" replaces "Copy" in the same grid cell, so the width holds, then the label returns.

## Waiting

Pick the indicator by how long the wait usually is on a slow connection:

| The wait      | Show                                                                                                         |
| ------------- | ------------------------------------------------------------------------------------------------------------ |
| Under 100 ms  | The result. No indicator.                                                                                    |
| 100 ms to 1 s | The current content stays. Mark the control or region busy at once. No spinner before about 300 ms.          |
| 1 to 10 s     | First load: a skeleton. Refresh or action: a spinner in the place that loads.                                |
| Over 10 s     | Real progress with what is happening ("Processing 3 of 12 videos"), a cancel, and the rest of the UI usable. |

- **Never flash.** An indicator appears only after about 300 ms, and once shown it stays at least 500 ms. Add no delay to a fast response.
- **A refetch never blanks the view.** Sort, filter, page, poll, and retry keep the current content on screen with `aria-busy="true"` and a small indicator, then swap in place (TanStack Query:
  `placeholderData: keepPreviousData`). Selection, scroll, and focus survive. A failed refetch keeps the old content and says so.
- **A skeleton is the real layout with the data removed**: the same component, the same row count, the same sizes. Use it for a first load only, never over cached data.
- **One skeleton per load.** Never a chain (page skeleton, then a section skeleton, then content), and never the empty state before the answer is in.
- **The indicator sits in the place that loads**: the panel, the row, the button. No full-page overlay for a partial load.
- **Reserve the space of everything that arrives late**, so nothing moves under the person: sizes on media ([`frontend.md`](frontend.md#images-and-media)), a reserved line for a field error, an
  overlay for a late banner, `scrollbar-gutter: stable` on a scroller.
- **Progress only moves forward.** One bar for the whole job, with fixed ranges per phase. Show a number only when it is real, and never park at 99%.
- **A timeout ends in an error state**, never an endless spinner.

## Optimistic updates

- **Only for a change the server almost always accepts and that can be undone**: a like, a toggle, a rename, a reorder. Never a payment, a permanent delete, or a value the server computes.
- **Roll back on failure and say so**, in words, near the control.
- **The latest action wins**: a stale response never overwrites a newer state.
- **Two tabs or two people on the same record** get a conflict state, not a silent overwrite.

## Toasts and undo

Whether a toast appears at all is the deletion test in [`copy.md`](copy.md#the-tells): only when the result is out of view or delayed. When one is right, use the project's toast library with
these settings:

- **Time to read it**: longer text stays longer, 4 s at least, and a toast with an action 6 s at least. The timer pauses on hover, on focus, and while the tab is hidden. An error with an action
  stays until it is handled.
- **One thing changes in place.** A loading toast becomes its result; a repeat adds a count to the same toast. Three visible at most.
- **Never move focus to a toast**, and never make it the only record of an error ([`accessibility.md`](accessibility.md#announcements)).
- **An action that can be undone happens at once, with Undo.** No confirmation. The server does the work and can restore it (a soft delete); do not hold the request on the client until the
  toast closes. (why: a closed tab loses the action.)
- **An action that cannot be undone gets a dialog** that names the thing ([`copy.md`](copy.md#actions)).

## Content extremes

- **Long and short**: names, titles, and descriptions at 1 character and at 200; numbers in the billions; lists of 1,000 and option lists of 50. Text containers truncate (`text-overflow`,
  `line-clamp`) or wrap (`overflow-wrap: anywhere`); how to cut and how to show the full value is in [`data.md`](data.md#truncation).
- **Flex and grid children get `min-width: 0`**, or long content pushes the layout wider than the screen.
- **No fixed widths on text containers** and buttons; padding, not width.
- **Large data**: search and filter before the list gets long; paginate or virtualize per [`frontend.md`](frontend.md#performance).
- **Zoom to 200%** and the layout still works.

## Translation and RTL

- **Logical properties** (`margin-inline-start`, `padding-inline`, `inset-inline-end`) over left and right; mirror direction icons under `[dir="rtl"]`.
- **Numbers, dates, and plurals** go through `Intl` and the i18n library ([`data.md`](data.md)).
- **Brand names, code, and identifiers** get `translate="no"`.
- **Leave text alone that you do not understand**: stripping a zero-width joiner or normalizing letter variants changes words in some scripts.

## Errors

- **Map each failure to a state**: validation (inline, input kept), unauthenticated (to sign-in, then back), forbidden (permission state), not found, rate limited (when to retry), server error
  (retry, and a way to reach support).
- **Keep the person's input** through every error, and offer retry where retry can work.

## Forms

- **Never block paste.** Accept free typing and validate after; trim pasted whitespace.
- **Show an error on blur or on submit**, never while the person still types the value for the first time, and clear it as soon as the value is valid.
- **Correct `type`, `inputmode`, and `autocomplete`**; inputs at 16 px or more on touch (iOS zooms smaller ones).
- **Warn before leaving** with unsaved changes.

## Checklist

Load each changed view with empty data, one item, many items, very long strings, a failed request, and a slow network (the browser's throttling), in a long language or a pseudo-locale.

- [ ] Every reachable state has a design: loading, empty by cause, error, partial, no permission.
- [ ] On a fast response no indicator shows; on a slow one it appears once and does not flicker.
- [ ] A button keeps its width from rest to busy to done, and two quick submits send one request.
- [ ] A refresh, a sort, and a failed refetch keep the old content on screen.
- [ ] Nothing on screen moves when late content arrives.
- [ ] A failed optimistic change rolls back and says so.
- [ ] An undoable action offers Undo and asks nothing; a permanent one names the thing in a dialog.
- [ ] The person's input survives every error.
