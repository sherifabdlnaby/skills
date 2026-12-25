# States, waiting, and feedback

Covers: the state list, controls while they work, waiting, optimistic updates, toasts and undo, content extremes, translation and RTL, errors, forms, first run, checklist.

A UI that works only with the demo data on a fast network is not done. Design the unhappy states before you polish the happy one.

## The state list

- `ST1` **Every state is designed.** Every view that loads or edits data has: loading, empty (by cause, see [`copy.md`](copy.md#loading-empty-success)), error, partial (some items failed), offline or
  slow, no permission, and success. A reachable state with no design is a bug.

## Controls while they work

- `ST2` **Answer the press within 100 ms**, with a visible state change. The work behind it may take longer.
- `ST3` **The button keeps its label and its width.** The label stays in the layout at `opacity: 0` and a spinner sits over it (both in one grid cell), so nothing beside the button moves and its
  accessible name does not change. Never swap the label to "Saving…" on a button; that wording is for a status line ([`copy.md`](copy.md#loading-empty-success)).
- `ST4` **`aria-busy="true"` and `aria-disabled="true"`, not `disabled`, while it works**, and ignore further clicks and submits. (why: a focused button that becomes `disabled` can drop keyboard focus
  to the page body.) A double click or a second Enter sends one request, and a retry of the same create or payment sends the same idempotency key.
- `ST5` **The submit button stays enabled** until the request starts. A control that cannot work says why ([`accessibility.md`](accessibility.md#forms)).
- `ST6` **An instant action confirms in place**: "Copied" replaces "Copy" in the same grid cell, so the width holds, then the label returns. It shows only after the clipboard promise resolves, and a
  refusal shows an error.

## Waiting

- `ST7` **The indicator fits the wait**, by how long it usually is on a slow connection:

| The wait      | Show                                                                                                         |
| ------------- | ------------------------------------------------------------------------------------------------------------ |
| Under 100 ms  | The result. No indicator.                                                                                    |
| 100 ms to 1 s | The current content stays. Mark the control or region busy at once. No spinner before about 300 ms.          |
| 1 to 10 s     | First load: a skeleton. Refresh or action: a spinner in the place that loads.                                |
| Over 10 s     | Real progress with what is happening ("Processing 3 of 12 videos"), a cancel, and the rest of the UI usable. |

- `ST8` **Never flash.** An indicator appears only after about 300 ms, and once shown it stays at least 500 ms. Add no delay to a fast response.
- `ST9` **A refetch never blanks the view.** Sort, filter, page, poll, and retry keep the current content on screen with `aria-busy="true"` and a small indicator, then swap in place (TanStack Query:
  `placeholderData: keepPreviousData`). Selection, scroll, and focus survive. A failed refetch keeps the old content and says so.
- `ST10` **A skeleton is the real layout with the data removed**: the same component, the same row count, the same sizes. Use it for a first load only, never over cached data.
- `ST11` **One skeleton per load.** Never a chain (page skeleton, then a section skeleton, then content), and never the empty state before the answer is in.
- `ST12` **The indicator sits in the place that loads**: the panel, the row, the button. No full-page overlay for a partial load.
- `ST13` **Reserve the space of everything that arrives late**, so nothing moves under the person: sizes on media ([`frontend.md`](frontend.md#images-and-media)), a reserved line for a field error, an
  overlay for a late banner, `scrollbar-gutter: stable` on a scroller. A block that may turn out empty goes below what is already on screen.
- `ST14` **Progress only moves forward.** One bar for the whole job, with fixed ranges per phase. Show a number only when it is real, and never park at 99%.
- `ST15` **A timeout ends in an error state**, never an endless spinner.

## Optimistic updates

- `ST16` **Only for a change the server almost always accepts and that can be undone**: a like, a toggle, a rename, a reorder. Never a payment, a permanent delete, or a value the server computes.
- `ST17` **Roll back on failure and say so**, in words, near the control.
- `ST18` **The latest action wins**: a stale response never overwrites a newer state.
- `ST19` **Two tabs or two people on the same record** get a conflict state, not a silent overwrite.

## Toasts and undo

Whether a toast appears at all is the deletion test in [`copy.md`](copy.md#the-tells): only when the result is out of view or delayed. When one is right, use the project's toast library with
these settings:

- `ST20` **Time to read it**: longer text stays longer, 4 s at least, and a toast with an action 6 s at least. The timer pauses on hover, on focus, and while the tab is hidden. An error with an action
  stays until it is handled.
- `ST21` **One thing changes in place.** A loading toast becomes its result; a repeat adds a count to the same toast. Three visible at most, and never over the next thing to do: check the next step
  with the toast still up, on a phone too.
- `ST22` **Never move focus to a toast**, and never make it the only record of an error ([`accessibility.md`](accessibility.md#announcements)).
- `ST23` **An action that can be undone happens at once, with Undo.** No confirmation. The server does the work and can restore it (a soft delete); do not hold the request on the client until the
  toast closes. (why: a closed tab loses the action.)
- `ST24` **An action that cannot be undone gets a dialog** that names the thing ([`copy.md`](copy.md#actions)).

## Content extremes

- `ST25` **Long and short**: names, titles, and descriptions at 1 character and at 200; numbers in the billions; lists of 1,000 and option lists of 50. Test with believable values, never "aaaa" or
  lorem. Text containers truncate (`text-overflow`, `line-clamp`) or wrap (`overflow-wrap: break-word`, and `anywhere` only for URLs and tokens); how to cut and how to show the full value is in
  [`data.md`](data.md#truncation).
- `ST26` **Flex and grid children get `min-width: 0`**, or long content pushes the layout wider than the screen.
- `ST27` **No fixed widths on text containers** and buttons; padding, not width.
- `ST28` **Large data**: search and filter before the list gets long; paginate or virtualize per [`frontend.md`](frontend.md#performance).
- `ST29` **Zoom to 200%** and the layout still works.

## Translation and RTL

- `ST30` **Logical properties** (`margin-inline-start`, `padding-inline`, `inset-inline-end`) over left and right; mirror direction icons under `[dir="rtl"]`. The exception is `left: 50%` with
  `translateX(-50%)`, which stays physical. (why: `translateX` does not mirror, so with `inset-inline-start` it sits off center.)
- `ST31` **Numbers, dates, and plurals** go through `Intl` and the i18n library ([`data.md`](data.md)).
- `ST32` **Brand names, code, and identifiers** get `translate="no"`.
- `ST33` **Leave text alone that you do not understand**: stripping a zero-width joiner or normalizing letter variants changes words in some scripts.

## Errors

- `ST34` **Map each failure to a state**: validation (inline, input kept), unauthenticated (to sign-in, then back), forbidden (permission state), not found, rate limited (when to retry), server error
  (retry, and a way to reach support).
- `ST35` **Keep the person's input** through every error, and offer retry where retry can work.

## Forms

- `ST36` **Never block paste.** Accept free typing and validate after: strip spaces and brackets from a card or a phone number, and take any letter in a name.
- `ST37` **Show an error on blur or on submit**, never while the person still types the value for the first time, and clear it as soon as the value is valid. On blur, check only a field that holds a
  value: an empty required field gets its error on submit.
- `ST38` **Correct `type`, `inputmode`, and `autocomplete`**; inputs at 16 px or more on touch (iOS zooms smaller ones).
- `ST39` **Warn before leaving** with unsaved changes: `beforeunload` for the tab, and the router's guard for links inside the app.

## First run

- `ST40` **One real result, not a tour.** Start on the empty screen with its action. A dismissed hint does not come back.

## Checklist

Load each changed view with empty data, one item, many items, very long strings, a failed request, and a slow network (the browser's throttling), in a long language or a pseudo-locale.

- [ ] Every reachable state has a design: loading, empty by cause, error, partial, no permission. (ST1)
- [ ] On a fast response no indicator shows; on a slow one it appears once and does not flicker. (ST8, ST11)
- [ ] A button keeps its width from rest to busy to done, and two quick submits send one request. (ST3, ST4)
- [ ] A refresh, a sort, and a failed refetch keep the old content on screen. (ST9)
- [ ] Nothing on screen moves when late content arrives. (ST13)
- [ ] A failed optimistic change rolls back and says so. (ST17)
- [ ] An undoable action offers Undo and asks nothing; a permanent one names the thing in a dialog. (ST23, ST24)
- [ ] The person's input survives every error. (ST35)
