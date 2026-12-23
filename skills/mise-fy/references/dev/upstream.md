# Upstream changes to watch

Read the release notes of a newer mise or pitchfork for these, and test one before a page takes it.

- **HTTP and HTTPS on one proxy** (pitchfork). `proxy.https` picks one of the two for the machine, and the HTTPS port answers a plain request with a redirect. With
  both, services call `http://` names and need no CA variable, and the browser keeps HTTPS.
- **`proxy = "@"`** ([pitchfork#1222](https://github.com/jdx/pitchfork/pull/1222), in 2.39.0): a service answers at `<namespace>.localhost`, so a repo with one service gets
  `https://acme-web.localhost:8443`, with no part that repeats the repo. mise 2026.12.15 rejects the key: it must pass it and export its `<NAME>_URL`.
- **One namespace for more than one repo, or a system name that is not the repo's:** names like `web.acme.localhost`. Today the second repo fails to register, see
  [Limits](trouble.md#limits). pitchfork 2.41.0 shares a project label between directories (`config add --label <system> --shared`), but mise has no `label` key, and a `mise daemons start` puts the
  repo's own label back. pitchfork declined free hostname patterns ([discussion 1210](https://github.com/jdx/pitchfork/discussions/1210)).
- **Services in the app folders of a monorepo under one namespace** (mise): the second app does not start ([mise#17308](https://github.com/jdx/mise/pull/17308)). With it released, each app folder
  can declare its own services ([Monorepo](../reference-setup-and-patterns.md#monorepo)).
- **The routed name as `Host`** (pitchfork 2.41.0): `proxy_host_header = "routed"` on a daemon, for an app that reads only `Host`. Not tested through mise.
- **Proxy settings with no restart** (pitchfork): the supervisor reads `proxy.enable` only at start, so the first setup on a machine stops every project's services once.
- **Trust with no root on Linux** (pitchfork): `pitchfork proxy trust` writes only the system store. With a user-level store, the browser lock works with no step by hand.
- **A save that the watcher misses** (pitchfork): for `supervisor.watch_interval` (10s) after a `watch` restart it sees no change, see [Symptoms](trouble.md#symptoms).
- **An Authority Key Identifier in the proxy's certificates** (pitchfork): Python 3.13 and later reject them without it, see [`connect.md`](connect.md#certificates). With it, the
  strict-flag line in app code goes.
