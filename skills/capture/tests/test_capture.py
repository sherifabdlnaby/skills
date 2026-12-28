"""What capture.py writes for each command, checked on the files and the lines it produces."""

from __future__ import annotations

import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from base64 import b64decode
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = SCRIPTS / "capture.py"
APPROVED = Path(__file__).resolve().parent / "approved"
sys.path.insert(0, str(SCRIPTS))
import clips  # noqa: E402

WHITE, RED, BLUE, DARK = (255, 255, 255), (220, 30, 30), (30, 60, 220), (16, 16, 16)
INK = (23, 25, 30)
CHROMES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "chromium",
)
CHROME = next(filter(None, map(shutil.which, CHROMES)), None)


def seconds(path: Path) -> float:
    return clips.facts(path)[0]


def shown_at(path: Path, second: float, width: int) -> Image.Image:
    wide, tall = clips.size(clips.facts(path)[1])
    return clips.stills(path, [second], (width, round(width * tall / wide)))[0]


def node(
    tag: str, box: tuple, text="", *kids, color=None, look="a|left", **more
) -> dict:
    """An element of a saved page. `color` is what the screenshot shows there."""
    flags = {k: more.pop(k) for k in ("hidden", "covered", "clipped") if k in more}
    attrs = {k.rstrip("_"): v for k, v in more.items()}
    inside = [*([text] if text else []), *kids]
    return {
        "tag": tag,
        "attrs": attrs,
        "box": box,
        "look": look,
        "kids": inside,
        "color": color,
        **flags,
    }


def team(save="Save", rows=("Ada", "Ben", "Cleo"), *more) -> list[dict]:
    items = [node("li", (60, 160 + 30 * i, 300, 30), row) for i, row in enumerate(rows)]
    return [
        node("h1", (60, 30, 80, 36), "Team", id="title"),
        node("button", (700, 40, 120, 40), save, color=BLUE, id="save"),
        node("ul", (60, 160, 300, 30 * len(rows)), "", *items),
        *more,
    ]


def holds(image: Image.Image, color: tuple) -> bool:
    """Whether the color fills some spot of the picture."""
    apart = ImageChops.difference(
        image.convert("RGB"), Image.new("RGB", image.size, color)
    )
    near = apart.convert("L").point(lambda v: 255 if v < 8 else 0)
    return near.reduce(8).getextrema()[1] == 255


def count(image: Image.Image, color: tuple) -> int:
    pixels = image.convert("RGB")
    found = pixels.getcolors(pixels.width * pixels.height)
    return sum(n for n, c in found if max(abs(a - b) for a, b in zip(c, color)) < 8)


def near(image: Image.Image, color: tuple) -> bool:
    """Whether a color fills much of the picture, as well as a video keeps it."""
    pixels = image.resize((64, 48)).convert("RGB").get_flattened_data()
    alike = sum(max(abs(a - b) for a, b in zip(p, color)) < 30 for p in pixels)
    return alike > len(pixels) / 4


class Case(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name: str, text: str) -> Path:
        path = self.dir / name
        path.write_text(text)
        return path

    def image(self, name: str, blocks: dict, size=(1040, 640)) -> Path:
        image = Image.new("RGB", size, WHITE)
        for (x, y, w, h), color in blocks.items():
            image.paste(color, (x, y, x + w, y + h))
        path = self.dir / name
        image.save(path)
        return path

    def shot(
        self,
        name: str,
        parts: list[dict],
        view=(1040, 640),
        tall=None,
        ground=WHITE,
        **more,
    ) -> Path:
        """A screenshot of the whole page at a ratio of 2, with its saved page beside it."""
        wide, tall = view[0], tall or view[1]
        image = Image.new("RGB", (2 * wide, 2 * tall), ground)
        draw = ImageDraw.Draw(image)

        def paint(e: dict) -> None:
            x, y, w, h = e["box"]
            tone = e["color"]
            if tone:
                draw.rectangle((2 * x, 2 * y, 2 * (x + w) - 1, 2 * (y + h) - 1), tone)
            for kid in e["kids"]:
                if isinstance(kid, dict):
                    paint(kid)
                elif "hidden" not in e and "clipped" not in e:
                    draw.text(
                        (2 * x + 4, 2 * y + 4),
                        kid,
                        "white" if tone else "black",
                        font_size=30,
                    )

        for e in parts:
            paint(e)
        path = self.dir / name
        image.save(path)
        saved = {
            "capture": 1, "href": "https://team.test/people", "title": "Team", "icon": None, "theme": None,
            "ratio": 2, "view": view, "scroll": [0, 0], "whole": [wide, tall], "banner": False,
            "root": node("body", (0, 0, wide, tall), "", *parts), **more,
        }  # fmt: skip
        path.with_suffix(".json").write_text(json.dumps(saved))
        return path

    def run_it(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True,
            encoding="utf-8",
            check=False,
            env={**os.environ, "TMPDIR": str(self.dir)},
            cwd=self.dir,
        )

    def made(self, *args, name="out.png") -> tuple[Image.Image, str]:
        out = self.dir / name
        done = self.run_it(*args, "-o", out)
        self.assertEqual(done.returncode, 0, done.stderr)
        with Image.open(out) as image:
            return image.copy(), done.stdout

    def recording(self, size: str = "640x360") -> Path:
        """Red for four seconds, and then blue for one."""
        path = self.dir / "in.mp4"
        subprocess.run(
            [
                *(clips.ffmpeg(), "-v", "error", "-y"),
                *("-f", "lavfi", "-i", f"color=c=0xdc1e1e:s={size}:d=4:r=30"),
                *("-f", "lavfi", "-i", f"color=c=0x1e3cdc:s={size}:d=1:r=30"),
                *(
                    "-filter_complex",
                    "[0][1]concat=n=2",
                    "-pix_fmt",
                    "yuv420p",
                    str(path),
                ),
            ],
            check=True,
        )
        return path

    def in_chrome(self, source: Path) -> dict:
        """What the page wrote as JSON into the element `found`."""
        done = subprocess.run(
            [CHROME, "--headless=new", f"--user-data-dir={self.dir / 'profile'}", "--no-first-run", "--window-size=1040,640", "--allow-file-access-from-files",
             "--virtual-time-budget=9000", "--dump-dom", source.as_uri()],
            capture_output=True, text=True, check=False, timeout=60,
        )  # fmt: skip
        return json.loads(
            html.unescape(
                re.search(r"<pre id=\"found\">(.*)</pre>", done.stdout, re.S)[1]
            )
        )

    def refused(self, *args, name="out.png") -> str:
        out = self.dir / name
        done = self.run_it(*args, "-o", out)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(out.exists())
        return done.stderr


