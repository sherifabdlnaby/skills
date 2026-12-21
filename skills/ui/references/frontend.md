# Frontend implementation

Covers: navigation and state, images and media, performance, theming, hydration, anti-patterns.

Animation, gestures, and touch behavior are in [`motion.md`](motion.md).

## Navigation and state

- **The URL holds the view a person would share or reload**: filters, sort, tabs, pagination, the open record. Use the project's URL-state helper, or a small one (e.g. nuqs).
- **Personal layout goes to user settings or local storage**, restored before the first paint: column widths, panel sizes, density, a collapsed sidebar. The test: would the person who gets the
  link want it?
- **Navigation is an `<a>`** (or the router's link), so Cmd/Ctrl+click and middle-click work. Never `onClick` with `router.push` on a non-link.
- **Back restores the scroll position; a new page starts at the top.** Set `history.scrollRestoration = "manual"` only when you own the router. Focus rules are in
  [`keyboard.md`](keyboard.md#tab-order-and-focus).
- **A navigation that is still loading when a newer one starts never renders.**
- **Destructive actions** get Undo or a confirmation, never a silent delete ([`states.md`](states.md#toasts-and-undo)).

## Images and media

- **`width` and `height` on every image** (no layout shift); `loading="lazy"` below the fold, `fetchpriority="high"` on the main above-the-fold image; `srcset` and modern formats.
- **Video over animated GIF**: `<video autoplay muted loop playsinline>` with a still fallback.

## Performance

- **Measure before you optimize**: Core Web Vitals (LCP, INP, CLS) and the profiler name the bottleneck.
- **No layout reads in render** (`getBoundingClientRect`, `offsetHeight`); batch reads before writes.
- **Virtualize a list at a few hundred rows, or when the profiler says so**, not before. (why: it breaks find-in-page and needs extra wiring, such as `aria-rowcount` and a mounted focused
  row.) `content-visibility: auto` is the cheaper first step; pagination is often the right answer ([`data.md`](data.md#tables)).
- **Inputs stay cheap per keystroke**: uncontrolled where possible, expensive work debounced or deferred.
- **Split code by route** and lazy-load heavy, rarely used components; `preconnect` to asset origins.

## Theming

- **`color-scheme: dark`** on `<html>` for dark themes (scrollbars, form controls); `<meta name="theme-color">` matches the background; a native `<select>` gets explicit colors.

## Hydration

- **Render dates, times, and numbers so server and client agree**: the same locale and time zone on both ([`data.md`](data.md#locale)), or render them on the client; `suppressHydrationWarning`
  only on the element that needs it.
- **A controlled input has `onChange`**, else use `defaultValue`.

## Anti-patterns

Flag on sight: a `div` or `span` with a click handler, `outline: none` with no focus replacement, a form input with no label, an icon button with no name, `onPaste` with `preventDefault`,
hard-coded date and number formats, `new Date("YYYY-MM-DD")` for a calendar day, images with no dimensions, `transition: all`, a `title` attribute as a tooltip, a list of thousands with no
pagination or virtualization, a gesture with no click or keyboard path.
