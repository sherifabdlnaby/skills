# Motion, hover, and gestures

Covers: when to animate, required feedback, properties, timing, surfaces, lists, reduced motion, hover and tooltips, gestures, touch and scroll, checklist.

The project's motion tokens and its animation library come first: one animation library per surface, CSS before a library, and a library only for exits, shared layout, or gestures.

## When to animate

- `MO1` **The test**: does the motion tell the person something they would miss without it (a state changed, where a thing went, where it came from)? If not, it is a flourish, and the refuse list
  in [`visual.md`](visual.md#refuse-unless-the-brief-asks-for-it) applies.
- `MO2` **The project wins.** Motion the project already has stays. The test stops new flourishes; it does not strip existing ones.
- `MO3` **No motion on high-frequency actions**: typing, list navigation, a held key.

## Required feedback

These are on by default, as state changes and not as movement:

- `MO4` **Hover** changes the control, only inside `@media (hover: hover)`.
- `MO5` **Press** changes the fill or color at once (`:active`). Under `@media (hover: none)` a button may also shrink to `scale(0.97)`.
- `MO6` **Keyboard focus** shows a `:focus-visible` ring ([`keyboard.md`](keyboard.md#tab-order-and-focus)), at full color on the first frame. Set `outline-color` at rest. (why: Tailwind v4
  `transition-colors` animates the outline too, so the ring fades in.)
- `MO7` **Work in progress** shows the busy state of [`states.md`](states.md#controls-while-they-work).
- `MO8` **What animates in also animates out**, or neither does.
- `MO9` **Only what acts on a click reacts to hover.** A lift on a read-only card promises a click that does nothing.

## Properties

- `MO10` **Animate `transform` and `opacity`** (`clip-path` is fine). Never `transition: all`; list the properties.
- `MO11` **Layout properties only for direct manipulation** (a resize drag), never for an entrance.
- `MO12` **A transition to `height: auto` does not run.** Animate `grid-template-rows` from `0fr` to `1fr` with the child at `min-height: 0; overflow: hidden`. Never the `max-height: 1000px` trick.
- `MO13` **Interruptible**: a new input mid-animation takes over from the current state. Use a transition or a spring for anything that reverses. (why: `@keyframes` restart from their first frame.)
  Check it by closing while it opens.

## Timing

- `MO14` **100 to 160 ms** for small feedback (hover, press, a color); **200 to 300 ms** for a menu, a dialog, a panel. Navigation and anything repeated often stay at the short end.
- `MO15` **An exit is faster than its enter**, about 0.7 times.
- `MO16` **Ease-out for an enter and for an exit**, ease-in-out for a move on screen. No bounce and no overshoot. (why: 50 ms into a 140 ms fade, ease-in is still 80% opaque, so Escape feels late.)
- `MO17` **Stagger only items that enter**, about 30 ms apart and 240 ms in total at most. Never stagger a move. An entrance plays once: a filter, a refetch, and a reload do not replay it.

## Surfaces

Menus, popovers, tooltips, dialogs, drawers:

- `MO18` **Never open from scale 0.** Start near 0.96 with a fade. (why: from 0 the surface flies in; Tailwind's bare `zoom-in` starts at 0.)
- `MO19` **The origin of an anchored surface is its trigger** (menu, popover, tooltip); a centered dialog scales from its center. Use the library's variable (Radix
  `--radix-<part>-content-transform-origin`, Base UI `--transform-origin`).
- `MO20` **An element that unmounts cannot animate out.** `{open && <Menu />}` cuts the exit: use the library's presence handling (`forceMount`, `AnimatePresence`), or CSS `@starting-style` with
  `transition-behavior: allow-discrete`.
- `MO21` **A closing surface lets clicks through at once**: `pointer-events: none` on it and its backdrop when the close starts.
- `MO22` **Closed means hidden, not transparent.** A surface at `opacity: 0` still takes Tab and is still read aloud: `hidden` or `inert` once the exit ends.
- `MO23` **A surface inside `overflow: hidden` gets cut.** Use the top layer (`<dialog>`, `popover`) or a portal.

## Lists

- `MO24` **Key rows by a stable id**, never by index, so a row keeps its state and can move.
- `MO25` **A leaving item gives up its space as it fades** (Motion `mode="popLayout"`), so its neighbors do not snap shut after it.
- `MO26` **Content that arrives above what someone reads must not push it.** Hold the position and show a count ("3 new").
- `MO27` **A removed row hands its focus on first** ([`keyboard.md`](keyboard.md#tab-order-and-focus)).

## Reduced motion

- `MO28` **`prefers-reduced-motion` on every animation**: remove the movement, keep the state change. A fade of 150 ms or less may stay. A spinner and a progress bar keep turning: they are
  information.
- `MO29` **The CSS media query does not stop script-driven motion** (`el.animate()`, a spring, a chart library). Check `matchMedia("(prefers-reduced-motion: reduce)")` in code, or use the library's
  switch (Motion `<MotionConfig reducedMotion="user">`, Tailwind `motion-reduce:`).
- `MO30` **Direct manipulation still follows the pointer**; only the release animation goes.

## Hover and tooltips

- `MO31` **Hover is an extra.** Hover styles sit behind `@media (hover: hover)`; touch never opens hover UI (ignore `pointerType === "touch"`). The rule for hover-revealed actions is in
  [`accessibility.md`](accessibility.md#hover-and-targets).
- `MO32` **Tooltips share one delay**: about 800 ms for the first, none for the next until the pointer rests elsewhere, and none on keyboard focus. Set it once at the root (Radix
  `<Tooltip.Provider delayDuration={800} skipDelayDuration={300}>`, Floating UI `FloatingDelayGroup`), not per tooltip.
- `MO33` **Never the native `title`** for a tooltip: it has no keyboard or touch path and cannot be styled.
- `MO34` **Nothing a person needs lives only in a tooltip.** What a tooltip may say is in [`copy.md`](copy.md#the-tells).
- `MO35` **Submenus use the library's pointer grace area** (Radix sub menus, Floating UI `safePolygon()`), with a close delay of about 300 ms. Do not hand-build it.

## Gestures

Drag, resize, swipe. Use the project's gesture or drag library first.

- `MO36` **Pointer events with capture**: `setPointerCapture` on `pointerdown`, so the drag survives leaving the element. No `mousedown` and `touchstart` pairs.
- `MO37` **A drag starts after 3 to 4 px of travel**, and the click that follows a drag is swallowed. A press that never moves is a click.
- `MO38` **Position is the start plus the total delta.** Never add per-event deltas (`movementX`); they drift.
- `MO39` **Measure once at the start, write once per frame** (`requestAnimationFrame`). No layout reads and no framework state per move; commit to state and to the server on release.
- `MO40` **No `transition` on the property a drag writes.** It makes the element trail the pointer.
- `MO41` **It survives interruption**: `pointercancel`, lost capture, a second pointer, or window blur ends the drag and releases capture, and the next tap works. Escape cancels and restores the
  start state.
- `MO42` **A flick counts**: decide the release from position and velocity, not from distance alone (Motion `drag`, vaul).
- `MO43` **Every gesture has a click path and a keyboard path** (arrows step, Enter or Space commits, Escape cancels), announced once when it settles.
- `MO44` **`touch-action` in CSS** on the surface (`none` for a free drag, `pan-y` for a horizontal swipe); a value set from script misses the first touch.
- `MO45` **During a drag**: no text selection, and iframes get `pointer-events: none`.

## Touch and scroll

- `MO46` **`touch-action: manipulation`** on controls; `overscroll-behavior: contain` in modals, drawers, and sheets.

## Checklist

- [ ] Each new animation passes the test in [When to animate](#when-to-animate), or the brief asked for it. (MO1)
- [ ] No `transition: all`, no entrance from scale 0, no animated layout property outside a drag. (MO10, MO18, MO11)
- [ ] A surface that animates in also animates out, and is `hidden` or `inert` when closed. (MO8, MO22)
- [ ] With reduced motion on, nothing moves, every state still changes, and script-driven motion also stops. (MO28, MO29)
- [ ] Hover-only UI has a touch and a keyboard path; no `title` tooltip. (MO31, MO33)
- [ ] A drag works with the pointer outside the element, cancels on Escape, and has a keyboard path. (MO36, MO41, MO43)
