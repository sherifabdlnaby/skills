# Visual design

Covers: the floor, defaults to refuse, layout, typography, color, responsive, simplify and calm, check.

Work inside the project's visual system: its tokens, type, palette, and components. These rules sharpen that system; they never replace it unless the person asked for a redesign.

## The floor

Check these on the render at the sizes it ships, together, in one look:

- **Contrast**: per [`accessibility.md`](accessibility.md#contrast-and-color). Secondary text on a colored surface is a darker or lighter shade of that hue, never generic gray or transparency.
- **Spacing**: tight inside a group, generous between groups, more space above a heading than below it.
- **Type**: body measure 45 to 75 characters, clear steps between roles, headings balanced.
- **States**: hover, focus, active, disabled, loading, error, and empty all designed.
- **Browser surfaces themed**: focus ring, text selection, caret, scrollbars, underline offset; `color-scheme` set for dark themes.
- **Depth**: shadows have an offset and a soft blur; a glow around a box is decoration.

## Refuse unless the brief asks for it

These are the defaults that make a UI look generated. Rewrite the element instead:

- A grid of identical icon, heading, and text cards as the page structure; cards inside cards.
- A big-number hero with small labels; a small label (kicker) above every heading; section numbers (01, 02) that carry no sequence.
- Gradient text; glass or blur as decoration; a colored bar down one side of a rounded box; a purple or blue-to-purple gradient theme.
- Emoji or Unicode glyphs as icons (use the project's icon set); monospace as a "technical" look for text that is not code or data.
- A modal for a task that needs neither interruption nor protected focus.
- The same fade-in on every section; motion on every hover.
- Visual noise: an icon beside every label, a badge or chip on every row, a border, a card, and a divider around the same group, two or more primary buttons on one screen.

## Layout

- **Hierarchy follows product priority.** Squint at it: the primary element, the secondary element, and the groups still read in order.
- **Group by proximity before containers.** A border or card that only fixes weak spacing goes away.
- **Spacing from the scale** (a 4-unit base); `gap` for sibling rhythm. Rhythm comes from contrast between tight and generous intervals, not one value repeated.
- **Density follows use**: a tool used all day is denser than a page read once.
- **DOM order, focus order, and visual order agree** at every breakpoint.

## Typography

- **Fewest families and roles** that make the hierarchy clear; size, weight, and space together, not size alone.
- **Body at 16 px or more** on the web; respect zoom and user font settings.
- **`text-wrap: balance` on headings, `pretty` on body**; `font-variant-numeric: tabular-nums` in tables and changing numbers.
- **Light text on dark** gets a little more line height and tracking, and a step more weight if the face needs it.
- **Load only the weights used**, with `font-display: swap` and a metric-matched fallback.

## Color

- **Roles, not swatches**: surfaces, text, action, focus, selection, borders, and the semantic states, as tokens. A theme remaps roles.
- **The strongest color owns one role**, usually the primary action; decoration does not spend it.
- **Design dark mode** with its own surface steps and contrast, not an inverted light theme.
- **New palettes in OKLCH**: vary lightness, lower chroma near white and black.

## Responsive

- **Change structure, not only size**: reorder, collapse, or move secondary content behind a disclosure as space shrinks; cap line length and content width on wide screens.
- **Container queries** for a component that appears in containers of different widths.
- **Touch first on small screens**: 44 px targets, no hover-only actions, controls within thumb reach; `env(safe-area-inset-*)` on full-bleed layouts.

## Simplify and calm

- **Remove before you restyle.** Each element earns its place: repeated information, decorative noise, and a second way to do the same thing go first.
- **A loud design calms down** through lower saturation, fewer colors, lighter weights, fewer borders and effects, and shorter motion, keeping emphasis on the few things that matter.
- **Personality goes where the moment earns it**: a first success, a milestone, an empty state. Celebration scales down as the action repeats.

## Check

Look at each changed view at its smallest and widest supported sizes, at 200% zoom, and in each theme. Fix what one look shows before the next look.
