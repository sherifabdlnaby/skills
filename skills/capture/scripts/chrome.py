import base64
import fcntl
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CHROMES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
)
WAIT = 30
BUSY = 6
MOVING = 1000
STILL = f"""(async () => {{
  if (document.readyState !== 'complete') await new Promise(r => addEventListener('load', r))
  await document.fonts.ready
  const ends = document.getAnimations().filter(a => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime)).map(a => a.finished.catch(() => {{}}))
  await Promise.race([Promise.all(ends), new Promise(r => setTimeout(r, {MOVING}))])
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))
}})()"""
LONG_LIVED = ("EventSource", "WebSocket", "Ping", "Media")
KEYS = {
    "Enter": (13, "\r"),
    "Tab": (9, ""),
    "Escape": (27, ""),
    "Backspace": (8, ""),
    "ArrowDown": (40, ""),
    "ArrowUp": (38, ""),
    "ArrowLeft": (37, ""),
    "ArrowRight": (39, ""),
    "Space": (32, " "),
    "PageDown": (34, ""),
    "PageUp": (33, ""),
    "Home": (36, ""),
    "End": (35, ""),
    "Delete": (46, ""),
}


class Fail(Exception):
    pass


class Missing(Fail):
    def __init__(self, spec: str, told: str) -> None:
        super().__init__(told)
        self.spec = spec


class Browser:
    def __enter__(self) -> "Browser":
        found = (
            path
            for name in (os.environ.get("CHROME"), *CHROMES)
            if name and (path := shutil.which(name))
        )
        self.path = next(found, None)
        if self.path is None:
            raise Fail(
                "No Chrome, Chromium, Edge or Brave on this machine. Set CHROME to the path of one."
            )
        self.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.log = Path(self.folder.name) / "chrome.log"
        commands_in, self.commands = os.pipe()
        self.replies, replies_out = os.pipe()
        theirs = [
            fcntl.fcntl(fd, fcntl.F_DUPFD, 10) for fd in (commands_in, replies_out)
        ]
        self.unread = bytearray()
        self.loading: dict[str, dict[str, float]] = {}
        self.sent = 0
        with self.log.open("wb") as errors:
            self.process = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    f"import os, sys; os.dup2({theirs[0]}, 3); os.dup2({theirs[1]}, 4); os.execv(sys.argv[1], sys.argv[1:])",
                    self.path,
                    "--headless=new",
                    "--remote-debugging-pipe",
                    f"--user-data-dir={self.folder.name}",
                    "--no-first-run",
                    "--hide-scrollbars",
                    "--force-color-profile=srgb",
                    "about:blank",
                ],
                pass_fds=theirs,
                stderr=errors,
            )
        for fd in (commands_in, replies_out, *theirs):
            os.close(fd)
        return self

    def __exit__(self, *_) -> None:
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()
        os.close(self.commands)
        os.close(self.replies)
        self.folder.cleanup()

    def call(
        self, method: str, session: str | None, params: dict, late: str = ""
    ) -> dict:
        self.sent += 1
        message = {"id": self.sent, "method": method, "params": params}
        if session:
            message["sessionId"] = session
        unsent = memoryview(json.dumps(message).encode() + b"\0")
        while unsent:
            unsent = unsent[os.write(self.commands, unsent) :]
        deadline = time.monotonic() + WAIT
        while True:
            while (end := self.unread.find(b"\0")) >= 0:
                reply = json.loads(self.unread[:end])
                del self.unread[: end + 1]
                self.heard(reply)
                if reply.get("id") == self.sent:
                    if "error" in reply:
                        raise Fail(
                            f"Chrome refused {method}: {reply['error']['message']}."
                        )
                    return reply["result"]
            left = max(0, deadline - time.monotonic())
            if not select.select([self.replies], [], [], left)[0]:
                raise Fail(late or f"Chrome gave no answer to {method} in {WAIT} s.")
            chunk = os.read(self.replies, 1 << 20)
            if not chunk:
                said = self.log.read_text(errors="replace").strip().splitlines()
                raise Fail(
                    f"{Path(self.path).name} stopped{': ' + said[-1] if said else ''}."
                )
            self.unread += chunk

    def heard(self, event: dict) -> None:
        method, params = event.get("method", ""), event.get("params", {})
        loading = self.loading.setdefault(event.get("sessionId", ""), {})
        if method == "Network.requestWillBeSent":
            if params.get("type") not in LONG_LIVED:
                loading[params["requestId"]] = time.monotonic()
        elif method in ("Network.loadingFinished", "Network.loadingFailed"):
            loading.pop(params["requestId"], None)

    def tab(self, width: int, height: int, scale: float, dark: bool = False) -> "Tab":
        target = self.call("Target.createTarget", None, {"url": "about:blank"})
        session = self.call(
            "Target.attachToTarget",
            None,
            {"targetId": target["targetId"], "flatten": True},
        )["sessionId"]
        tab = Tab(self, session)
        tab.resize(width, height, scale)
        tab.call(
            "Emulation.setEmulatedMedia",
            features=[
                {"name": "prefers-reduced-motion", "value": "reduce"},
                {
                    "name": "prefers-color-scheme",
                    "value": "dark" if dark else "light",
                },
            ],
        )
        return tab