class Find(Case):
    def marked(self, spec: str, *more: dict, **how) -> tuple[int, int, int, int]:
        """Where a redaction of `spec` lands, in CSS pixels."""
        source = self.shot("a.png", team("Save", ("Ada", "Ben", "Cleo"), *more), **how)
        image, _ = self.made("shot", source, "--bare", "--redact", spec)
        dark = Image.new("RGB", image.size, (28, 32, 36))
        apart = ImageChops.difference(image.convert("RGB"), dark).convert("L")
        solid = apart.point(lambda v: 255 if v < 3 else 0).reduce(4)
        left, top, right, bottom = solid.point(
            lambda v: 255 if v == 255 else 0
        ).getbbox()
        page = 864 / 1040 * image.width / 900 / 4
        return tuple(round(v / page) for v in (left, top, right - left, bottom - top))

    def test_an_element_is_found_by_what_a_person_sees(self) -> None:
        table = node(
            "table", (420, 160, 500, 120), "",
            node("tr", (420, 160, 500, 40), "", node("td", (430, 170, 90, 20), "10476"), node("td", (700, 170, 90, 20), "Stuck")),
            node("tr", (420, 200, 500, 40), "", node("td", (430, 210, 90, 20), "10477"), node("td", (700, 210, 90, 20), "Paid", class_="ok big")),
        )  # fmt: skip
        field = node(
            "input", (420, 400, 200, 30), "", placeholder="Work email", type="email"
        )
        for spec, wide, tall in (
            ("text=Ben", 300, 30),
            ("text='save'", 120, 40),
            ("li >> nth=1", 300, 30),
            ('tr:has-text("10477")', 500, 40),
            ('tr:has-text("10477") >> td:nth-child(2)', 90, 20),
            ("text=10476 >> text=Stuck", 90, 20),
            ("td.ok", 90, 20),
            ("ul > li:last-child", 300, 30),
            ("input[type=email]", 200, 30),
            ("text=Work email", 200, 30),
            ("text=Ada & text=Cleo", 300, 90),
            ("li:not(:first-child), #nothing", 300, 30),
        ):
            with self.subTest(spec):
                _, _, w, h = self.marked(spec, table, field)
                self.assertAlmostEqual(w, wide, delta=6)
                self.assertAlmostEqual(h, tall, delta=6)

    def test_a_row_is_found_in_a_list_that_is_no_table(self) -> None:
        rows = [
            node("div", (420, 160 + 50 * i, 400, 50), "", node("b", (430, 170 + 50 * i, 80, 20), name), node("i", (700, 170 + 50 * i, 80, 20), "On"), class_="row")
            for i, name in enumerate(("Rope", "Cleat"))
        ]  # fmt: skip
        _, _, w, h = self.marked('tr:has-text("Cleat")', *rows)
        self.assertAlmostEqual(w, 400, delta=6)

    def test_an_element_under_a_dialog_loses_to_the_one_on_top(self) -> None:
        under = node("button", (420, 300, 80, 30), "Refund", covered=1)
        top = node("button", (420, 400, 160, 30), "Refund")
        _, _, w, _ = self.marked("text=Refund", under, top)
        self.assertAlmostEqual(w, 160, delta=6)

    def test_a_miss_lists_what_is_on_the_page(self) -> None:
        said = self.refused(
            "shot", self.shot("a.png", team()), "--bare", "--point", "text=Save it:X"
        )
        self.assertIn("'Save'", said)

    def test_a_part_that_a_panel_hides_asks_to_scroll(self) -> None:
        hidden = node("p", (420, 300, 80, 30), "Entry", clipped=1)
        source = self.shot("a.png", team("Save", ("Ada",), hidden))
        said = self.refused("shot", source, "--bare", "--point", "text=Entry:Here")
        self.assertIn("Scroll it into view", said)

    def test_a_page_and_a_screenshot_that_do_not_belong_together_stop(self) -> None:
        source = self.shot("a.png", team())
        self.image("a.png", {}, size=(2080, 900))
        self.assertIn("window of 1040x640", self.refused("shot", source, "--bare"))

    def test_the_saved_page_is_read_in_the_wrapping_of_each_tool(self) -> None:
        source = self.shot("a.png", team())
        plain = source.with_suffix(".json").read_text()
        for name, text in (
            ("quoted", json.dumps(plain)),
            ("in a message", f"Script ran and returned:\n```json\n{plain}\n```\n"),
            ("indented", json.dumps(json.loads(plain), indent=2)),
        ):
            with self.subTest(name):
                source.with_suffix(".json").write_text(text)
                self.made("shot", source, "--bare", "--redact", "#save")


