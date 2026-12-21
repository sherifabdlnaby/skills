# Motion, hover, and gestures

Covers: when to animate, required feedback, properties, timing, surfaces, lists, reduced motion, hover and tooltips, gestures, touch and scroll, checklist.

The project's motion tokens and its animation library come first: one animation library per surface, CSS before a library, and a library only for exits, shared layout, or gestures.

## When to animate

- **The test**: does the motion tell the person something they would miss without it (a state changed, where a thing went, where it came from)? If not, it is a flourish, and the refuse list
  in [`visual.md`](visual.md#refuse-unless-the-brief-asks-for-it) applies.
- **The project wins.** Motion the project already has stays. The test stops new flourishes; it does not strip existing ones.
- **No motion on high-frequency actions**: typing, list navigation, a held key.

## Required feedback

These are on by default, as state changes and not as movement:

- **Hover** changes the control, only inside `@media (hover: hover)`.
- **Press** changes the fill or color at once (`:active`).
- **Keyboard focus** shows a `:focus-visible` ring ([`keyboard.md`](keyboard.md#tab-order-and-focus)).
- **Work in progress** shows the busy state of [`states.md`](states.md#controls-while-they-work).
- **What animates in also animates out**, or neither does.

## Properties

- **Animate `transform` and `opacity`** (`clip-path` is fine). Never `transition: all`; list the properties.
- **Layout properties only for direct manipulation** (a resize drag), never for an entrance.
- **A transition to `height: auto` does not run.** Animate `grid-template-rows` from `0fr` to `1fr` with the child at `min-height: 0; overflow: hidden`. Never the `max-height: 1000px` trick.
- **Interruptible**: a new input mid-animation takes over from the current state.

## Timing

- **100 to 160 ms** for small feedback (hover, press, a color); **200 to 300 ms** for a menu, a dialog, a panel. Navigation and anything repeated often stay at the short end.
- **An exit is faster than its enter**, about 0.7 times.
- **Ease-out for an enter, ease-in for an exit.** No bounce and no overshoot.
- **Stagger only items that enter**, about 30 ms apart and 240 ms in total at most. Never stagger a move.

## Surfaces

Menus, popovers, tooltips, dialogs, drawers:

- **Never open from scale 0.** Start near 0.96 with a fade. (why: from 0 the surface flies in; Tailwind's bare `zoom-in` starts at 0.)
- **The origin is the trigger.** Use the library's variable (Radix `--radix-<part>-content-transform-origin`, Base UI `--transform-origin`).
- **An element that unmounts cannot animate out.** `{open && <Menu />}` cuts the exit: use the library's presence handling (`forceMount`, `AnimatePresence`), or CSS `@starting-style` with
  `transition-behavior: allow-discrete`.
- **Closed means hidden, not transparent.** A surface at `opacity: 0` still takes Tab and is still read aloud: `hidden` or `inert` once the exit ends.
- **A surface inside `overflow: hidden` gets cut.** Use the top layer (`<dialog>`, `popover`) or a portal.

## Lists

- **Key rows by a stable id**, never by index, so a row keeps its state and can move.
- **Content that arrives above what someone reads must not push it.** Hold the position and show a count ("3 new").
- **A removed row hands its focus on first** ([`keyboard.md`](keyboard.md#tab-order-and-focus)).

## Reduced motion

- **`prefers-reduced-motion` on every animation**: remove the movement, keep the state change. A fade of 150 ms or less may stay. A spinner and a progress bar keep turning: they are
  information.
- **The CSS media query does not stop script-driven motion** (`el.animate()`, a spring, a chart library). Check `matchMedia("(prefers-reduced-motion: reduce)")` in code, or use the library's
  switch (Motion `<MotionConfig reducedMotion="user">`, Tailwind `motion-reduce:`).
- **Direct manipulation still follows the pointer**; only the release animation goes.

## Hover and tooltips

- **Hover is an extra.** Hover styles sit behind `@media (hover: hover)`; touch never opens hover UI (ignore `pointerType === "touch"`). The rule for hover-revealed actions is in
  [`accessibility.md`](accessibility.md#hover-and-targets).
- **Tooltips share one delay**: about 500 ms for the first, none for the next until the pointer rests elsewhere. Set it once at the root (Radix
  `<Tooltip.Provider delayDuration={500} skipDelayDuration={300}>`, Floating UI `FloatingDelayGroup`), not per tooltip.
- **Never the native `title`** for a tooltip: it has no keyboard or touch path and cannot be styled.
- **Nothing a person needs lives only in a tooltip.** What a tooltip may say is in [`copy.md`](copy.md#the-tells).
- **Submenus use the library's pointer grace area** (Radix sub menus, Floating UI `safePolygon()`), with a close delay of about 300 ms. Do not hand-build it.

## Gestures

Drag, resize, swipe. Use the project's gesture or drag library first.

- **Pointer events with capture**: `setPointerCapture` on `pointerdown`, so the drag survives leaving the element. No `mousedown` and `touchstart` pairs.
- **A drag starts after 3 to 4 px of travel**, and the click that follows a drag is swallowed. A press that never moves is a click.
- **Position is the start plus the total delta.** Never add per-event deltas (`movementX`); they drift.
- **Measure once at the start, write once per frame** (`requestAnimationFrame`). No layout reads and no framework state per move; commit to state and to the server on release.
- **No `transition` on the property a drag writes.** It makes the element trail the pointer.
- **It survives interruption**: `pointercancel`, lost capture, a second pointer, or window blur ends the drag and releases capture, and the next tap works. Escape cancels and restores the
  start state.
- **A flick counts**: decide the release from position and velocity, not from distance alone (Motion `drag`, vaul).
- **Every gesture has a click path and a keyboard path** (arrows step, Enter or Space commits, Escape cancels), announced once when it settles.
- **`touch-action` in CSS** on the surface (`none` for a free drag, `pan-y` for a horizontal swipe); a value set from script misses the first touch.
- **During a drag**: no text selection, and iframes get `pointer-events: none`.

## Touch and scroll

- **`touch-action: manipulation`** on controls; `overscroll-behavior: contain` in modals, drawers, and sheets.

## Checklist

- [ ] Each new animation passes the test in [When to animate](#when-to-animate), or the brief asked for it.
- [ ] No `transition: all`, no entrance from scale 0, no animated layout property outside a drag.
- [ ] A surface that animates in also animates out, and is `hidden` or `inert` when closed.
- [ ] With reduced motion on, nothing moves, every state still changes, and script-driven motion also stops.
- [ ] Hover-only UI has a touch and a keyboard path; no `title` tooltip.
- [ ] A drag works with the pointer outside the element, cancels on Escape, and has a keyboard path.
