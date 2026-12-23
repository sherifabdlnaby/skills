"""The browser tool that the eval agents get, driven without a model."""

import json
import shutil
import subprocess
from pathlib import Path

CHROME_DEVTOOLS = [
    "npx",
    "-y",
    "chrome-devtools-mcp@1.17.0",
    "--headless",
    "--isolated",
    "--no-usage-statistics",
]
PAGE_JS = (
    Path(__file__).resolve().parents[2] / "skills" / "capture" / "scripts" / "page.js"
)


class Browser:
    """One page in a window of 1040x640. It saves a page like an agent does, into `folder`."""

    def __init__(self, folder: Path) -> None:
        self.folder, self.asked = folder, 0
        shutil.copy(PAGE_JS, folder)

    def __enter__(self) -> "Browser":
        self.process = subprocess.Popen(
            CHROME_DEVTOOLS,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        self.ask(
            "initialize",
            protocolVersion="2025-06-18",
            capabilities={"roots": {}},
            clientInfo={"name": "eval", "version": "1"},
        )
        self.send(method="notifications/initialized")
        self.call("new_page", url="about:blank")
        return self

    def __exit__(self, *_) -> None:
        self.process.terminate()
        self.process.wait()

    def send(self, **message) -> None:
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        self.process.stdin.flush()

    def ask(self, method: str, **params) -> dict:
        self.asked += 1
        self.send(id=self.asked, method=method, params=params)
        for line in self.process.stdout:
            told = json.loads(line)
            if told.get("method") == "roots/list":
                roots = [{"uri": self.folder.resolve().as_uri(), "name": "shots"}]
                self.send(id=told["id"], result={"roots": roots})
            elif told.get("id") == self.asked:
                return told["result"]
        raise RuntimeError("the browser tool stopped")

    def call(self, tool: str, **given) -> None:
        told = self.ask("tools/call", name=tool, arguments=given)
        text = " ".join(part.get("text", "") for part in told["content"])
        if told.get("isError") or text.startswith("Error"):
            raise RuntimeError(f"{tool}: {text}")

    def shot(self, url: str, name: str, click: str = "", phone: bool = False) -> Path:
        size = "390x844x2,mobile" if phone else "1040x640x2"
        self.call("emulate", pageId=2, viewport=size, colorScheme="light")
        self.call("navigate_page", pageId=2, type="url", url=url)
        if click:
            self.call(
                "evaluate_script",
                pageId=2,
                function=f"() => document.querySelector({json.dumps(click)}).click()",
            )
        folder = self.folder.resolve()
        self.call(
            "evaluate_script",
            pageId=2,
            sourcePath=f"{folder}/page.js",
            filePath=f"{folder}/{name}.json",
        )
        self.call(
            "take_screenshot", pageId=2, filePath=f"{folder}/{name}.png", fullPage=True
        )
        return folder / f"{name}.png"
