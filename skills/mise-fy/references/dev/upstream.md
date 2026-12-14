# Upstream changes to watch

Read the release notes of a newer mise or pitchfork for these. Test one before this page takes it.

- **HTTP and HTTPS on one proxy** (pitchfork). `proxy.https` picks one of the two for the machine, and the HTTPS port answers a plain request with a redirect. With
  both, services call `http://` names and need no CA variable, and the browser keeps HTTPS.
- **`proxy = "@"`** ([pitchfork#1222](https://github.com/jdx/pitchfork/pull/1222), merged after 2.38.0): a service answers at `<namespace>.localhost`, so a repo with one service gets
  `https://acme-web.localhost:8443`, with no part that repeats the repo. mise must pass the key and export its `<NAME>_URL`.
- **One namespace for more than one repo:** names like `web.acme.localhost`. Today the second repo fails to register, see [Limits](trouble.md#limits).
- **`:8443` addresses on macOS after a request with no port** ([pitchfork#1215](https://github.com/jdx/pitchfork/issues/1215), fixed after 2.38.0): on 2.38 the report says they stall. Use
  the address with `:8443` only.
- **A save that the watcher misses** (pitchfork): for `supervisor.watch_interval` (10s) after a `watch` restart it sees no change, see [Symptoms](trouble.md#symptoms). With a fix, the
  "save again" line in the README template goes.
- **An Authority Key Identifier in the proxy's certificates** (pitchfork): Python 3.13 and later reject them without it, see [`connect.md`](connect.md#certificates). With it, the
  strict-flag line in app code goes.
