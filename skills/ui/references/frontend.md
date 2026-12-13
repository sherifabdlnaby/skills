# Frontend implementation

Covers: navigation and state, animation, images and media, performance, touch and scroll, theming, hydration, anti-patterns.

## Navigation and state

- **The URL holds the state** a person would share or reload: filters, tabs, pagination, open panels. Use the project's URL-state helper, or a small one (e.g. nuqs).
- **Navigation is an `<a>`** (or the router's link), so Cmd/Ctrl+click and middle-click work. Never `onClick` with `router.push` on a non-link.
- **Destructive actions** get an undo window or a confirmation, never an immediate delete.

## Animation

- **Animate `transform` and `opacity`**; animate layout properties (`width`, `top`, margins) only with a reason. Never `transition: all`; list the properties.
- **Interruptible**: a new input mid-animation takes over from the current state.
- **Ease-out for entrances**, short durations for frequent controls, no motion on high-frequency actions (typing, list navigation).
- **One animation library per surface**; CSS first, a library only for exit animations, shared layout, or gestures.
- **Reduced motion** follows [`accessibility.md`](accessibility.md#motion-and-media).

## Images and media

- **`width` and `height` on every image** (no layout shift); `loading="lazy"` below the fold, `fetchpriority="high"` on the main above-the-fold image; `srcset` and modern formats.
- **Video over animated GIF**: `<video autoplay muted loop playsinline>` with a still fallback.

## Performance

- **Measure before you optimize**: Core Web Vitals (LCP, INP, CLS) and the profiler name the bottleneck.
- **No layout reads in render** (`getBoundingClientRect`, `offsetHeight`); batch reads before writes.
- **Lists past about 50 rows** virtualize or use `content-visibility: auto`.
- **Inputs stay cheap per keystroke**: uncontrolled where possible, expensive work debounced or deferred.
- **Split code by route** and lazy-load heavy, rarely used components; `preconnect` to asset origins.

## Touch and scroll

- **`touch-action: manipulation`** on controls; `overscroll-behavior: contain` in modals, drawers, and sheets.
- **During a drag**: no text selection; the dragged element is `inert`.
- **`autoFocus` sparingly**: desktop only, one primary input; never on mobile, where it opens the keyboard.
- **Never disable zoom** (`user-scalable=no`, `maximum-scale=1`).

## Theming

- **`color-scheme: dark`** on `<html>` for dark themes (scrollbars, form controls); `<meta name="theme-color">` matches the background; a native `<select>` gets explicit colors.

## Hydration

- **Render dates and times so server and client agree**, or render them on the client; `suppressHydrationWarning` only on the element that needs it.
- **A controlled input has `onChange`**, else use `defaultValue`.

## Anti-patterns

Flag on sight: a `div` or `span` with a click handler, `outline: none` with no focus replacement, a form input with no label, an icon button with no name, `onPaste` with `preventDefault`,
hard-coded date and number formats, images with no dimensions, a long `.map()` with no virtualization, a gesture with no click or keyboard path.
