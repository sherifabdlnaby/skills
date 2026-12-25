# Specialized widgets

Covers: charts, resizable panels, drag-select, rich text, canvas, media players, AI output and agents, checklist.

Every widget here comes from a library: the one the project has, else propose one before you build (the rule in SKILL.md). This page holds the settings and the traps that the library leaves
to you. Toasts are in [`states.md`](states.md#toasts-and-undo), date pickers in [`data.md`](data.md#date-pickers), tooltips and menus in [`motion.md`](motion.md#hover-and-tooltips).

## Charts

e.g. Recharts, ECharts, Chart.js, visx.

- `WG1` **Keep the chart mounted across a range or filter change.** Never `key` it on the range, and never create the chart instance in an effect that depends on the data. A refetch keeps the
  current chart on screen ([`states.md`](states.md#waiting)).
- `WG2` **The whole plot is the hit area**: the tooltip snaps to the nearest point by x (Chart.js `interaction: { mode: "index", intersect: false }`, ECharts `trigger: "axis"`).
- `WG3` **Color follows the series, never its position**, so a legend toggle does not repaint the others. A series is never told apart by color alone
  ([`accessibility.md`](accessibility.md#contrast-and-color)).
- `WG4` **A lone point is always drawn.** A reading with a gap on both sides has no line to show it, so give it a mark, also when the other points have none.
- `WG5` **Bars and areas start at zero.** A line alone may start elsewhere. Two measures get two charts, not two y-axes.
- `WG6` **A chart that asks one question stresses one series**: the accent on it, gray on the rest, names at the line ends.
- `WG7` **An unfinished period and a forecast are dashed**, so today does not look like a drop.
- `WG8` **A control exists only where it changes the answer.** Options that differ by one word are one line of text.
- `WG9` **A "View as table" holds the same numbers**, formatted per [`data.md`](data.md).
- `WG10` **Reduced motion turns the library's animation off** through its own option ([`motion.md`](motion.md#reduced-motion)).

## Resizable panels

e.g. react-resizable-panels.

- `WG11` **A thin line with a wide hit area**: the handle looks 1 px wide and takes the pointer over 12 px or more (24 px on touch), with `role="separator"` and arrow keys (the library ships both).
- `WG12` **Every panel has a minimum and a maximum size.**
- `WG13` **No `transition` on a panel while it is dragged** ([`motion.md`](motion.md#gestures)).
- `WG14` **Sizes are a personal preference**: store them in user settings or local storage, not the URL ([`frontend.md`](frontend.md#navigation-and-state)), and restore them before the first paint (a
  cookie with server rendering).
- `WG15` **A panel clips its content**, so a menu inside it goes to the top layer or a portal.

## Drag-select

e.g. Selecto, DragSelect. The selection model itself is in [`keyboard.md`](keyboard.md#selection).

- `WG16` **The box starts from empty space, after about 4 px.** Shift adds to the selection, Cmd or Ctrl toggles, Escape restores what was selected before.
- `WG17` **The view scrolls when the pointer nears an edge.**

## Rich text

e.g. TipTap, Lexical, Slate.

- `WG18` **Never a bare `contenteditable` with `innerHTML`.** Undo, IME input, and paste break.
- `WG19` **Pasted HTML is sanitized.**
- `WG20` **A menu at the caret keeps focus in the text**: the editor points at the active row with `aria-activedescendant`.
- `WG21` **No shortcut and no menu while `event.isComposing`.** Markdown shortcuts never run on paste or inside code.
- `WG22` **`placeholder` does nothing on `contenteditable`**: use the library's placeholder and `aria-placeholder`.

## Canvas with pan and zoom

e.g. React Flow, tldraw, d3-zoom.

- `WG23` **The wheel listener is `{ passive: false }` on the viewport element.** React's `onWheel` is passive, so `preventDefault()` there does nothing.
- `WG24` **A trackpad pinch arrives as `wheel` with `ctrlKey`**; Safari sends `gesturestart`, which must be prevented or the page zooms.
- `WG25` **Zoom is anchored at the cursor**, with a transform. Never the CSS `zoom` property, and no permanent `will-change` (it blurs after a zoom).
- `WG26` **A `<canvas>` backing store is its CSS size times `devicePixelRatio`.**
- `WG27` **A list of the frames or layers is the keyboard path** into the canvas. Leave the browser's zoom keys alone.

## Media players

`<video controls>` is the default. A custom player comes from e.g. Vidstack or Media Chrome.

- `WG28` **Keep `controls` in the HTML** as the fallback without script, a captions track, and `playsinline`.
- `WG29` **Progress reads `currentTime` in a `requestAnimationFrame` loop**, not `timeupdate`, which fires about four times a second.
- `WG30` **Hide controls with `opacity`**, never `display: none`, and never while paused or while keyboard focus is inside.
- `WG31` **Mute toggles `muted`** and leaves `volume` alone.
- `WG32` **Single-key shortcuts work only while the player has focus** ([`keyboard.md`](keyboard.md#app-shortcuts)).

## AI output and agents

e.g. Streamdown for streamed markdown.

- `WG33` **Reveal by words, never by tokens.** A half word at the end of a line jumps to the next line when it grows.
- `WG34` **Never re-render the whole message per token.** Render markdown per finished block.
- `WG35` **No `text-wrap: balance` or `pretty` while it streams.**
- `WG36` **Follow the end only while the reader is there**: release when they scroll up, and take hold again near the end.
- `WG37` **`aria-busy="true"` while it streams**, and one status region per conversation announces the finished reply, not each token or tool call.
- `WG38` **A stop control is always reachable**, cancels the work on the server, and says what was already done.
- `WG39` **The composer stays open while the agent works**; a message sent then is queued.
- `WG40` **A run outlives its page**: a reload or a lost connection finds it again, and never starts a second one.
- `WG41` **A tool call is one line in plain words**, and every state has an end: an unknown or a denied call never spins.
- `WG42` **An approval shows the real arguments**, stays on record after the decision, and names the scope of "always allow".
- `WG43` **Progress, undo, and edits are true**: no invented step or percent, no Undo on what cannot come back, old and new text side by side before an AI edit replaces it.
- `WG44` **The UI says who is in control**, the person or the agent.

## Checklist

- [ ] The widget comes from a library, or the report names why not.
- [ ] A data change does not remount the chart, and the same numbers exist as a table. (WG1, WG9)
- [ ] A reading with a gap on both sides is visible. (WG4)
- [ ] A splitter works with the arrow keys and its sizes return after a reload. (WG11, WG14)
- [ ] Pasted HTML in an editor is sanitized, and IME input does not trigger shortcuts. (WG19, WG21)
- [ ] A custom player works with the keyboard and still plays without script. (WG28, WG30)
- [ ] A streamed reply does not jump while it grows, and scrolling up stops the follow. (WG33, WG36)
