# Upstream changes to watch

Read the release notes of a newer mise or pitchfork for these, and test one before a page takes it.

- **HTTP and HTTPS on one proxy** (pitchfork). `proxy.https` picks one of the two for the machine, and the HTTPS port answers a plain request with a redirect. With
  both, services call `http://` names and need no CA variable, and the browser keeps HTTPS.
- **The routed name as `Host`** (pitchfork 2.41.0): `proxy_host_header = "routed"` on a daemon, for an app that reads only `Host`. Not tested through mise.
- **One address for a page and its API** (pitchfork 2.42.0): two services with the same `proxy` label, one with `proxy_path = "/api"`. The page then needs no CORS and no proxy in its dev server
  ([`connect.md`](connect.md#browser-apps)). Not through mise yet: 2026.12.23 takes the shared label for a conflict, and neither service gets an address.
- **Proxy settings with no restart** (pitchfork): the supervisor reads `proxy.enable` only at start, so the first setup on a machine stops every project's services once.
- **Trust with no root on Linux** (pitchfork): `pitchfork proxy trust` writes only the system store. With a user-level store, the browser lock works with no step by hand.
- **A save that the watcher misses** (pitchfork): for `supervisor.watch_interval` (10s) after a `watch` restart it sees no change, see [Symptoms](trouble.md#symptoms).
- **An Authority Key Identifier in the proxy's certificates** (pitchfork): Python 3.13 and later reject them without it, see [`connect.md`](connect.md#certificates). With it, the
  strict-flag line in app code goes.
