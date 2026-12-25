# Keyboard support and shortcuts

Covers: tab order, focus, composite widgets, selection, Escape and layers, app shortcuts, shortcut libraries, checklist.

## Tab order and focus

- `KB1` **Tab follows the visual order.** Fix the DOM order, not `tabindex` values above 0.
- `KB2` **Every interactive element is focusable, and only those.** A clickable `div` becomes a `<button>` or `<a>`; a decorative or hidden element leaves the tab order (`inert`, `hidden`).
- `KB3` **Focus is always visible.** A `:focus-visible` ring with enough contrast on every background it lands on; sticky headers and overlays never cover the focused element: `scroll-padding-block`
  on the scroller, at the height of its bars.
- `KB4` **Focus moves on purpose.** Opening a modal dialog or drawer moves focus into it; closing returns focus to the control that opened it. Remember that control when the surface opens. (why:
  Safari does not focus a clicked button, so "the last focused element" is the page body there.)
- `KB5` **A modal makes the rest of the page inert**: `<dialog>` with `showModal()`, the primitive library, or `inert` on everything outside it. A Tab-key handler that wraps focus is not a trap: a
  screen reader still walks into the page behind.
- `KB6` **Initial focus is the first thing to do**: the first field, else the first control that is not Close; in a confirmation of anything destructive, costly, or sent to other people, the button
  that does nothing. `autoFocus` anywhere else: desktop only, one primary input, never on mobile, where it opens the keyboard.
- `KB7` **Focus always has a destination.** Before you remove or hide the focused element, move focus: to the same control in the next row, else in the previous row, else to the empty state's action,
  else to the region's heading. Never to `<body>`, where the next Tab starts from the top of the page.
- `KB8` **A new page starts at its heading.** After a client-side route change, focus the new `h1` (`tabindex="-1"`) and update `document.title`; Back returns to the link that was followed. Scroll
  rules are in [`frontend.md`](frontend.md#navigation-and-state).
- `KB9` **Closed means `hidden` or `inert`**, not transparent: an element at `opacity: 0` still takes Tab.
- `KB10` **Mouse-only paths get a keyboard path**: hover reveals, drag and drop, right-click menus.
- `KB11` **A skip link** to the main content on pages with repeated navigation.

## Composite widgets

- `KB12` **One tab stop per widget.** Tabs, menus, listboxes, toolbars, grids, and radio groups take one Tab stop; arrow keys move inside (roving `tabindex` or `aria-activedescendant`). Home and End
  jump to the ends; typeahead in lists and menus.
- `KB13` **Tabs**: arrow keys move between tabs. Select on focus only when the switch is instant; else on Enter or Space.
- `KB14` **Follow the ARIA Authoring Practices pattern** for the widget, or let the primitive library do it (see the library rule in SKILL.md). (why: users of assistive tech expect the pattern's
  keys.)

## Selection

For any list, grid, or table where people select more than one item:

- `KB15` **One model**: a click selects one item and sets the anchor; Shift-click selects the range from the anchor; Cmd or Ctrl-click toggles one. Shift with the arrow keys extends, Cmd or Ctrl+A
  selects all in the view (with `preventDefault`, so the page text is not selected), Escape clears.
- `KB16` **Select-all shows three states**: none, some (`indeterminate`), all. With paged or server data it says its scope in words: "Select all 2,000".
- `KB17` **The selection is a set of keys, never DOM nodes**, so it survives a refetch, a sort, and virtualization.
- `KB18` **A selected item says so twice**: `aria-selected="true"`, and a cue that is not color alone.

## Escape and layers

- `KB19` **Escape closes the top layer only**: a popover inside a dialog closes the popover first. Focus then returns to that layer's trigger.
- `KB20` **Enter submits and Space toggles** where the native element would; a custom control matches its native counterpart.

## App shortcuts

Add shortcuts for frequent actions in tools people use daily (an editor, a dashboard, a mail or chat client). A marketing page needs none. Where the product wants single-key shortcuts, use the
map people know (`j` and `k` to move, `/` to search, `?` for the list).

- `KB21` **Discoverable.** Show each shortcut where its action lives (menu item, tooltip, button hint, and `aria-keyshortcuts` on the control), and list all of them in one place (a `?` overlay, the
  command palette, or settings).
- `KB22` **Never steal a reserved key.** Leave browser, OS, and screen-reader shortcuts alone (e.g. ⌘/Ctrl+L, ⌘/Ctrl+W, ⌘/Ctrl+T, ⌘/Ctrl+F unless the app replaces search in its own content, Tab, F6).
  Prefer modifier combinations; single-key shortcuts follow WCAG 2.1.4 (the person can turn them off or remap them, or they work only while their widget has focus).
- `KB23` **Text fields win.** A shortcut does not fire while focus is in an input, textarea, `contenteditable`, or IME composition, except an explicit modifier combination the field does not use.
- `KB24` **Movement repeats, actions do not.** A held arrow key keeps moving; an action key ignores `event.repeat`, so a held key archives one row, not twenty.
- `KB25` **A destructive shortcut acts at once and offers Undo**, never a confirm dialog on a key ([`states.md`](states.md#toasts-and-undo)).
- `KB26` **Platform modifier.** ⌘ on macOS, Ctrl elsewhere, and the hint shows the one for the current platform. Match on `event.key`, and on `event.code` where the physical position matters (layouts
  differ).
- `KB27` **Scoped.** A shortcut belongs to a scope (global, a view, an open dialog); an open dialog suspends the page's shortcuts.
- `KB28` **Use the project's shortcut library**, or a small one (e.g. tinykeys, react-hotkeys-hook; cmdk for a command palette), over a hand-written `keydown` switch spread across components.

## Checklist

Unplug the mouse: walk each changed flow with Tab, Shift+Tab, arrows, Enter, Space, and Escape.

- [ ] Every action is reachable, and focus is visible at each step. (KB2, KB3)
- [ ] After each close, delete, and route change, focus is on a named element, never on the page body. (KB7)
- [ ] With a modal open, Tab and a screen reader's cursor stay inside it. (KB5)
- [ ] A multi-select works with Shift, Cmd or Ctrl, and the keyboard alone. (KB15)
- [ ] No shortcut fires while typing, and a held action key acts once. (KB23, KB24)
