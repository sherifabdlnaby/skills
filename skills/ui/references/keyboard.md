# Keyboard support and shortcuts

Covers: tab order, focus, composite widgets, Escape and layers, app shortcuts, shortcut libraries.

## Tab order and focus

- **Tab follows the visual order.** Fix the DOM order, not `tabindex` values above 0.
- **Every interactive element is focusable, and only those.** A clickable `div` becomes a `<button>` or `<a>`; a decorative or hidden element leaves the tab order (`inert`, `hidden`).
- **Focus is always visible.** A `:focus-visible` ring with enough contrast on every background it lands on; sticky headers and overlays never cover the focused element.
- **Focus moves on purpose.** Opening a modal dialog or drawer moves focus into it and traps it there; closing returns focus to the control that opened it. Route changes and deleted items move
  focus to a sensible next target, never to `<body>`.
- **Mouse-only paths get a keyboard path**: hover reveals, drag and drop, right-click menus.
- **A skip link** to the main content on pages with repeated navigation.

## Composite widgets

- **One tab stop per widget.** Tabs, menus, listboxes, toolbars, grids, and radio groups take one Tab stop; arrow keys move inside (roving `tabindex` or `aria-activedescendant`). Home and End jump to
  the ends; typeahead in lists and menus.
- **Follow the ARIA Authoring Practices pattern** for the widget, or let the primitive library do it (see the library rule in SKILL.md). (why: users of assistive tech expect the pattern's keys.)

## Escape and layers

- **Escape closes the top layer only**: a popover inside a dialog closes the popover first. Focus then returns to that layer's trigger.
- **Enter submits and Space toggles** where the native element would; a custom control matches its native counterpart.

## App shortcuts

Add shortcuts for frequent actions in tools people use daily (an editor, a dashboard, a mail or chat client). A marketing page needs none.

- **Discoverable.** Show each shortcut where its action lives (menu item, tooltip, button hint), and list all of them in one place (a `?` overlay, the command palette, or settings).
- **Never steal a reserved key.** Leave browser, OS, and screen-reader shortcuts alone (e.g. ⌘/Ctrl+L, ⌘/Ctrl+W, ⌘/Ctrl+T, ⌘/Ctrl+F unless the app replaces search in its own content, Tab, F6). Prefer
  modifier combinations; single-key shortcuts follow WCAG 2.1.4 (the person can turn them off or remap them, or they work only while their widget has focus).
- **Text fields win.** A shortcut does not fire while focus is in an input, textarea, `contenteditable`, or IME composition, except an explicit modifier combination the field does not use.
- **Platform modifier.** ⌘ on macOS, Ctrl elsewhere, and the hint shows the one for the current platform. Match on `event.key`, and on `event.code` where the physical position matters (layouts
  differ).
- **Scoped.** A shortcut belongs to a scope (global, a view, an open dialog); an open dialog suspends the page's shortcuts.
- **Use the project's shortcut library**, or a small one (e.g. tinykeys, react-hotkeys-hook; cmdk for a command palette), over a hand-written `keydown` switch spread across components.

## Check

Unplug the mouse: walk each changed flow with Tab, Shift+Tab, arrows, Enter, Space, and Escape. Every action is reachable, focus is visible at each step, and no shortcut fires while typing.
