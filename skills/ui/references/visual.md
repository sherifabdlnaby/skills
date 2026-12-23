# Visual design

Covers: the floor, defaults to refuse, layout, typography, color, responsive, simplify and calm, checklist.

Work inside the project's visual system: its tokens, type, palette, and components. These rules sharpen that system; they never replace it unless the person asked for a redesign.

## The floor

Check these on the render at the sizes it ships, together, in one look:

- **Contrast**: per [`accessibility.md`](accessibility.md#contrast-and-color). Secondary text on a colored surface is a darker or lighter shade of that hue, never generic gray or transparency.
- **Spacing**: tight inside a group, generous between groups, more space above a heading than below it.
- **Type**: long prose (an article, docs) at 45 to 75 characters, clear steps between roles, headings balanced. Text in app UI (descriptions, labels, cells) fills its container before it wraps or
  truncates: no extra max width on it.
- **States**: hover, focus, active, disabled, loading, error, and empty all designed.
- **Browser surfaces themed**: focus ring, text selection, caret, scrollbars, underline offset; `color-scheme` set for dark themes.
- **Depth**: shadows have an offset and a soft blur; a glow around a box is decoration.

## Refuse unless the brief asks for it

These are the defaults that make a UI look generated. Rewrite the element instead. What the project already has stays.

- A grid of identical icon, heading, and text cards as the page structure; cards inside cards.
- A big-number hero with small labels; a small label (kicker) above every heading; section numbers (01, 02) that carry no sequence.
- Gradient text; glass or blur as decoration; a colored bar down one side of a rounded box; a purple or blue-to-purple gradient theme.
- Emoji or Unicode glyphs as icons (use the project's icon set); monospace for anything but literal machine text (code, commands, IDs).
  Numbers and dates use the body font with `tabular-nums`.
- A sparkles icon, for AI features too: pick the icon that means the action. A pulsing dot beside a status.
- Uppercase labels, headings, and badges.
- KPI tiles, share bars, counts, and timestamps that nobody acts on.
- A modal for a task that needs neither interruption nor protected focus; a modal opened from a modal (use a step inside the first one, an inline section, or a page).
- The same fade-in on every section; motion on every hover.
- Motion that carries no information: a press that shrinks or bounces, a pop or a burst on a like, a field that shakes, a focus ring that glides, digits that roll, a skeleton sheen, a button
  that morphs into a dialog, a custom cursor. The test is in [`motion.md`](motion.md#when-to-animate).
- Visual noise: an icon beside every label, a badge or chip on every row, a border, a card, and a divider around the same group, two or more primary buttons on one screen.

## Layout

- **Hierarchy follows product priority.** Squint at it: the primary element, the secondary element, and the groups still read in order.
- **Group by proximity before containers.** A border or card that only fixes weak spacing goes away.
- **Spacing from the scale** (a 4-unit base); `gap` for sibling rhythm. Rhythm comes from contrast between tight and generous intervals, not one value repeated.
- **Density follows use**: a tool used all day is denser than a page read once.
- **A control sits next to the thing it changes**, and sibling controls share one height.
- **The main content starts above the fold on a 14-inch laptop** (about 1512 by 860 CSS px of page).
- **Selected looks different without moving anything**: never change the font weight on selection or hover. (why: bolder text is wider, so its neighbors shift.)
- **A brand, dependency, or integration shows as its logo, not its name**, with the name as the accessible name and in a tooltip. Where there is no hover (`@media (hover: none)`), the name shows next
  to the logo. No official logo at hand: write the name, never a drawn stand-in.
- **Nested corners are concentric**: an inner radius is the outer radius minus the padding.
- **DOM order, focus order, and visual order agree** at every breakpoint.

## Typography

- **Fewest families and roles** that make the hierarchy clear; size, weight, and space together, not size alone.
- **Reading text at 16 px or more.** Dense tool UI follows the project's scale (13 to 14 px is common), and inputs are 16 px on touch. Respect zoom and user font settings.
- **`text-wrap: balance` on headings, `pretty` on body**; `font-variant-numeric: tabular-nums` in tables and on numbers that change in place, not on body text.
- **Real or nothing**: `font-synthesis: none`, and load every weight and style the design uses.
- **Light text on dark** gets a little more line height and tracking, and a step more weight if the face needs it.
- **Load only the weights used**, with `font-display: swap` and a metric-matched fallback.

## Color

- **Roles, not swatches**: surfaces, text, action, focus, selection, borders, and the semantic states, as tokens. A theme remaps roles.
- **The strongest color owns one role**, usually the primary action; decoration does not spend it.
- **Design dark mode** with its own surface steps and contrast, not an inverted light theme.
- **New palettes in OKLCH**: vary lightness, lower chroma near white and black.

## Responsive

- **Change structure, not only size**: reorder, collapse, or move secondary content behind a disclosure as space shrinks; cap the page container on wide screens, and the line length of long prose. A
  shape change keeps the same content in the same order: a table that becomes cards keeps the name, the values people compare, and the status.
- **A breakpoint goes where the content stops fitting**, not at a device width. Shrink the window until the first thing breaks, in the longest language you ship.
- **Components ask their container** (`@container`, `container-type: inline-size` on the wrapper); media queries are for the page shell. Write queries in `rem` or `em`.
- **Full height is `100dvh`** for an app shell with a bottom bar and `100svh` for a hero, each after a `100vh` fallback. (why: `100vh` on a phone is the tallest viewport, so the bottom of the
  screen sits under the browser toolbar.)
- **A bottom bar stays above the on-screen keyboard** (`interactive-widget=resizes-content` on Android, the visual viewport on iOS).
- **Safe areas**: with `viewport-fit=cover`, every fixed bar pads with `max(<padding>, env(safe-area-inset-*))`.
- **Fluid type and space use `clamp()` with a `rem` term**, and a maximum of at most 2.5 times the minimum, so zoom still works. Page gutters and titles may be fluid; control text, icons, and
  row heights are not.
- **Touch first on small screens**: targets per [`accessibility.md`](accessibility.md#hover-and-targets), no hover-only actions, controls within thumb reach.
- **Width is for layout; `pointer` and `hover` are for input.** Never detect touch from the width or the user agent.
- **No horizontal scroll at 320 CSS px.** No fixed-width layout block; tables, maps, and code scroll inside their own frame.

## Simplify and calm

- **Remove before you restyle.** Each element earns its place: repeated information, decorative noise, and a second way to do the same thing go first.
- **A loud design calms down** through lower saturation, fewer colors, lighter weights, fewer borders and effects, and shorter motion, keeping emphasis on the few things that matter.
- **Personality goes where the moment earns it**: a first success, a milestone, an empty state. Celebration scales down as the action repeats.

## Checklist

Look at each changed view at its smallest and widest supported sizes, at 200% zoom, and in each theme. Fix what one look shows before the next look.

- [ ] The floor holds: contrast, spacing, type, designed states, themed browser surfaces.
- [ ] Nothing from the refuse list was added without the brief asking for it.
- [ ] The main content is above the fold on a 14-inch laptop, and selecting an item moves nothing.
- [ ] At 320 CSS px wide nothing scrolls sideways, and on a phone no control sits under a toolbar, the keyboard, or the notch.
- [ ] A component looks right in each container it appears in.
- [ ] The same content is present, in the same order, at every size.
