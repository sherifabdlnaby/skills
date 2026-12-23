# Specialized widgets

Covers: charts, resizable panels, drag-select, rich text, canvas, media players, streamed AI output, checklist.

Every widget here comes from a library: the one the project has, else propose one before you build (the rule in SKILL.md). This page holds the settings and the traps that the library leaves
to you. Toasts are in [`states.md`](states.md#toasts-and-undo), date pickers in [`data.md`](data.md#date-pickers), tooltips and menus in [`motion.md`](motion.md#hover-and-tooltips).

## Charts

e.g. Recharts, ECharts, Chart.js, visx.

- **Keep the chart mounted across a range or filter change.** Never `key` it on the range, and never create the chart instance in an effect that depends on the data. A refetch keeps the
  current chart on screen ([`states.md`](states.md#waiting)).
- **The whole plot is the hit area**: the tooltip snaps to the nearest point by x (Chart.js `interaction: { mode: "index", intersect: false }`, ECharts `trigger: "axis"`).
- **Color follows the series, never its position**, so a legend toggle does not repaint the others. A series is never told apart by color alone
  ([`accessibility.md`](accessibility.md#contrast-and-color)).
- **A lone point is always drawn.** A reading with a gap on both sides has no line to show it, so give it a mark, also when the other points have none.
- **Bars and areas start at zero.** A line alone may start elsewhere.
- **A "View as table" holds the same numbers**, formatted per [`data.md`](data.md).
- **Reduced motion turns the library's animation off** through its own option ([`motion.md`](motion.md#reduced-motion)).

## Resizable panels

e.g. react-resizable-panels.

- **A thin line with a wide hit area**: the handle looks 1 px wide and takes the pointer over 12 px or more (24 px on touch), with `role="separator"` and arrow keys (the library ships both).
- **Every panel has a minimum and a maximum size.**
- **No `transition` on a panel while it is dragged** ([`motion.md`](motion.md#gestures)).
- **Sizes are a personal preference**: store them in user settings or local storage, not the URL ([`frontend.md`](frontend.md#navigation-and-state)), and restore them before the first paint (a
  cookie with server rendering).
- **A panel clips its content**, so a menu inside it goes to the top layer or a portal.

## Drag-select

e.g. Selecto, DragSelect. The selection model itself is in [`keyboard.md`](keyboard.md#selection).

- **The box starts from empty space, after about 4 px.** Shift adds to the selection, Cmd or Ctrl toggles, Escape restores what was selected before.
- **The view scrolls when the pointer nears an edge.**

## Rich text

e.g. TipTap, Lexical, Slate.

- **Never a bare `contenteditable` with `innerHTML`.** Undo, IME input, and paste break.
- **Pasted HTML is sanitized.**
- **A menu at the caret keeps focus in the text**: the editor points at the active row with `aria-activedescendant`.
- **No shortcut and no menu while `event.isComposing`.** Markdown shortcuts never run on paste or inside code.
- **`placeholder` does nothing on `contenteditable`**: use the library's placeholder and `aria-placeholder`.

## Canvas with pan and zoom

e.g. React Flow, tldraw, d3-zoom.

- **The wheel listener is `{ passive: false }` on the viewport element.** React's `onWheel` is passive, so `preventDefault()` there does nothing.
- **A trackpad pinch arrives as `wheel` with `ctrlKey`**; Safari sends `gesturestart`, which must be prevented or the page zooms.
- **Zoom is anchored at the cursor**, with a transform. Never the CSS `zoom` property, and no permanent `will-change` (it blurs after a zoom).
- **A `<canvas>` backing store is its CSS size times `devicePixelRatio`.**
- **A list of the frames or layers is the keyboard path** into the canvas. Leave the browser's zoom keys alone.

## Media players

`<video controls>` is the default. A custom player comes from e.g. Vidstack or Media Chrome.

- **Keep `controls` in the HTML** as the fallback without script, a captions track, and `playsinline`.
- **Progress reads `currentTime` in a `requestAnimationFrame` loop**, not `timeupdate`, which fires about four times a second.
- **Hide controls with `opacity`**, never `display: none`, and never while paused or while keyboard focus is inside.
- **Mute toggles `muted`** and leaves `volume` alone.
- **Single-key shortcuts work only while the player has focus** ([`keyboard.md`](keyboard.md#app-shortcuts)).

## Streamed AI output

e.g. Streamdown for streamed markdown.

- **Reveal by words, never by tokens.** A half word at the end of a line jumps to the next line when it grows.
- **Never re-render the whole message per token.** Render markdown per finished block.
- **No `text-wrap: balance` or `pretty` while it streams.**
- **Follow the end only while the reader is there**: release when they scroll up, and take hold again near the end.
- **`aria-busy="true"` while it streams**, and announce the finished reply, not each token.
- **A stop control is always reachable.**

## Checklist

- [ ] The widget comes from a library, or the report names why not.
- [ ] A data change does not remount the chart, and the same numbers exist as a table.
- [ ] A reading with a gap on both sides is visible.
- [ ] A splitter works with the arrow keys and its sizes return after a reload.
- [ ] Pasted HTML in an editor is sanitized, and IME input does not trigger shortcuts.
- [ ] A custom player works with the keyboard and still plays without script.
- [ ] A streamed reply does not jump while it grows, and scrolling up stops the follow.
