import argparse
import io
import json
import re
from pathlib import Path
from string import Template

from PIL import Image

from chrome import Browser, Fail
from page import Page, data_url, encoded

HERE = Path(__file__).resolve().parent
WIDTH = 900
STYLES = {
    "ink": "most changes, and always when something is wrong",
    "paper": "four or more labels on one page, and docs",
    "blueprint": "how something works: an API, a setup, an internal tool",
    "frost": "a launch, a changelog, a post",
}
BACKDROPS = ("tint", "dots", "grid", "night")
MARK_SIZES = {"S": 0.8, "M": 1, "L": 1.3}


class Stage:
    def __init__(self, browser: Browser, density: float) -> None:
        fonts = "".join(
            f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{base64_of(HERE / 'fonts' / name)});font-weight:{weight}}}"
            for family, name, weight in (
                ("Inter", "inter.woff2", "100 900"),
                ("Plex Mono", "plex-mono.woff2", "400 700"),
            )
        )
        page = Template((HERE / "stage.html").read_text()).substitute(
            fonts=fonts, script=(HERE / "stage.js").read_text()
        )
        self.density = density
        self.tab = browser.tab(WIDTH, 800, density)
        frame = self.tab.call("Page.getFrameTree")["frameTree"]["frame"]["id"]
        self.tab.call("Page.setDocumentContent", frameId=frame, html=page)
        self.tab.call(
            "Emulation.setDefaultBackgroundColorOverride",
            color={"r": 0, "g": 0, "b": 0, "a": 0},
        )

    def read(self, page: Page) -> None:
        small = page.image.resize(
            (320, round(320 * page.image.height / page.image.width))
        )
        look = self.tab.evaluate(f"stage.read({json.dumps(data_url(encoded(small)))})")
        theme = page.about.pop("theme", None)
        if theme and re.fullmatch(r"#[0-9a-fA-F]{6}", theme) and not dull(theme):
            look["brand"] = theme
        page.about |= look

    def draw(self, spec: dict) -> tuple[Image.Image, dict]:
        made = self.tab.evaluate(
            f"stage.draw({json.dumps({**spec, 'density': self.density})})"
        )
        self.tab.resize(max(WIDTH, made["width"]), made["height"], self.density)
        shot = self.tab.picture((0, 0, made["width"], made["height"]))
        return Image.open(io.BytesIO(shot)), made


def base64_of(path: Path) -> str:
    return data_url(path.read_bytes()).split(",", 1)[1]


def dull(color: str) -> bool:
    parts = [int(color[i : i + 2], 16) for i in (1, 3, 5)]
    return max(parts) - min(parts) < 40


def must_look(args: argparse.Namespace) -> None:
    if args.style or getattr(args, "bare", False):
        return
    uses = "\n".join(f"  --style {name:10} {use}" for name, use in STYLES.items())
    bare = "\n  --bare             one plain screen that is only there to be read, or many screens in a row"
    raise Fail(
        f"Pick the look that fits. There is no default:\n{uses}{bare if hasattr(args, 'bare') else ''}"
    )


def looks(args: argparse.Namespace) -> dict:
    return {
        "style": args.style or "ink",
        "bare": getattr(args, "bare", False),
        "backdrop": args.backdrop,
        "scale": MARK_SIZES[args.marks],
        "accent": args.accent,
    }