class Tab:
    def __init__(self, browser: Browser, session: str) -> None:
        self.browser, self.session = browser, session

    def call(self, method: str, late: str = "", **params) -> dict:
        return self.browser.call(method, self.session, params, late)

    def resize(self, width: int, height: int, scale: float) -> None:
        self.size = (width, height)
        self.call(
            "Emulation.setDeviceMetricsOverride",
            width=width,
            height=height,
            deviceScaleFactor=scale,
            mobile=False,
        )

    def evaluate(self, expression: str, late: str = ""):
        result = self.call(
            "Runtime.evaluate",
            late,
            expression=expression,
            awaitPromise=True,
            returnByValue=True,
        )
        if "exceptionDetails" in result:
            problem = result["exceptionDetails"]
            raise Fail(
                f"The page raised an error: {problem.get('exception', {}).get('description', problem['text']).splitlines()[0].rstrip('.')}."
            )
        return result["result"].get("value")

    def open(self, url: str) -> None:
        self.call("Network.enable")
        refused = self.call("Page.navigate", url=url).get("errorText")
        if refused:
            raise Fail(f"Can't open {url}: {refused}. Check that the app runs.")

    def settle(self) -> None:
        self.call("Page.bringToFront")
        calm = 0
        until = time.monotonic() + BUSY
        while calm < 2 and time.monotonic() < until:
            self.evaluate(STILL, f"The page was not ready in {WAIT} s.")
            calm = 0 if self.loads() else calm + 1

    def loads(self) -> bool:
        started = self.browser.loading.get(self.session, {}).values()
        return any(time.monotonic() - at < BUSY for at in started)

    def picture(
        self, region: tuple | None = None, scale: float = 1, kind: str = "png"
    ) -> bytes:
        clip = {}
        if region:
            x, y, width, height = region
            clip = {
                "clip": {
                    "x": x,
                    "y": y,
                    "width": width,
                    "height": height,
                    "scale": scale,
                }
            }
        self.call("Page.bringToFront")
        quality = {} if kind == "png" else {"quality": 94}
        shot = self.call(
            "Page.captureScreenshot",
            format=kind,
            optimizeForSpeed=kind != "png",
            **quality,
            **clip,
        )
        return base64.b64decode(shot["data"])

    def move(self, x: float, y: float) -> None:
        self.call("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y)

    def click(self, x: float, y: float) -> None:
        self.move(x, y)
        for kind in ("mousePressed", "mouseReleased"):
            self.call(
                "Input.dispatchMouseEvent",
                type=kind,
                x=x,
                y=y,
                button="left",
                clickCount=1,
            )

    def text(self, text: str) -> None:
        self.call("Input.insertText", text=text)

    def press(self, key: str) -> None:
        if key not in KEYS:
            raise Fail(f"'{key}' is not a key. Write one of: {', '.join(KEYS)}.")
        code, text = KEYS[key]
        given = {"key": " " if key == "Space" else key, "windowsVirtualKeyCode": code}
        self.call(
            "Input.dispatchKeyEvent",
            type="keyDown",
            **given,
            **({"text": text} if text else {}),
        )
        self.call("Input.dispatchKeyEvent", type="keyUp", **given)