class Shot(Case):
    def test_a_hardware_frame_shows_the_whole_shot_and_a_place_for_its_marks(
        self,
    ) -> None:
        for frame, view in (
            ("iphone", (390, 844)),
            ("android", (412, 915)),
            ("laptop", (1040, 640)),
            ("monitor", (1040, 640)),
        ):
            with self.subTest(frame):
                foot = node("i", (0, view[1] - 60, view[0], 30), "", color=RED)
                button = node("b", (120, 300, 160, 40), "Pay", color=BLUE)
                source = self.shot("a.png", [button, foot], view=view)
                image, said = self.made(
                    "shot", source, "--style", "ink", "--frame", frame, "--point", "text=Pay:New"
                )  # fmt: skip
                self.assertIn(f"ink, {frame}", said)
                self.assertIn("check: ok. 1 mark", said)
                self.assertTrue(holds(image, RED) and holds(image, BLUE))

    def test_the_camera_covers_nothing_of_the_shot(self) -> None:
        top = node("i", (150, 6, 90, 30), "", color=RED)
        clock = node("p", (20, 20, 50, 30), "9:41")
        for name, parts, taller in (
            ("a page below the camera", [], True),
            ("a page with its own status bar", [clock], False),
            ("a page with a button in the way", [clock, top], True),
        ):
            with self.subTest(name):
                source = self.shot("a.png", parts, view=(390, 844))
                plain, android, image = (
                    self.made("shot", source, "--style", "ink", "--frame", name)[0]
                    for name in ("phone", "android", "iphone")
                )
                for one in (android, image):
                    ratio = one.height / one.width - plain.height / plain.width
                    self.assertEqual(ratio > 0.06, taller)
                if top in parts:
                    self.assertAlmostEqual(
                        count(image, RED), count(plain, RED), delta=900
                    )

    def test_a_camera_in_the_shot_gets_no_second_one(self) -> None:
        for frame, hole in (
            ("iphone", (132, 11, 126, 37)),
            ("android", (181, 9, 28, 28)),
        ):
            with self.subTest(frame):
                plain = self.image("a.png", {}, size=(390, 844))
                holed = self.image("b.png", {hole: (0, 0, 0)}, size=(390, 844))
                one, other = (
                    self.made("shot", source, "--style", "ink", "--frame", frame, "--scale", "1")[0]
                    for source in (plain, holed)
                )  # fmt: skip
                self.assertEqual(one.size, other.size)

    def test_a_redacted_part_does_not_show_in_the_size_of_the_picture(self) -> None:
        sizes = {
            self.made(
                *("shot", self.image("a.png", blocks, size=(390, 844)), "--scale", "1"),
                *("--style", "ink", "--frame", "iphone", "--redact", "120,0,150,60"),
            )[0].size
            for blocks in ({}, {(150, 16, 85, 22): RED})
        }
        self.assertEqual(len(sizes), 1)

    def test_a_bare_phone_page_has_no_frame_and_refuses_one(self) -> None:
        source = self.shot("a.png", [], view=(390, 844), ground=RED)
        image, _ = self.made("shot", source, "--bare")
        solid = image.crop(
            image.getchannel("A").point(lambda v: 255 * (v == 255)).getbbox()
        )
        self.assertEqual(solid.getpixel((8, solid.height // 2))[:3], RED)
        said = self.refused("shot", source, "--bare", "--frame", "iphone", name="b.png")
        self.assertIn("no frame", said)

    def test_only_a_framed_web_page_has_a_browser_bar(self) -> None:
        source = self.shot("a.png", team())
        for how, bar in (
            (("--style", "ink"), True),
            (("--style", "ink", "--frame", "none"), False),
            (("--style", "ink", "--frame", "monitor"), True),
            (("--style", "ink", "--frame", "monitor", "--no-browser"), False),
            (("--style", "ink", "--no-browser"), False),
            (("--bare",), False),
        ):
            with self.subTest(how):
                image, _ = self.made("shot", source, *how)
                self.assertEqual(count(image, (255, 95, 87)) > 50, bar)
        bare = self.image("plain.png", {})
        said = self.refused(
            "shot", bare, "--style", "ink", "--frame", "browser", name="b.png"
        )
        self.assertIn("--address", said)

    def test_a_title_can_be_read_on_a_backdrop_of_its_own(self) -> None:
        source = self.shot("a.png", team())
        image, _ = self.made(
            "shot", source, "--style", "ink", "--backdrop", "night", "--title", "IIIIII"
        )  # fmt: skip
        head = image.crop((0, 0, image.width, 150)).convert("L")
        self.assertGreater(head.getextrema()[1], 200)

    def test_a_shot_of_another_shape_than_the_screen_is_refused(self) -> None:
        phone = self.shot("a.png", [], view=(390, 844))
        page = self.shot("b.png", team())
        for source, frame in ((phone, "laptop"), (phone, "monitor"), (page, "iphone")):
            with self.subTest(frame):
                said = self.refused("shot", source, "--style", "ink", "--frame", frame)
                self.assertIn("Take it in a window of about", said)

    def test_a_page_asks_for_its_screenshot(self) -> None:
        self.assertIn("screenshot", self.refused("shot", "https://team.test", "--bare"))

    def test_the_check_picture_goes_where_it_is_asked_to(self) -> None:
        check = self.dir / "check.png"
        self.made("shot", self.shot("a.png", team()), "--bare", "--look", check)
        self.assertTrue(check.exists())

    def test_no_look_named_lists_every_look_with_its_use(self) -> None:
        said = self.refused("shot", self.shot("a.png", team()))
        for name in ("ink", "paper", "blueprint", "frost", "--bare"):
            self.assertIn(name, said)

    def test_the_page_keeps_every_pixel_of_a_2x_shot(self) -> None:
        image, _ = self.made("shot", self.shot("a.png", team()), "--style", "ink")
        self.assertAlmostEqual(
            count(image, BLUE), count(Image.open(self.dir / "a.png"), BLUE), delta=900
        )

    def test_bare_is_clear_around_the_page_and_a_style_is_not(self) -> None:
        source = self.shot("a.png", team())
        bare, _ = self.made("shot", source, "--bare")
        styled, _ = self.made("shot", source, "--style", "ink", name="b.png")
        self.assertEqual(bare.convert("RGBA").getpixel((0, 0))[3], 0)
        self.assertEqual(styled.convert("RGBA").getpixel((0, 0))[3], 255)

    def test_a_label_covers_neither_its_target_nor_other_text(self) -> None:
        for style in ("ink", "paper", "blueprint", "frost"):
            with self.subTest(style):
                image, said = self.made(
                    "shot",
                    self.shot("a.png", team()),
                    "--style",
                    style,
                    "--point",
                    "#save:Now saves",
                )
                self.assertIn("check: ok. 1 mark", said)
                self.assertTrue(holds(image, BLUE))

    def test_an_arrow_at_a_row_does_not_end_in_the_row_above(self) -> None:
        rows = [
            node("li", (60, 60 + 40 * i, 900, 40), f"Row {i} " + "text " * 12)
            for i in range(12)
        ]
        source = self.shot("a.png", rows)
        image, _ = self.made(
            "shot",
            source,
            "--style",
            "ink",
            "--accent",
            "#dc1e1e",
            "--point",
            "text=Row 6:This one",
        )
        k = image.width / 900 * 832 / 1040
        top = image.height - 34 * image.width / 900 - 640 * k
        inside = (110 * k, top + 262 * k, 900 * k, top + 296 * k)
        self.assertEqual(count(image.crop(tuple(map(round, inside))), RED), 0)

    def test_marks_with_no_room_are_not_called_ok(self) -> None:
        text = "A text that is far too long for the room that this page has left for it"
        lines = [node("p", (0, 16 * i, 1040, 16), "words " * 60) for i in range(40)]
        source = self.shot(
            "a.png", [*lines, node("b", (500, 300, 60, 20), "Here", id="here")]
        )
        _, said = self.made(
            "shot", source, "--style", "ink", "--point", f"#here:{text}"
        )
        self.assertIn("warning:", said)
        self.assertNotIn("check: ok", said)

    def test_a_brace_with_no_room_beside_it_keeps_its_label_on_the_picture(
        self,
    ) -> None:
        wide = [
            node("dd", (0, 300 + 20 * i, 1040, 20), t)
            for i, t in enumerate(("One", "Two"))
        ]
        source = self.shot("a.png", team("Save", ("Ada",), *wide))
        _, said = self.made(
            "shot", source, "--style", "ink", "--brace", "dd:Both of them"
        )
        self.assertIn("check: ok. 1 mark", said)

    def test_a_selector_with_a_colon_keeps_its_label(self) -> None:
        _, said = self.made(
            "shot",
            self.shot("a.png", team()),
            "--style",
            "ink",
            "--point",
            "li:nth-child(2):Second row",
        )
        self.assertIn("check: ok. 1 mark", said)

    def test_four_marks_move_their_text_under_the_page(self) -> None:
        source = self.shot("a.png", team())
        points = [
            f"--point={s}:Text" for s in ("#save", "#title", "li", "li:nth-child(3)")
        ]
        few, _ = self.made("shot", source, "--style", "paper", *points[:3])
        many, said = self.made("shot", source, "--style", "paper", *points)
        self.assertIn("legend", said)
        self.assertGreater(many.height, few.height)

    def test_a_long_page_is_cut_to_a_window_that_holds_every_mark(self) -> None:
        far = node("b", (60, 900, 80, 20), "Far down", id="far")
        source = self.shot("a.png", team("Save", ("Ada",), far), tall=1500)
        plain, _ = self.made("shot", source, "--style", "ink")
        grown, _ = self.made(
            "shot", source, "--style", "ink", "--point", "#far:Down here"
        )
        whole, _ = self.made("shot", source, "--style", "ink", "--full")
        self.assertLess(plain.height, grown.height)
        self.assertLess(grown.height, whole.height)

    def test_a_close_up_shows_the_spot_larger_and_keeps_the_page(self) -> None:
        source = self.shot("a.png", team())
        plain, _ = self.made("shot", source, "--style", "ink")
        zoomed, said = self.made(
            "shot", source, "--style", "ink", "--zoom", "#save:The button"
        )
        self.assertIn("loupe", said)
        self.assertEqual(zoomed.size, plain.size)
        self.assertGreater(count(zoomed, BLUE), 2 * count(plain, BLUE))

    def test_the_backdrop_ends_one_padding_after_the_furthest_thing(self) -> None:
        small = [node("li", (20, 160, 300, 30), "Ada")]
        for name, view, args in (
            ("a page", (1040, 640), ()),
            ("a phone", (390, 844), ()),
            ("a phone with a label", (390, 844), ("--point", "li:First of the team")),
        ):
            with self.subTest(name):
                source = self.shot("a.png", list(map(dict, small)), view=view)
                image, said = self.made("shot", source, "--style", "ink", *args)
                self.assertIn("ink, phone" if view[0] < 500 else "ink, page", said)
                image = image.convert("RGB")
                ground = Image.new("RGB", image.size, image.getpixel((0, 0)))
                apart = ImageChops.difference(image, ground).convert("L")
                left, _, right, _ = apart.point(
                    lambda v: 255 if v > 60 else 0
                ).getbbox()
                self.assertAlmostEqual(left, image.width - right, delta=12)
                self.assertLess(left, 34 * 3 + 6)

    def test_what_is_under_a_redaction_never_changes_the_output(self) -> None:
        one, other = (
            self.made("shot", self.shot("a.png", team(name)), "--bare", "--redact", "#save", "--zoom", "#save")[0]
            for name in ("Secret", "Hidden")
        )  # fmt: skip
        self.assertEqual(one.tobytes(), other.tobytes())

    def test_a_long_title_moves_the_page_down(self) -> None:
        source = self.shot("a.png", team())
        short, _ = self.made("shot", source, "--style", "ink", "--title", "Short")
        long, _ = self.made(
            "shot", source, "--style", "ink", "--title", "A long title " * 9
        )
        self.assertGreater(long.height, short.height + 60)

    def test_an_emoji_is_left_out_with_a_warning(self) -> None:
        source = self.shot("a.png", team())
        plain, _ = self.made(
            "shot", source, "--style", "ink", "--point", "#save:Now saves"
        )
        image, said = self.made(
            "shot", source, "--style", "ink", "--point", "#save:Now\U0001f389 saves"
        )
        self.assertIn("leaves out \U0001f389", said)
        self.assertEqual(image.tobytes(), plain.tobytes())

    def test_a_console_that_lacks_a_letter_does_not_stop_the_picture(self) -> None:
        source, out = self.shot("a.png", team()), self.dir / "out.png"
        done = subprocess.run(
            [sys.executable, SCRIPT, "shot", source, "-o", out, "--style", "ink", "--title", "Done \U0001f389"],
            capture_output=True, check=False, env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        )  # fmt: skip
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("\U0001f389", done.stdout.decode())

    def test_own_drawing_lands_on_the_region_it_names(self) -> None:
        source = self.shot("a.png", team())
        drawing = self.write(
            "d.svg", '<svg><rect data-at="#title" data-pad="20" fill="#dc1e1e"/></svg>'
        )
        image, _ = self.made("shot", source, "--bare", "--draw", drawing)
        self.assertTrue(holds(image, RED))
        self.write("d.svg", "<svg><foreignObject/></svg>")
        self.assertIn(
            "foreignObject",
            self.refused("shot", source, "--bare", "--draw", drawing, name="no.png"),
        )

    def test_a_picture_without_a_saved_page_takes_regions_in_its_own_pixels(
        self,
    ) -> None:
        shot = self.image("shot.png", {(1400, 80, 240, 80): BLUE}, size=(2080, 1280))
        _, said = self.made(
            "shot", shot, "--style", "ink", "--point", "1400,80,240,80:Now blue"
        )
        self.assertIn("check: ok. 1 mark", said)
        said = self.refused(
            "shot", shot, "--style", "ink", "--point", "#save:Text", name="no.png"
        )
        self.assertIn("X,Y,W,H", said)

    def test_pixels_count_from_the_top_of_the_file_when_the_page_was_scrolled(
        self,
    ) -> None:
        low = node("button", (200, 900, 120, 40), "Low", color=BLUE)
        source = self.shot("a.png", [low], tall=1600, scroll=[0, 500])
        image, _ = self.made("shot", source, "--bare", "--redact", "400,1800,240,80")
        self.assertFalse(holds(image, BLUE))

    def test_a_finished_picture_is_not_taken_for_a_shot(self) -> None:
        self.made("shot", self.shot("a.png", team()), "--bare", name="done.png")
        _, said = self.made("shot", self.dir / "done.png", "--bare", name="again.png")
        self.assertIn("Mark the screenshot that it was made from", said)


class Approved(Case):
    """The look that a person approved. APPROVE=1 writes the pictures again: look at each one before you commit it."""

    def test_every_style_draws_what_was_approved(self) -> None:
        for ground, tone in (("light", (248, 250, 252)), ("dark", (13, 18, 32))):
            parts = [
                node("i", (40, 30, 150, 18), "", color=(125, 140, 165)),
                node("i", (40, 70, 620, 110), "", color=(29, 78, 216)),
                node("i", (860, 120, 120, 36), "", color=(29, 78, 216), id="save"),
            ]
            source = self.shot("a.png", parts, view=(1040, 220), ground=tone)
            for style in ("ink", "paper", "blueprint", "frost"):
                with self.subTest(f"{style}, {ground}"):
                    image, _ = self.made(
                        "shot",
                        source,
                        "--style",
                        style,
                        "--point",
                        "#save:Now saves",
                        "--bracket",
                        "i >> nth=0:Title",
                    )
                    image = image.convert("RGB").reduce(2)
                    approved = APPROVED / f"{style}-{ground}.webp"
                    if os.environ.get("APPROVE"):
                        image.save(approved, lossless=True, method=6)
                    with Image.open(approved) as wanted:
                        self.assertEqual(image.size, wanted.size)
                        apart = ImageChops.difference(image, wanted.convert("RGB"))
                    levels = apart.convert("L").histogram()
                    self.assertLess(sum(levels[24:]) / sum(levels), 0.002)

    def test_the_colors_of_the_page_stay_exact(self) -> None:
        tone = (248, 250, 252)
        source = self.shot("a.png", team(), ground=tone)
        image, _ = self.made("shot", source, "--style", "ink")
        most = max(image.convert("RGB").getcolors(1 << 24))[1]
        self.assertEqual(most, tone)


class Change(Case):
    def change(self, before: list, after: list, *args, **how) -> str:
        one, other = self.shot("a.png", before, **how), self.shot("b.png", after, **how)
        return self.made("change", one, other, "--style", "ink", *args)[1]

    def test_the_layout_follows_the_change(self) -> None:
        bea = ("Ada", "Bea", "Cleo")
        for name, after, args, layout in (
            ("one small button", team("Store"), (), "zoom"),
            ("a wide part", team("Store"), ("--at", "120,40,1560,160"), "stack"),
            ("a narrow part", team("Save", bea), ("--at", "120,40,760,600"), "side"),
            ("a phone", team("Save", bea), ("--phone",), "phone"),
        ):
            with self.subTest(name):
                self.assertIn(f"ink, {layout}", self.change(team(), after, *args))

    def test_a_change_on_every_row_counts_once(self) -> None:
        def side(word: str, end: str, save: str) -> list:
            more = [
                node("p", (500, 200 + 80 * i, 200, 24), f"{word} {i}", id=f"p{i}")
                for i in range(3)
            ]
            return team(save, tuple(n + end for n in ("Ada", "Ben", "Cleo")), *more)

        said = self.change(side("Old", "", "Save"), side("New", "!", "Store"))
        self.assertIn("ink, grid", said)
        self.assertIn("check: ok. 5 marks", said)

    def test_a_new_column_is_named_after_its_head(self) -> None:
        def table(heads: tuple, cells: tuple) -> list:
            def row(tag: str, y: int, texts: tuple) -> dict:
                return node(
                    "tr",
                    (60, y, 900, 40),
                    "",
                    *(
                        node(tag, (70 + 200 * i, y + 8, 90, 20), t)
                        for i, t in enumerate(texts)
                    ),
                )

            return [
                node(
                    "table",
                    (60, 100, 900, 80),
                    "",
                    row("th", 100, heads),
                    row("td", 140, cells),
                )
            ]

        old = table(("Order", "Total"), ("10476", "96"))
        new = table(("Order", "Total", "Carrier"), ("10476", "96", "DHL"))
        said = self.change(old, new, "--layout", "grid")
        self.assertIn("check: ok. 1 mark", said)
        self.assertIn("text=DHL", said)

    def test_each_number_stands_on_the_page_and_on_its_card(self) -> None:
        points = [
            f"--point={s}:Text" for s in ("#save", "#title", "li", "li:nth-child(3)")
        ]
        old, new = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        grid, said = self.made("change", old, new, "--style", "ink", *points)
        self.assertIn("ink, grid", said)
        self.assertTrue(holds(grid.crop((0, 200, grid.width, 1400)), (23, 25, 30)))

    def test_two_phones_and_a_label_have_the_backdrop_up_to_the_edge(self) -> None:
        old, new = ([node("p", (16, 20, 340, 50), text)] for text in ("Old", "New"))
        one, other = (
            self.shot(n, p, view=(390, 844))
            for n, p in (("a.png", old), ("b.png", new))
        )
        image, said = self.made(
            "change",
            one,
            other,
            "--style",
            "ink",
            "--point",
            "p:Red when over the budget you set",
        )
        self.assertIn("ink, phone", said)
        self.assertEqual(image.convert("RGBA").getchannel("A").getextrema()[0], 255)

    def test_pages_of_different_heights_are_cut_to_one_window(self) -> None:
        far = [node("p", (60, 900, 200, 24), text, id="far") for text in ("Old", "New")]
        one = self.shot("a.png", team("Save", ("Ada",), far[0]), tall=1200)
        other = self.shot("b.png", team("Save", ("Ada",), far[1]), tall=1500)
        _, said = self.made(
            "change", one, other, "--style", "ink", "--point", "#far:New text"
        )
        self.assertIn("ink, zoom", said)

    def test_a_clock_is_not_a_change(self) -> None:
        old, new = (node("p", (60, 400, 300, 20), f"Updated {n} s ago") for n in (2, 9))
        rows = ("Ada", "Ben")
        said = self.change(team("Save", rows, old), team("Store", rows, new))
        self.assertIn("ink, zoom", said)
        self.assertIn("is a clock", said)

    def test_an_open_dialog_is_shown_whole(self) -> None:
        def side(field: str) -> list:
            return team("Save", ("Ada",), node(
                "div", (300, 150, 400, 300), "",
                node("i", (300, 150, 400, 20), "", color=RED),
                node("label", (320, 250, 200, 30), field),
                node("i", (300, 430, 400, 20), "", color=BLUE),
                color=WHITE, role="dialog",
            ))  # fmt: skip

        one, other = (
            self.shot("a.png", side("Note")),
            self.shot("b.png", side("Reason")),
        )
        image, _ = self.made(
            "change", one, other, "--style", "ink", "--point", "text=Reason:New"
        )
        half = image.crop((image.width // 2, 0, image.width, image.height))
        self.assertTrue(holds(half, RED) and holds(half, BLUE))

    def test_one_page_in_light_and_dark(self) -> None:
        light = self.shot("a.png", team())
        dark = self.shot("b.png", team(), ground=DARK)
        image, said = self.made("change", light, dark, "--style", "ink")
        half = image.height // 2
        top, bottom = (image.crop((0, y, image.width, y + half)) for y in (0, half))
        self.assertTrue(holds(top, WHITE) and holds(bottom, DARK))
        self.assertNotIn("no mark", said)

    def test_a_part_that_only_moved_is_not_a_change(self) -> None:
        old = node("b", (500, 300, 80, 20), "Beside")
        new = (
            node("b", (600, 300, 80, 20), "Beside"),
            node("b", (500, 300, 80, 20), "New one"),
        )
        said = self.change(team("Save", ("Ada",), old), team("Save", ("Ada",), *new))
        self.assertNotIn("grid", said)
        self.assertNotIn("Beside", said)

    def test_a_change_with_no_mark_is_named(self) -> None:
        said = self.change(
            team(), team("Store", ("Ada", "Bea", "Cleo")), "--point", "#save:New word"
        )
        self.assertRegex(said, r"warning: 1 more change with no mark: text=Bea")

    def test_a_redaction_covers_the_part_where_it_stands_on_each_side(self) -> None:
        old, new = (
            node("b", (400, y, 90, 40), "", color=RED, id="key") for y in (300, 420)
        )
        one = self.shot("a.png", team("Save", ("Ada",), old))
        other = self.shot("b.png", team("Store", ("Ada",), new))
        image, _ = self.made(
            "change",
            one,
            other,
            "--style",
            "ink",
            "--at",
            "600,500,800,600",
            "--redact",
            "#key",
        )
        self.assertFalse(holds(image, RED))

    def test_identical_sides_say_so_and_write_nothing(self) -> None:
        source, out = self.shot("a.png", team()), self.dir / "out.png"
        done = self.run_it("change", source, source, "--style", "ink", "-o", out)
        self.assertEqual(done.returncode, 0)
        self.assertIn("identical", done.stdout)
        self.assertFalse(out.exists())

    def test_sides_of_different_sizes_stop_with_an_error(self) -> None:
        one, other = self.image("a.png", {}), self.image("b.png", {}, size=(900, 640))
        self.assertIn("1040x640", self.refused("change", one, other, "--style", "ink"))


class Film(Case):
    def test_a_flow_is_filmed_to_its_result_with_its_steps(self) -> None:
        field = node("input", (400, 300, 300, 40), "", id="name")
        filled = node("input", (400, 300, 300, 40), "", color=RED, id="name")
        done = node("p", (400, 420, 200, 60), "", color=(20, 160, 60), role="status")
        stills = [
            self.shot(f"{i}.png", team("Save", ("Ada",), *more))
            for i, more in enumerate(((field,), (filled,), (filled, done)))
        ]
        out = self.dir / "out.mp4"
        said = self.run_it(
            "film",
            *stills,
            "--style",
            "ink",
            "--do",
            "type #name:Type a name",
            "--do",
            "click text=Save:Save it",
            "-o",
            out,
        )
        self.assertEqual(said.returncode, 0, said.stderr)
        self.assertGreater(seconds(out), 3)
        shown = [shown_at(out, at, 960) for at in (0.1, seconds(out) - 0.2)]
        self.assertFalse(holds(shown[0], (20, 160, 60)))
        reds = [
            sum(
                1
                for p in shown_at(out, at, 480).resize((96, 72)).get_flattened_data()
                if p[0] > 150 and p[1] < 90
            )
            for at in (0.2, 1.8, 3)
        ]
        self.assertEqual(reds[0], 0)
        self.assertGreater(reds[2], 0)

    def test_a_result_after_several_steps_is_a_step_that_the_camera_goes_to(
        self,
    ) -> None:
        stills = [self.shot(f"{i}.png", team(f"Save {i}")) for i in range(3)]
        steps = ("--do", "click #save:First", "--do", "click #save:Second")
        for args, how in ((steps, "follow"), (("--do", "click #save:First"), "marks")):
            shots = stills[: len(args) // 2 + 1]
            done = self.run_it(
                "film",
                *shots,
                "--style",
                "ink",
                *args,
                "--result",
                "#title:Done",
                "-o",
                self.dir / "out.mp4",
            )
            self.assertIn(f"ink, {how}", done.stdout)

    def test_a_film_can_be_a_gif(self) -> None:
        one, other = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        self.run_it(
            *("film", one, other, "-o", "out.gif", "--style", "ink"),
            *("--do", "click #save:Save"),
        )
        self.assertEqual(clips.size(clips.facts(self.dir / "out.gif")[1])[0], 960)

    def test_a_film_needs_one_shot_more_than_it_has_steps(self) -> None:
        source = self.shot("a.png", team())
        said = self.refused("film", source, source, "--style", "ink", name="out.mp4")
        self.assertIn("one after each step", said)


class Clip(Case):
    def test_pauses_are_cut_unless_they_are_kept(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"
        self.run_it("clip", source, "-o", out, "--bare")
        cut = seconds(out)
        self.run_it("clip", source, "-o", out, "--bare", "--keep-pauses")
        self.assertLess(cut, 4)
        self.assertGreater(seconds(out), 5)

    def test_a_caption_adds_a_bar_under_the_clip(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"

        def shape(*args) -> float:
            self.run_it("clip", source, "-o", out, "--bare", *args)
            wide, tall = clips.size(clips.facts(out)[1])
            return tall / wide

        plain = shape()
        self.assertAlmostEqual(plain, 360 / 640, places=2)
        self.assertGreater(
            shape("--caption", "0-4:Red", "--caption", "4-5:Blue"), plain
        )

    def test_a_mark_shows_in_its_seconds_and_a_text_gets_time_to_be_read(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"
        point = "0-3.9:300,120,80,60:Four words to read"
        self.run_it("clip", source, "-o", out, "--style", "ink", "--point", point)
        self.assertGreater(count(shown_at(out, 1, 1440), INK), 500)
        self.assertLess(count(shown_at(out, seconds(out) - 0.3, 1440), INK), 100)
        red = [near(shown_at(out, at, 1440), RED) for at in (0.5, 1.5)]
        self.assertEqual(red, [True, True])

    def test_a_part_leaves_out_the_rest_and_keeps_the_seconds(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"
        self.run_it(
            *("clip", source, "-o", out, "--style", "ink", "--part", "3.5-5"),
            *("--point", "4.2-5:300,120,80,60:Blue"),
        )
        self.assertLess(seconds(out), 3.8)
        self.assertTrue(near(shown_at(out, 0.2, 1440), RED))
        self.assertLess(count(shown_at(out, 0.2, 1440), INK), 100)
        self.assertGreater(count(shown_at(out, 1.6, 1440), INK), 300)

    def test_the_camera_covers_nothing_that_a_recording_shows_later(self) -> None:
        source, out = self.dir / "in.mp4", self.dir / "out.mp4"
        late = "drawbox=x=156:y=12:w=80:h=24:color=0xdc1e1e:t=fill:enable='gte(t,2)'"
        subprocess.run(
            [
                *(clips.ffmpeg(), "-v", "error", "-y", "-f", "lavfi"),
                *("-i", "color=c=white:s=390x844:d=4:r=30", "-vf", late),
                *("-pix_fmt", "yuv420p", source),
            ],
            check=True,
        )
        done = self.run_it(
            "clip", source, "-o", out, "--style", "ink", "--frame", "iphone"
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        last = shown_at(out, seconds(out) - 0.3, 1440).convert("RGB")
        red = sum(
            r > 150 and g < 90 and b < 90 for r, g, b in last.get_flattened_data()
        )
        self.assertGreater(red, 1500)

    def test_the_check_picture_of_a_gif_shows_its_marks(self) -> None:
        source = self.recording()
        point = ("--point", "0-3.9:300,120,80,60:Red", "--style", "ink")
        self.run_it("clip", source, "-o", "a.gif", *point)
        done = self.run_it("look", "a.gif", "-o", "look.png")
        with Image.open(self.dir / "look.png") as check:
            self.assertLess(check.height, 320)
            self.assertGreater(count(check, INK), 100)
        self.assertEqual(done.returncode, 0)

    def test_the_sheet_shows_when_a_recording_stands_still_and_places_the_marks(
        self,
    ) -> None:
        source, sheet = self.recording(), self.dir / "sheet.png"
        said = self.run_it("look", source, "-o", sheet).stdout
        self.assertIn("in.mp4  640x360", said)
        done = self.run_it(
            *("clip", source, "-o", "out.mp4", "--style", "ink", "--sheet", sheet),
            *("--redact", "8,28,366,206"),
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(near(shown_at(self.dir / "out.mp4", 0.2, 1440), RED))

    def test_a_moment_with_no_frame_of_its_own_shows_the_one_before(self) -> None:
        full, sparse = self.recording(), self.dir / "sparse.mp4"
        thin = ("-vf", "mpdecimate", "-fps_mode", "vfr")
        subprocess.run(
            [clips.ffmpeg(), "-v", "error", "-y", "-i", full, *thin, sparse], check=True
        )
        self.assertTrue(near(shown_at(sparse, 2, 640), RED))

    def test_a_phone_recording_stands_in_a_phone_of_a_normal_size(self) -> None:
        source, out = self.recording("390x844"), self.dir / "out.mp4"
        self.run_it("clip", source, "-o", out, "--style", "ink")
        wide, tall = clips.size(clips.facts(out)[1])
        self.assertEqual(wide, 1440)
        self.assertLess(tall, 1200)

    def test_the_file_names_its_colors_and_options_are_checked(self) -> None:
        source = self.recording()
        self.run_it("clip", source, "-o", "out.mp4", "--bare")
        self.assertIn("bt709", clips.facts(self.dir / "out.mp4")[1])
        for options, told in (
            (("-o", "a.gif", "--fps", "15"), "10, 20, 25 or 50"),
            (("-o", "a.gif", "--crf", "20"), "--crf does nothing"),
            (("-o", "a.mp4", "--colors", "64"), "--colors does nothing"),
            (("-o", "a.webm"), ".mp4"),
        ):
            with self.subTest(options):
                done = self.run_it("clip", source, "--bare", *options)
                self.assertIn(told, done.stderr)
        self.run_it("clip", source, "-o", "b.gif", "--bare", "--width", "320")
        self.assertEqual(clips.size(clips.facts(self.dir / "b.gif")[1])[0], 320)


def held(page: Path) -> list[Image.Image]:
    """The pictures in an HTML block, without its backdrop."""
    found = re.findall(
        r'<img[^>]* src="data:image/webp;base64,([^"]+)"', page.read_text()
    )
    return [Image.open(io.BytesIO(b64decode(one))) for one in found]


class Blocks(Case):
    def block(self, *args, name="out.html") -> tuple[Path, str]:
        done = self.run_it(*args, "--style", "ink", "-o", self.dir / name)
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.dir / name, done.stdout

    def test_compare_reports_the_share_that_changed(self) -> None:
        one = self.image("a.png", {(100, 100, 104, 64): BLUE})
        other = self.image("b.png", {(100, 100, 104, 64): RED})
        page, said = self.block("compare", one, other)
        self.assertIn("1.0% changed", said)
        self.assertEqual(len(held(page)), 2)

    def test_a_change_of_a_few_shades_of_blue_is_not_called_identical(self) -> None:
        one = self.image("a.png", {(100, 100, 300, 300): (30, 60, 220)})
        other = self.image("b.png", {(100, 100, 300, 300): (30, 60, 224)})
        page, said = self.block("compare", one, other)
        self.assertNotIn("identical", said)
        self.assertEqual(len(held(page)), 2)

    def test_a_pair_that_did_not_change_is_named_and_left_out(self) -> None:
        one, other = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        page, said = self.block(
            "compare", one, other, one, one, "--states", "Light,Dark"
        )
        self.assertIn("identical in Dark", said)
        self.assertEqual(len(held(page)), 2)

    def test_screens_without_a_name_each_are_refused(self) -> None:
        one, other = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        for args in (
            ("states", one, other),
            ("states", one, other, "--names", "Light"),
            ("compare", one, other, one, other),
        ):
            with self.subTest(args):
                said = self.refused(*args, "--style", "ink", name="no.html")
                self.assertIn("name", said)

    def test_private_data_is_covered_in_every_screen_that_has_it(self) -> None:
        one, other = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        page, _ = self.block(
            "states", one, other, "--names", "A,B", "--redact", "#save"
        )
        for image in held(page):
            self.assertFalse(holds(image, BLUE))

    def test_a_player_holds_one_picture_for_each_change(self) -> None:
        page, _ = self.block("player", self.recording())
        first, *_, last = held(page)
        self.assertTrue(near(first, RED))
        self.assertTrue(near(last, BLUE))
        self.assertLess(len(held(page)), 5)

    def test_a_part_of_a_recording_leaves_the_rest_out(self) -> None:
        page, _ = self.block("player", self.recording(), "--part", "1-3")
        self.assertFalse(any(near(image, BLUE) for image in held(page)))

    @unittest.skipUnless(CHROME, "needs Chrome")
    def test_joined_blocks_work_apart_and_need_no_script(self) -> None:
        """https://github.com/orgs/community/discussions/214960: the tab of a pull request puts the page in with innerHTML, so a <script> of its own never runs."""
        shots = [self.shot(f"{i}.png", team(f"Save {i}")) for i in range(3)]
        made = [
            self.block(*args, name=f"{args[0]}.html")[0].read_text()
            for args in (
                ("compare", *shots[:2], *shots[1:], "--states", "One,Two"),
                ("states", *shots, "--names", "A,B,C"),
                ("steps", *shots, "--do", "click #save:Go", "--do", "click #save:On"),
                ("hotspots", shots[0], "--point", "#save:Saves", "--point", "#title:Name"),
                ("player", self.recording()),
            )
        ]  # fmt: skip
        page = self.write(
            "page.html",
            "<!doctype html><script>addEventListener('load', async () => {"
            f"document.body.innerHTML = {json.dumps(''.join(made)).replace('</', '<\\/')};"
            """
            const [compare, states, steps, hotspots, player] = document.querySelectorAll('.capture')
            const seen = (block, what) => [...block.querySelectorAll(what)].map((e, i) => getComputedStyle(e).display == 'none' ? '' : i).join('')
            const press = (block, text) => [...block.querySelectorAll('button, label')].find(e => e.textContent == text).click()
            const range = compare.querySelector('.range'), told = {}, hint = e => getComputedStyle(e.querySelector('.hint')).visibility
            told.hint = [hint(compare)]
            range.value = 20; range.dispatchEvent(new Event('input', { bubbles: true }))
            press(compare, 'Two')
            told.compare = [seen(compare, '.shot'), compare.style.getPropertyValue('--split')]
            told.untouched = seen(states, '.shot'); told.hint.push(hint(compare), hint(states))
            press(states, 'C'); told.states = [seen(states, '.shot')]
            press(states, 'All'); told.states.push(seen(states, '.shot'))
            press(steps, 'Next'); steps.querySelectorAll('.target')[1].click(); press(steps, 'Next')
            told.steps = [seen(steps, '.shot'), steps.querySelector('output').value]
            hotspots.querySelectorAll('.pin')[1].click(); told.hotspots = [seen(hotspots, '.lit')]
            hotspots.querySelectorAll('.pin')[1].click(); told.hotspots.push(seen(hotspots, '.lit'))
            press(player, '+1 frame'); told.player = [player.querySelector('.clock').textContent]
            player.scrub.value = 270; player.oninput(); told.player.push(player.querySelectorAll('.layer:not(.on)').length)
            document.documentElement.innerHTML = '<pre id=found></pre>'; document.getElementById('found').textContent = JSON.stringify(told)
            })</script><body>""",
        )
        self.assertEqual(
            self.in_chrome(page),
            {
                "compare": ["1", "20%"],
                "untouched": "0",
                "hint": ["visible", "hidden", "visible"],
                "states": ["2", "012"],
                "steps": ["2", "3 of 3"],
                "hotspots": ["1", ""],
                "player": ["0.02 s", 0],
            },
        )


class Writes(Case):
    def test_a_command_writes_only_the_files_that_it_is_told_to(self) -> None:
        one, other = self.shot("a.png", team()), self.shot("b.png", team("Store"))
        clip = ("film", one, other, "--style", "ink", "--do", "click #save:Save")
        for args, names in (
            (("shot", one, "--bare", "-o", "1.png"), {"1.png"}),
            (
                ("shot", one, "--bare", "-o", "2.png", "--look", "2l.png"),
                {"2.png", "2l.png"},
            ),
            (("change", one, other, "--style", "ink", "-o", "3.png"), {"3.png"}),
            (
                ("compare", one, other, "--style", "ink", "-o", "4.html"),
                {"4.html"},
            ),
            ((*clip, "-o", "5.mp4"), {"5.mp4"}),
            (("clip", "5.mp4", "-o", "6.gif", "--bare"), {"6.gif"}),
            (("look", "1.png", "-o", "7.png"), {"7.png"}),
            (
                ("shot", one, "--style", "ink", "--point", "#none:X", "-o", "8.png"),
                set(),
            ),
        ):
            with self.subTest(args[0]):
                before = set(self.dir.rglob("*"))
                self.run_it(*args)
                new = {p.name for p in set(self.dir.rglob("*")) - before}
                self.assertEqual(new, names)


class Look(Case):
    def tokens(self, *args) -> int:
        done = self.run_it("look", *args, "-o", self.dir / "look.png")
        self.assertEqual(done.returncode, 0, done.stderr)
        return int(re.search(r"about (\d+) tokens", done.stdout)[1])

    def test_a_check_picture_is_small(self) -> None:
        self.assertLess(self.tokens(self.image("a.png", {}, size=(2250, 1565))), 700)

    def test_a_marked_spot_is_shown_apart_and_sharp(self) -> None:
        source = self.shot("a.png", team())
        small = self.dir / "look.png"
        self.made(
            "shot",
            source,
            "--style",
            "ink",
            "--point",
            "#save:Now saves",
            "--look",
            small,
        )
        with Image.open(small) as check:
            whole = check.crop((0, 0, 388, 270))
            self.assertGreater(count(check, BLUE), 3 * count(whole, BLUE))

    def test_a_region_read_from_the_sheet_covers_that_spot_of_the_shot(self) -> None:
        spot = {(1400, 800, 240, 80): BLUE}
        shots = [
            self.image("wide.png", {}, size=(2080, 1280)),
            self.image("tall.png", {}, size=(780, 1688)),
            self.image("mine.png", spot, size=(2080, 1280)),
        ]
        sheet = self.dir / "sheet.png"
        for given in (shots, shots[-1:]):
            with self.subTest(pictures=len(given)):
                self.assertEqual(self.run_it("look", *given, "-o", sheet).returncode, 0)
                with Image.open(sheet) as seen:
                    apart = ImageChops.difference(
                        seen.convert("RGB"), Image.new("RGB", seen.size, BLUE)
                    )
                left, top, right, bottom = (
                    apart.convert("L").point(lambda v: 255 if v < 8 else 0).getbbox()
                )
                where = f"{left - 1},{top - 1},{right - left + 2},{bottom - top + 2}"
                image, _ = self.made(
                    *("shot", shots[-1], "--bare"),
                    *("--sheet", sheet, "--redact", where),
                )
                self.assertFalse(holds(image, BLUE))
                self.assertTrue(holds(image, (28, 32, 36)))

    def test_a_region_on_another_picture_of_the_sheet_is_refused(self) -> None:
        one, other = (self.image(f"{n}.png", {}, size=(2080, 1280)) for n in "ab")
        sheet = self.dir / "sheet.png"
        self.run_it("look", one, other, "-o", sheet)
        said = self.refused(
            *("shot", other, "--bare", "--sheet", sheet, "--redact", "40,60,20,20")
        )
        self.assertIn("is not on b.png", said)

    def test_a_sheet_never_grows_to_where_a_model_shrinks_it(self) -> None:
        many = [self.image(f"{n}.png", {}, size=(1300, 800)) for n in range(20)]
        sheet = self.dir / "sheet.png"
        done = self.run_it("look", *many, "-o", sheet)
        with Image.open(sheet) as image:
            self.assertLessEqual(max(image.size), 2576)
        self.assertLessEqual(int(re.search(r"about (\d+)", done.stdout)[1]), 4784)
        self.assertRegex(done.stdout, r"second `look`: .*19\.png")


class Batch(Case):
    def batch(self, *args, lines: str) -> subprocess.CompletedProcess:
        command = [sys.executable, SCRIPT, "batch", *args]
        return subprocess.run(
            command, input=lines, capture_output=True, encoding="utf-8", cwd=self.dir
        )

    def test_every_good_line_makes_its_picture_and_one_sheet_shows_them(self) -> None:
        self.shot("a.png", team())
        self.shot("b.png", team("Store"))
        done = self.batch(
            *("--style", "ink", "--look", "all.png"),
            lines="""
                # the feature
                shot a.png -o 1.png --point 'li:has-text("Ada"):Joined today'
                shot a.png -o 2.png --point 'text=Nobody:Not here'
                shot b.png -o 3.png --bare
            """,
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("line 4", done.stdout)
        made = {p.name for p in self.dir.glob("*.png")}
        self.assertEqual(made, {"a.png", "b.png", "1.png", "3.png", "all.png"})
        self.assertIn("check: ok. 1 mark", done.stdout)

    def test_a_line_is_read_as_a_shell_reads_it(self) -> None:
        self.shot("a.png", team())
        done = self.batch(
            *("--style", "ink"),
            lines="shot a.png -o 1.png --point text=Ada:Isn't\nshot a.png -o 2.png --point #save:Saves",
        )
        self.assertRegex(done.stdout, "line 1.*quot")
        self.assertIn("check: ok. 1 mark", done.stdout)

    def test_the_pictures_of_a_batch_share_a_backdrop_only_when_asked(self) -> None:
        self.shot("blue.png", [node("p", (100, 100, 800, 300), "", color=BLUE)])
        self.shot("red.png", [node("p", (100, 100, 800, 300), "", color=RED)])

        def grounds(*how: str) -> set[tuple]:
            lines = "shot blue.png -o 1.png\nshot red.png -o 2.png"
            self.batch("--style", "ink", *how, lines=lines)
            return {Image.open(self.dir / f"{n}.png").getpixel((4, 4)) for n in "12"}

        self.assertEqual(len(grounds()), 2)
        self.assertEqual(len(grounds("--shared-backdrop")), 1)

    def test_a_sheet_is_only_for_the_pictures_that_need_it(self) -> None:
        self.shot("named.png", team())
        plain = self.image("plain.png", {}, size=(2080, 1280))
        self.run_it("look", plain, "-o", "sheet.png")
        done = self.batch(
            *("--style", "ink", "--sheet", "sheet.png"),
            lines="shot named.png -o 1.png --point 'text=Save:Saves'\nshot plain.png -o 2.png --point '300,200,60,20:Here'",
        )
        self.assertEqual(done.returncode, 0, done.stdout)


class Listed(Case):
    """What simulator tools print, as in agent-device 0.22, idb and mobile-mcp 1.0."""

    SIZE = (1179, 2556)
    SPOT = (60, 600, 300, 120)

    def listing(self, ratio: float) -> dict[str, object]:
        x, y, w, h = (v / ratio for v in self.SPOT)
        wide, tall = (v / ratio for v in self.SIZE)
        area = {"x": x, "y": y, "width": w, "height": h}
        screen = {"x": 0, "y": 0, "width": wide, "height": tall}
        return {
            "nodes with a rect": {
                "success": True,
                "data": {
                    "nodes": [
                        {"index": 0, "type": "Application", "label": "Bank", "rect": screen},
                        {"index": 1, "type": "Button", "label": "Pay", "rect": area, "enabled": True},
                    ]
                },
            },
            "nested with a frame": [
                {
                    "type": "Application", "AXLabel": "Bank", "AXFrame": "{{0, 0}, {393, 852}}", "frame": screen,
                    "children": [{"type": "Button", "AXLabel": "Pay", "AXValue": None, "frame": area, "children": []}],
                }
            ],
            "coordinates and no screen": [
                {"type": "Button", "text": "", "label": "Pay", "coordinates": area},
                {"type": "Other", "label": "Row", "coordinates": {**area, "x": 0, "y": tall - h, "width": wide * 0.95}},
            ],
        }  # fmt: skip

    def test_an_element_is_found_by_its_name_in_points_and_in_pixels(self) -> None:
        x, y, w, h = self.SPOT
        for unit, ratio in (("points", 3), ("pixels", 1)):
            for name, listed in self.listing(ratio).items():
                with self.subTest(name, unit=unit):
                    shot = self.image("a.png", {self.SPOT: BLUE}, size=self.SIZE)
                    text = json.dumps(listed)
                    shot.with_suffix(".json").write_text(f"Found: {text}")
                    image, said = self.made("shot", shot, "--bare", "--redact", "text=Pay")  # fmt: skip
                    self.assertFalse(holds(image, BLUE))
                    self.assertTrue(holds(image, (28, 32, 36)))
                    self.assertIn("phone", said)

    def test_a_file_that_names_nothing_leaves_the_pixels(self) -> None:
        shot = self.image("a.png", {(400, 200, 240, 80): BLUE}, size=(2080, 1280))
        for text in ('{"name": "a package"}', "a,b,c", ""):
            with self.subTest(text):
                shot.with_suffix(".json").write_text(text)
                image, said = self.made(
                    "shot", shot, "--bare", "--redact", "400,200,240,80"
                )
                self.assertFalse(holds(image, BLUE))
                self.assertIn("a.json names nothing", said)
                said = self.refused(
                    "shot", shot, "--bare", "--redact", "text=Pay", name="no.png"
                )
                self.assertIn("X,Y,W,H", said)


@unittest.skipUnless(CHROME, "needs Chrome")
class SavedPage(Case):
    """page.js in a browser."""

    def saved(self, body: str, head="") -> dict:
        script = (SCRIPTS / "page.js").read_text()
        source = self.write(
            "a.html",
            f"<!doctype html><title>Team</title>{head}<body style='margin:0'>{body}<script>addEventListener('load', () => ({script})().then(found => {{"
            "document.documentElement.innerHTML = '<pre id=found></pre>'; document.getElementById('found').textContent = JSON.stringify(found) }))</script>",
        )
        return self.in_chrome(source)

    def every(self, e: dict) -> list[dict]:
        kids = [k for k in e.get("kids", []) if isinstance(k, dict)]
        return [e, *(o for k in kids for o in self.every(k))]

    def test_it_holds_what_a_person_sees_and_where(self) -> None:
        found = self.saved(
            "<p style='position:absolute;left:40px;top:50px;width:100px;height:20px;margin:0'>Hello <b>you</b></p><p hidden>Not here</p>"
            "<input type=password value=hunter2><input value=typed>"
            "<div id=host></div><script>host.attachShadow({mode:'open'}).innerHTML = '<i>In a component</i>'</script>"
            "<iframe srcdoc='<b style=position:absolute;left:5px;top:6px>In a frame</b>' style='position:absolute;left:300px;top:200px;border:0'></iframe>"
        )
        every = self.every(found["root"])
        text = json.dumps(found)
        self.assertEqual(
            next(e for e in every if e["tag"] == "p")["box"], [40, 50, 100, 20]
        )
        for here in ("In a component", "In a frame", "typed", "Hello "):
            self.assertIn(here, text)
        for gone in ("hunter2", "Not here"):
            self.assertNotIn(gone, text)
        inner = next(e for e in every if e.get("kids") == ["In a frame"])
        self.assertEqual(inner["box"][:2], [305, 206])

    def test_it_waits_for_data_that_loads(self) -> None:
        found = self.saved(
            "<div id=list aria-busy=true>Loading</div><script>setTimeout(() => { list.removeAttribute('aria-busy'); list.textContent = 'Ready' }, 1200)</script>"
        )
        self.assertIn("Ready", json.dumps(found))

    def test_a_cookie_banner_is_left_out_and_a_menu_that_names_cookies_is_not(
        self,
    ) -> None:
        bar = "<div style='position:fixed;{}'>{}</div>"
        found = self.saved(
            bar.format("bottom:0", "We use cookies <button>Accept all</button>")
            + bar.format("top:0", "Orders <a href=#>Cookies</a>")
        )
        self.assertTrue(found["banner"])
        self.assertNotIn("We use", json.dumps(found))
        self.assertIn("Orders", json.dumps(found))

    def test_what_a_panel_or_a_dialog_hides_is_marked(self) -> None:
        found = self.saved(
            "<div style='height:100px;overflow:auto'><p style='margin:0 0 300px'>Top</p><p>Deep</p></div>"
            "<button style='position:absolute;left:300px;top:300px'>Under</button>"
            "<div role=dialog style='position:fixed;left:200px;top:200px;width:400px;height:300px;background:#fff'>Over</div>"
        )
        by_text = {
            e["kids"][0]: e
            for e in self.every(found["root"])
            if e.get("kids") and isinstance(e["kids"][0], str)
        }
        self.assertIn("clipped", by_text["Deep"])
        self.assertNotIn("clipped", by_text["Top"])
        self.assertIn("covered", by_text["Under"])


if __name__ == "__main__":
    unittest.main()
