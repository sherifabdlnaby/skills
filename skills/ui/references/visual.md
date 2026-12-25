# Visual design

Covers: the floor, defaults to refuse, layout, typography, color, responsive, simplify and calm, checklist.

Work inside the project's visual system: its tokens, type, palette, and components. These rules sharpen that system; they never replace it unless the person asked for a redesign.

## The floor

Check these on the render at the sizes it ships, together, in one look:

- `VI1` **Contrast**: per [`accessibility.md`](accessibility.md#contrast-and-color). Secondary text on a colored surface is a darker or lighter shade of that hue, never generic gray or transparency.
- `VI2` **Spacing**: tight inside a group, generous between groups, more space above a heading than below it.
- `VI3` **Type**: long prose (an article, docs) at 45 to 75 characters, clear steps between roles, headings balanced. Text in app UI (descriptions, labels, cells) fills its container before it wraps
  or truncates: no extra max width on it.
- `VI4` **States**: hover, focus, active, disabled, loading, error, and empty all designed.
- `VI5` **Browser surfaces themed**: focus ring, text selection, caret, scrollbars, underline offset; `color-scheme` set for dark themes.
- `VI6` **Depth**: shadows have an offset and a soft blur; a glow around a box is decoration.

## Refuse unless the brief asks for it

These are the defaults that make a UI look generated. Rewrite the element instead. What the project already has stays.

- `VI7` A grid of identical icon, heading, and text cards as the page structure; cards inside cards.
- `VI8` The stock looks of a new page: cream with a serif and terracotta, near-black with one neon accent, indigo on slate. With no system to follow, start neutral, with the brand's color or icon.
- `VI9` A big-number hero with small labels; a small label (kicker) above every heading; section numbers (01, 02) that carry no sequence.
- `VI10` Gradient text; glass or blur as decoration; a colored bar down one side of a rounded box, also as an inset shadow or a pseudo-element; a purple or blue-to-purple gradient theme.
- `VI11` Emoji or Unicode glyphs as icons (use the project's icon set); monospace for anything but literal machine text (code, commands, IDs).
  Numbers and dates use the body font with `tabular-nums`.
- `VI12` A sparkles icon, for AI features too: pick the icon that means the action. A pulsing dot beside a status.
- `VI13` Uppercase labels, headings, and badges.
- `VI14` KPI tiles, share bars, counts, and timestamps that nobody acts on.
- `VI15` A modal for a task that needs neither interruption nor protected focus; a modal opened from a modal (use a step inside the first one, an inline section, or a page).
- `VI16` The same fade-in on every section; motion on every hover.
- `VI17` Motion that carries no information: a press that bounces, or that shrinks under a mouse, a pop or a burst on a like, a field that shakes, a focus ring that glides, digits that roll, a
  skeleton sheen, a button that morphs into a dialog, a custom cursor. The test is in [`motion.md`](motion.md#when-to-animate).
- `VI18` Visual noise: an icon beside every label, a badge or chip on every row, a border, a card, and a divider around the same group, two or more primary buttons on one screen.

## Layout

- `VI19` **Hierarchy follows product priority.** Squint at it: the primary element, the secondary element, and the groups still read in order.
- `VI20` **Group by proximity before containers.** A border or card that only fixes weak spacing goes away.
- `VI21` **Spacing from the scale** (a 4-unit base); `gap` for sibling rhythm. Rhythm comes from contrast between tight and generous intervals, not one value repeated.
- `VI22` **Density follows use**: a tool used all day is denser than a page read once.
- `VI23` **A control sits next to the thing it changes**, and sibling controls share one height.
- `VI24` **The main content starts above the fold on a 14-inch laptop** (about 1512 by 860 CSS px of page).
- `VI25` **Selected looks different without moving anything**: never change the font weight or the border width on selection or hover. Use a color, or an `outline`, which takes no space. (why: bolder
  text is wider, so its neighbors shift.)
- `VI26` **A brand, dependency, or integration shows as its logo, not its name**, with the name as the accessible name and in a tooltip. Where there is no hover (`@media (hover: none)`), the name
  shows next to the logo. No official logo at hand: write the name, never a drawn stand-in.
- `VI27` **Nested corners are concentric**: an inner radius is the outer radius minus the padding.
- `VI28` **Only the text column of a row shrinks**: the avatar, the badge, and the row menu get `flex-shrink: 0`.
- `VI29` **DOM order, focus order, and visual order agree** at every breakpoint.

## Typography

- `VI30` **Fewest families and roles** that make the hierarchy clear; size, weight, and space together, not size alone.
- `VI31` **Reading text at 16 px or more.** Dense tool UI follows the project's scale (13 to 14 px is common), and inputs are 16 px on touch. Nothing people read is under 12 px, and no label or tick
  under 11. Respect zoom and user font settings.
- `VI32` **`text-wrap: balance` on headings, `pretty` on body**; `font-variant-numeric: tabular-nums` in tables and on numbers that change in place, not on body text.
- `VI33` **Text that wraps has a line height near 1.5.**
- `VI34` **Real or nothing**: `font-synthesis: none`, and load every weight and style the design uses.
- `VI35` **Light text on dark** gets a little more line height and tracking, and a step more weight if the face needs it.
- `VI36` **Load only the weights used**, with `font-display: swap` and a metric-matched fallback.

## Color

- `VI37` **Roles, not swatches**: surfaces, text, action, focus, selection, borders, and the semantic states, as tokens. A theme remaps roles.
- `VI38` **The strongest color owns one role**, usually the primary action; decoration does not spend it.
- `VI39` **Design dark mode** with its own surface steps and contrast, not an inverted light theme: no pure black, each raised surface lighter than the one below, accents less saturated.
- `VI40` **New palettes in OKLCH**: vary lightness, lower chroma near white and black.

## Responsive

- `VI41` **Change structure, not only size**: reorder, collapse, or move secondary content behind a disclosure as space shrinks; cap the page container on wide screens, and the line length of long
  prose. A shape change keeps the same content in the same order: a table that becomes cards keeps the name, the values people compare, the status, and the row menu. A table that scrolls sideways pins
  its first column.
- `VI42` **A breakpoint goes where the content stops fitting**, not at a device width. Shrink the window until the first thing breaks, in the longest language you ship.
- `VI43` **Components ask their container** (`@container`, `container-type: inline-size` on the wrapper); media queries are for the page shell. Write queries in `rem` or `em`.
- `VI44` **Full height is `100dvh`** for an app shell with a bottom bar and `100svh` for a hero, each after a `100vh` fallback. (why: `100vh` on a phone is the tallest viewport, so the bottom of the
  screen sits under the browser toolbar.)
- `VI45` **A bottom bar stays above the on-screen keyboard** (`interactive-widget=resizes-content` on Android, the visual viewport on iOS).
- `VI46` **Safe areas**: with `viewport-fit=cover`, every fixed bar pads with `max(<padding>, env(safe-area-inset-*))`.
- `VI47` **Fluid type and space use `clamp()` with a `rem` term**, and a maximum of at most 2.5 times the minimum, so zoom still works. Page gutters may be fluid, and titles on a page that sells or a
  long read; in the app, titles, control text, icons, and row heights are fixed.
- `VI48` **Touch first on small screens**: targets per [`accessibility.md`](accessibility.md#hover-and-targets), no hover-only actions, controls within thumb reach.
- `VI49` **Width is for layout; `pointer` and `hover` are for input.** Never detect touch from the width or the user agent.
- `VI50` **No horizontal scroll at 320 CSS px.** No fixed-width layout block; tables, maps, and code scroll inside their own frame.

## Simplify and calm

- `VI51` **Remove before you restyle.** Each element earns its place: repeated information, decorative noise, and a second way to do the same thing go first.
- `VI52` **A loud design calms down** through lower saturation, fewer colors, lighter weights, fewer borders and effects, and shorter motion, keeping emphasis on the few things that matter.
- `VI53` **Personality goes where the moment earns it**: a first success, a milestone, an empty state. Celebration scales down as the action repeats.

## Checklist

Look at each changed view at its smallest and widest supported sizes, at 200% zoom, and in each theme. Fix what one look shows before the next look.

- [ ] The floor holds: contrast, spacing, type, designed states, themed browser surfaces. (VI1, VI2, VI5)
- [ ] Nothing from the refuse list was added without the brief asking for it. (VI7 to VI18)
- [ ] The main content is above the fold on a 14-inch laptop, and selecting an item moves nothing. (VI24, VI25)
- [ ] At 320 CSS px wide nothing scrolls sideways, and on a phone no control sits under a toolbar, the keyboard, or the notch. (VI50, VI44, VI45, VI46)
- [ ] A component looks right in each container it appears in. (VI43)
- [ ] The same content is present, in the same order, at every size. (VI41)
