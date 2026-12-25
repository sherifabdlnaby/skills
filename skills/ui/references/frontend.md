# Frontend implementation

Covers: navigation and state, images and media, performance, theming, hydration.

Animation, gestures, and touch behavior are in [`motion.md`](motion.md).

## Navigation and state

- `FE1` **The URL holds the view a person would share or reload**: filters, sort, tabs, pagination, the open record. Use the project's URL-state helper, or a small one (e.g. nuqs).
- `FE2` **Personal layout goes to user settings or local storage**, restored before the first paint: column widths, panel sizes, density, a collapsed sidebar. The test: would the person who gets the
  link want it?
- `FE3` **Navigation is an `<a>`** (or the router's link), so Cmd/Ctrl+click and middle-click work. Never `onClick` with `router.push` on a non-link.
- `FE4` **Back restores the scroll position; a new page starts at the top**; a filter or a sort stays where it is (Next.js: `{ scroll: false }`). Set `history.scrollRestoration = "manual"` only when
  you own the router. Focus rules are in [`keyboard.md`](keyboard.md#tab-order-and-focus).
- `FE5` **A navigation that is still loading when a newer one starts never renders.**
- `FE6` **Destructive actions** get Undo or a confirmation, never a silent delete ([`states.md`](states.md#toasts-and-undo)).

## Images and media

- `FE7` **`width` and `height` on every image** (no layout shift); `loading="lazy"` below the fold, `fetchpriority="high"` on the main above-the-fold image; `srcset` and modern formats.
- `FE8` **Video over animated GIF**: `<video autoplay muted loop playsinline>` with a still fallback.

## Performance

- `FE9` **Measure before you optimize**: Core Web Vitals (LCP, INP, CLS) and the profiler name the bottleneck.
- `FE10` **No layout reads in render** (`getBoundingClientRect`, `offsetHeight`); batch reads before writes.
- `FE11` **Virtualize a list at a few hundred rows, or when the profiler says so**, not before. (why: it breaks find-in-page and needs extra wiring, such as `aria-rowcount` and a mounted focused
  row.) `content-visibility: auto` is the cheaper first step; pagination is often the right answer ([`data.md`](data.md#tables)).
- `FE12` **Inputs stay cheap per keystroke**: uncontrolled where possible, expensive work debounced or deferred.
- `FE13` **Split code by route** and lazy-load heavy, rarely used components; `preconnect` to asset origins.

## Theming

- `FE14` **`color-scheme: dark`** on `<html>` for dark themes (scrollbars, form controls); `<meta name="theme-color">` matches the background; a native `<select>` gets explicit colors.

## Hydration

- `FE15` **The first paint has the final layout**: phone or desktop is chosen in CSS, the session is read on the server, and the theme is set by a script in `<head>`. Never
  `if (!mounted) return null`.
- `FE16` **Render dates, times, and numbers so server and client agree**: the same locale and time zone on both ([`data.md`](data.md#locale)), or render them on the client; `suppressHydrationWarning`
  only on the element that needs it.
- `FE17` **A controlled input has `onChange`**, else use `defaultValue`.
