"""What capture.py writes for each command, checked on the files and the lines it produces."""

from __future__ import annotations

import html
import http.server
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageChops

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = SCRIPTS / "capture.py"
sys.path.insert(0, str(SCRIPTS))
from chrome import CHROMES  # noqa: E402

WHITE, RED, BLUE = (255, 255, 255), (220, 30, 30), (30, 60, 220)
CHROME = next(
    (c for c in (os.environ.get("CHROME"), *CHROMES) if c and shutil.which(c)), None
)
PAGE = """<!doctype html><title>Team</title><style>
body{{margin:0;font:16px sans-serif;background:#fff}}*{{box-sizing:border-box}}
#save{{position:absolute;left:700px;top:40px;width:120px;height:40px;border:0;background:#1e3cdc;color:#fff}}
li{{height:30px}}ul{{position:absolute;left:60px;top:160px;margin:0;padding:0;width:300px}}
#far{{position:absolute;left:60px;top:900px}}[hidden]{{display:none}}
@media (prefers-color-scheme:dark){{body{{background:#101010}}}}
</style><h1 id=title style="position:absolute;left:60px;top:30px;margin:0">Team</h1><button id=save>{save}</button>
<ul>{rows}</ul>{more}"""


def page(save="Save", rows=("Ada", "Ben", "Cleo"), more="") -> str:
    items = "".join(f"<li>{row}</li>" for row in rows)
    return PAGE.format(save=save, rows=items, more=more)


def seconds(path: Path) -> float:
    frames = imageio_ffmpeg.read_frames(str(path))
    duration = next(frames)["duration"]
    frames.close()
    return duration


def frame_at(path: Path, second: float) -> Image.Image:
    frames = imageio_ffmpeg.read_frames(
        str(path), pix_fmt="rgb24", input_params=["-ss", str(second)]
    )
    meta = next(frames)
    image = Image.frombytes("RGB", meta["size"], next(frames))
    frames.close()
    return image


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

    def run_it(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "TMPDIR": str(self.dir)},
        )

    def made(self, *args, name="out.png") -> tuple[Image.Image, str]:
        out = self.dir / name
        done = self.run_it(*args, "-o", out)
        self.assertEqual(done.returncode, 0, done.stderr)
        with Image.open(out) as image:
            return image.copy(), done.stdout

    def refused(self, *args, name="out.png") -> str:
        out = self.dir / name
        done = self.run_it(*args, "-o", out)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(out.exists())
        return done.stderr


BOX = "position:absolute;left:{}px;top:{}px;width:{}px;height:{}px;margin:0"


def block(x: int, y: int, w: int, h: int, inside="", tag="div", more="") -> str:
    return f"<{tag} style='{BOX.format(x, y, w, h)};{more}'>{inside}</{tag}>"


class Slow(http.server.BaseHTTPRequestHandler):
    """A page whose content comes from a request that takes half a second."""

    def do_GET(self) -> None:
        data = self.path == "/data"
        if data:
            time.sleep(0.5)
        body = (
            "Loaded"
            if data
            else "<body>Loading<script>fetch('/data').then(r=>r.text()).then(t=>document.body.innerHTML=`<b id=late style='position:absolute;left:300px;top:200px;width:80px;height:30px'>${t}</b>`)</script>"
        )
        self.send_response(200)
        self.send_header("content-type", "text/html")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *_) -> None:
        pass


@unittest.skipUnless(CHROME, "needs Chrome")
class Find(Case):
    def regions(self, source, *specs, args=()) -> list[list[int]]:
        asked = [a for spec in specs for a in ("--region", spec)]
        _, said = self.made("raw", source, *asked, *args)
        return [
            [int(v) for v in line.rsplit(": ", 1)[1].split(",")]
            for line in said.splitlines()[1 : 1 + len(specs)]
        ]

    def test_an_element_is_found_by_what_a_person_sees(self) -> None:
        shadow = "<x-tag></x-tag><script>customElements.define('x-tag',class extends HTMLElement{connectedCallback(){this.attachShadow({mode:'open'}).innerHTML=`%s`}})</script>"
        body = [
            block(10, 10, 90, 20, "Save all", "button"),
            block(10, 40, 91, 20, "Save", "button"),
            block(10, 70, 92, 20, "", "button aria-label='Close it'"),
            block(200, 10, 300, 40, block(5, 5, 93, 20, "Edit", "button") + "Row 7"),
            block(200, 60, 300, 40, block(5, 5, 94, 20, "Edit", "button") + "Row 8"),
            "".join(
                block(200, 100 + 40 * i, 97 + i, 30, f"<i>{n}</i><b>x</b>")
                for i, n in enumerate(("Rope", "Cleat"))
            ),  # fmt: skip
            "<dl style='position:absolute;left:600px;top:0;margin:0'><dt>Mail</dt><dd style='margin:0;width:95px;height:20px'>x</dd></dl>",
            shadow % block(10, 300, 96, 20, "In a part"),
        ]
        source = self.write("a.html", "<!doctype html>" + "".join(body))
        wanted = {
            "text=Save": 91,
            "text=save a": 90,
            "text=Close it": 92,
            "div:has-text('Row 8') >> button": 94,
            'dt:has-text("Mail") + dd': 95,
            "text=In a part": 96,
            "tr:has-text('Cleat')": 98,
            "text=Save & text=Close it": 92,
        }
        found = self.regions(source, *wanted)
        self.assertEqual([r[2] for r in found], list(wanted.values()))
        self.assertEqual(found[-1][3], 50)

    def test_an_element_in_a_frame_is_where_it_shows(self) -> None:
        inner = html.escape(block(20, 30, 70, 20, "Code", "button"), quote=True)
        frame = block(100, 200, 300, 150, "", f'iframe srcdoc="{inner}"', "border:0")
        source = self.write("a.html", "<!doctype html>" + frame)
        self.assertEqual(self.regions(source, "text=Code"), [[120, 230, 70, 20]])

    def test_a_panel_scrolls_to_the_element_in_it(self) -> None:
        rows = "".join(f"<p style='height:40px;margin:0'>Row {i}</p>" for i in range(50))  # fmt: skip
        panel = block(50, 60, 300, 200, rows, more="overflow:auto")
        source = self.write("a.html", "<!doctype html>" + panel)
        (_, y, _, h), = self.regions(source, "text=Row 40")  # fmt: skip
        self.assertTrue(60 <= y and y + h <= 260, y)

    def test_a_page_is_ready_when_its_data_is_there(self) -> None:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Slow)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/"
        self.assertEqual(self.regions(url, "text=Loaded"), [[300, 200, 80, 30]])

    def test_a_miss_lists_what_is_on_the_page(self) -> None:
        said = self.refused("raw", self.write("a.html", page()), "--region", "text=Sve")
        self.assertIn("'Save'", said)

    def test_type_fills_the_field_that_its_whole_selector_names(self) -> None:
        fields = "<input name=one><input name=two oninput=\"this.after(Object.assign(document.createElement('b'),{id:'told',textContent:this.value}))\">"
        source = self.write("a.html", "<!doctype html>" + fields)
        typed = ("--do", "type input[name=two]=a=b")
        self.assertTrue(self.regions(source, "text=a=b", args=typed)[0][2])

    def test_type_on_the_text_of_a_label_fills_its_field(self) -> None:
        fields = "<label for=a>Name</label><br><input id=a><div><label>Work email</label><input id=b></div><script>document.oninput=e=>told.textContent=e.target.id+e.target.value</script><b id=told></b>"
        source = self.write("a.html", "<!doctype html>" + fields)
        for label, told in (("Name", "aGus"), ("Work email", "bGus")):
            typed = ("--do", f"type text={label}=Gus")
            self.assertTrue(self.regions(source, f"text={told}", args=typed)[0][2])

    def test_type_on_a_select_picks_the_option(self) -> None:
        fields = "<select onchange='told.textContent=value'><option>Red<option>Blue sky</select><b id=told></b>"
        source = self.write("a.html", "<!doctype html>" + fields)
        self.assertTrue(self.regions(source, "b:has-text('Blue sky')", args=("--do", "type select=blue"))[0][2])  # fmt: skip
        said = self.refused("raw", source, "--do", "type select=Green", name="no.png")
        self.assertIn("Blue sky", said)


@unittest.skipUnless(CHROME, "needs Chrome")
class Shot(Case):
    def test_a_cookie_banner_is_left_out_unless_a_step_uses_it(self) -> None:
        banner = "<div style='position:fixed;left:0;right:0;bottom:0;height:200px;background:rgb(220,30,30)'>We use cookies <button id=ok style='width:200px;height:90px;background:rgb(30,60,220)' onclick='this.parentNode.textContent=1'>Accept</button></div>"
        source = self.write("a.html", page(more=banner))
        image, said = self.made("shot", source, "--style", "ink")
        self.assertFalse(holds(image, RED))
        self.assertIn("cookie", said)
        for args in (("--do", "click #ok"), ("--point", "#ok:New word")):
            image, said = self.made("shot", source, "--style", "ink", *args)
            self.assertTrue(holds(image, RED), args)
            self.assertNotIn("cookie", said)

    def test_a_menu_that_names_cookies_is_no_banner(self) -> None:
        menu = "<nav style='position:fixed;left:0;top:0;bottom:0;width:200px;background:rgb(220,30,30)'><a href=#>Members</a> <a href=#>Consent forms</a></nav>"
        image, _ = self.made("shot", self.write("a.html", page(more=menu)), "--bare")
        self.assertTrue(holds(image, RED))

    def test_full_shows_the_whole_page(self) -> None:
        source = self.write("a.html", page(more=block(0, 1200, 300, 100, more="background:rgb(220,30,30)")))  # fmt: skip
        image, _ = self.made("shot", source, "--bare", "--full")
        self.assertTrue(holds(image, RED))

    def test_a_close_up_on_a_scrolled_page_shows_its_target(self) -> None:
        far = block(300, 1500, 140, 40, "Buy", "button", "border:0;background:rgb(220,30,30)")  # fmt: skip
        source = self.write("a.html", page(more=far))
        there = ("--do", "scroll text=Buy", "--style", "ink")
        plain, _ = self.made("shot", source, *there)
        zoomed, _ = self.made("shot", source, *there, "--zoom", "text=Buy")
        self.assertGreater(count(zoomed, RED), 2 * count(plain, RED))

    def test_the_check_picture_goes_where_it_is_asked_to(self) -> None:
        there = self.dir / "check.png"
        self.made("shot", self.write("a.html", page()), "--bare", "--look", there)
        self.assertTrue(there.is_file())

    def test_no_look_named_lists_every_look_with_its_use(self) -> None:
        said = self.refused("shot", self.write("a.html", page()))
        for look in ("ink", "paper", "blueprint", "frost", "--bare"):
            self.assertRegex(said, rf"{look}\s+\w+")

    def test_the_page_keeps_every_pixel_of_a_2x_shot(self) -> None:
        image, _ = self.made("shot", self.write("a.html", page()), "--style", "ink")
        self.assertGreater(image.width, 2 * 1040)

    def test_bare_is_clear_around_the_page_and_a_style_is_not(self) -> None:
        source = self.write("a.html", page())
        bare, _ = self.made("shot", source, "--bare")
        styled, _ = self.made("shot", source, "--style", "ink")
        self.assertEqual(bare.convert("RGBA").getpixel((0, 0))[3], 0)
        self.assertEqual(styled.convert("RGBA").getpixel((0, 0))[3], 255)

    def test_a_label_covers_neither_its_target_nor_other_text(self) -> None:
        source = self.write("a.html", page())
        image, said = self.made(
            "shot", source, "--style", "ink", "--point", "#save:Now saves"
        )
        self.assertIn("check: ok. 1 mark", said)
        self.assertTrue(holds(image, BLUE))

    def test_marks_with_no_room_are_not_called_ok(self) -> None:
        text = "A text that is far too long for the room that this page has left for it"
        source = self.write(
            "a.html",
            page(
                more="<p style='position:absolute;inset:0;margin:0;font:14px monospace;overflow:hidden'>"
                + "words " * 2000
                + "</p>"
            ),
        )
        _, said = self.made(
            "shot", source, "--style", "ink", "--point", f"#save:{text}"
        )
        self.assertIn("warning:", said)
        self.assertNotIn("check: ok", said)

    def test_a_brace_with_no_room_beside_it_keeps_its_label_on_the_picture(
        self,
    ) -> None:
        wide = "<ol style='position:absolute;left:0;top:300px;margin:0;padding:0;width:1040px;list-style:none'><li>One</li><li>Two</li></ol>"
        source = self.write("a.html", page(more=wide))
        _, said = self.made(
            "shot", source, "--style", "ink", "--brace", "ol li:Both of them"
        )
        self.assertIn("check: ok. 1 mark", said)

    def test_a_selector_with_a_colon_keeps_its_label(self) -> None:
        source = self.write("a.html", page())
        _, said = self.made(
            "shot", source, "--style", "ink", "--point", "li:nth-child(2):Second row"
        )
        self.assertIn("check: ok. 1 mark", said)

    def test_four_marks_move_their_text_under_the_page(self) -> None:
        source = self.write("a.html", page())
        points = [
            f"--point={s}:Text" for s in ("#save", "#title", "li", "li:nth-child(3)")
        ]
        few, _ = self.made("shot", source, "--style", "paper", *points[:3])
        many, said = self.made("shot", source, "--style", "paper", *points)
        self.assertIn("legend", said)
        self.assertGreater(many.height, few.height)

    def test_a_target_below_the_window_makes_the_window_taller(self) -> None:
        source = self.write("a.html", page(more="<b id=far>Far down</b>"))
        plain, _ = self.made("shot", source, "--style", "ink")
        grown, _ = self.made(
            "shot", source, "--style", "ink", "--point", "#far:Down here"
        )
        self.assertGreater(grown.height, plain.height)
        sized, _ = self.made(
            "shot", source, "--style", "ink", "--size", "1040x640",
            "--point", "#far:Down here",
        )  # fmt: skip
        self.assertEqual(sized.size, grown.size)

    def test_steps_run_before_the_shot(self) -> None:
        more = "<div id=red hidden style='position:absolute;left:300px;top:300px;width:200px;height:200px;background:rgb(220,30,30)'></div><script>save.onclick=()=>red.hidden=false</script>"
        source = self.write("a.html", page(more=more))
        before, _ = self.made("shot", source, "--bare")
        after, _ = self.made("shot", source, "--bare", "--do", "click #save")
        self.assertFalse(holds(before, RED))
        self.assertTrue(holds(after, RED))

    def test_a_step_below_the_window_is_reached(self) -> None:
        more = "<button id=low style='position:absolute;left:60px;top:1500px'>Low</button><script>low.onclick=()=>{document.body.style.background='rgb(220,30,30)'}</script>"
        source = self.write("a.html", page(more=more))
        image, _ = self.made("shot", source, "--bare", "--do", "click #low")
        self.assertTrue(holds(image, RED))

    def test_wait_for_holds_the_shot_until_the_element_is_there(self) -> None:
        more = "<script>setTimeout(()=>document.body.insertAdjacentHTML('beforeend','<i id=late>x</i>'),400)</script>"
        source = self.write("a.html", page(more=more))
        self.made(
            "shot",
            source,
            "--style",
            "ink",
            "--wait-for",
            "#late",
            "--point",
            "#late:Here",
        )

    def test_dark_takes_the_page_in_its_dark_mode(self) -> None:
        source = self.write("a.html", page())
        image, _ = self.made("shot", source, "--bare", "--dark")
        self.assertTrue(holds(image, (16, 16, 16)))

    def test_a_close_up_shows_the_spot_larger_and_keeps_the_page(self) -> None:
        source = self.write("a.html", page())
        plain, _ = self.made("shot", source, "--style", "ink")
        zoomed, said = self.made(
            "shot", source, "--style", "ink", "--zoom", "#save:The button"
        )
        self.assertIn("loupe", said)
        self.assertEqual(zoomed.size, plain.size)

        self.assertGreater(count(zoomed, BLUE), 2 * count(plain, BLUE))

    def test_the_backdrop_ends_one_padding_after_the_furthest_thing(self) -> None:
        source = self.write("a.html", page())
        for name, args in (
            ("a page", ()),
            ("a phone", ("--phone",)),
            (
                "a phone with a label beside it",
                ("--phone", "--point", "li:First of the team"),
            ),
        ):
            with self.subTest(name):
                image, _ = self.made("shot", source, "--style", "ink", *args)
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
            self.made(
                "shot",
                self.write("a.html", page(save=name)),
                "--bare",
                "--redact",
                "#save",
                "--zoom",
                "#save",
            )[0]
            for name in ("Secret", "Hidden")
        )
        self.assertEqual(one.tobytes(), other.tobytes())

    def test_own_drawing_lands_on_the_region_it_names(self) -> None:
        source = self.write("a.html", page())
        drawing = self.write(
            "d.html",
            '<div data-at="#title" data-pad="20" style="background:rgb(220,30,30)"></div>',
        )
        image, _ = self.made("shot", source, "--bare", "--draw", drawing)
        self.assertTrue(holds(image, RED))

    def test_a_selector_that_finds_nothing_stops_with_its_name(self) -> None:
        said = self.refused(
            "shot",
            self.write("a.html", page()),
            "--style",
            "ink",
            "--point",
            "#nope:Text",
        )
        self.assertIn("#nope", said)

    def test_a_picture_from_another_tool_takes_regions_in_its_own_pixels(self) -> None:
        shot = self.image("shot.png", {(1400, 80, 240, 80): BLUE}, size=(2080, 1280))
        _, said = self.made(
            "shot", shot, "--style", "ink", "--point", "1400,80,240,80:Now blue"
        )
        self.assertIn("check: ok. 1 mark", said)
        said = self.refused(
            "shot", shot, "--style", "ink", "--point", "#save:Text", name="no.png"
        )
        self.assertIn("--ruler", said)


@unittest.skipUnless(CHROME, "needs Chrome")
class Change(Case):
    def change(self, before: str, after: str, *args) -> str:
        one, other = self.write("a.html", before), self.write("b.html", after)
        return self.made("change", one, other, "--style", "ink", *args)[1]

    def test_the_layout_follows_the_change(self) -> None:
        for name, after, args, layout in (
            ("one small button", page(save="Store"), (), "zoom"),
            ("a wide part", page(save="Store"), ("--at", "60,20,780,80"), "stack"),
            (
                "a narrow part",
                page(rows=("Ada", "Bea", "Cleo")),
                ("--at", "60,20,380,300"),
                "side",
            ),
            ("a phone", page(rows=("Ada", "Bea", "Cleo")), ("--phone",), "phone"),
        ):
            with self.subTest(name):
                self.assertIn(f"ink, {layout}", self.change(page(), after, *args))

    def test_a_change_on_every_row_counts_once(self) -> None:
        more = (
            "<p id=p{0} style='position:absolute;left:500px;top:{1}px;margin:0'>{2}</p>"
        )
        old = page(
            more="".join(more.format(i, 200 + 80 * i, f"Old {i}") for i in range(3))
        )
        new = page(
            save="Store",
            rows=("Ada!", "Ben!", "Cleo!"),
            more="".join(more.format(i, 200 + 80 * i, f"New {i}") for i in range(3)),
        )
        self.assertIn("ink, grid", said := self.change(old, new))
        self.assertIn("check: ok. 5 marks", said)

    def test_each_number_stands_on_the_page_and_on_its_card(self) -> None:
        points = [
            f"--point={s}:Text" for s in ("#save", "#title", "li", "li:nth-child(3)")
        ]
        old, new = (
            self.write("a.html", page()),
            self.write("b.html", page(save="Store")),
        )
        grid, said = self.made("change", old, new, "--style", "ink", *points)
        self.assertIn("ink, grid", said)
        bare_page = grid.crop((0, 200, grid.width, 1400))
        self.assertTrue(holds(bare_page, (23, 25, 30)))

    def test_two_phones_and_a_label_have_the_backdrop_up_to_the_edge(self) -> None:
        row = "<p style='margin:9px 16px;padding:19px 0;height:56px;white-space:nowrap;overflow:hidden'>{}</p>"
        rest = row.format("A row of words from edge to edge of the phone") * 12
        old = self.write("a.html", row.format("Old") + rest)
        new = self.write("b.html", row.format("New") + rest)
        image, _ = self.made(
            "change", old, new, "--style", "ink", "--phone",
            "--point", "p:Red when over the budget you set",
        )  # fmt: skip
        alpha, _ = image.convert("RGBA").getchannel("A").getextrema()
        self.assertEqual(alpha, 255)

    def test_a_target_below_the_window_makes_both_sides_taller(self) -> None:
        old, new = page(more="<p id=far>Old</p>"), page(more="<p id=far>New</p>")
        self.assertIn("ink, zoom", self.change(old, new, "--point", "#far:New text"))

    def test_a_clock_is_not_a_change(self) -> None:
        clock = block(60, 400, 300, 20, "Updated {} s ago")
        said = self.change(
            page(more=clock.format(2)), page(save="Store", more=clock.format(9))
        )
        self.assertIn("ink, zoom", said)
        self.assertIn("is a clock", said)

    def test_a_step_that_only_the_new_side_has_runs_there(self) -> None:
        red = block(400, 300, 300, 200, more="background:rgb(220,30,30)")
        new = page(save="Open", more=f"<div id=red hidden>{red}</div><script>save.onclick=()=>red.hidden=false</script>")  # fmt: skip
        one, other = self.write("a.html", page()), self.write("b.html", new)
        image, said = self.made("change", one, other, "--style", "ink", "--do", "click text=Open")  # fmt: skip
        self.assertTrue(holds(image, RED))
        self.assertIn("the before side has no 'text=Open'", said)

    def test_an_open_dialog_is_shown_whole(self) -> None:
        def side(field: str) -> str:
            edges = block(0, 0, 400, 20, more="background:rgb(220,30,30)") + block(0, 280, 400, 20, more="background:rgb(30,60,220)")  # fmt: skip
            return page(more=block(300, 150, 400, 300, edges + block(20, 100, 200, 30, field), more="background:#fff", tag="div role=dialog"))  # fmt: skip

        one, other = self.write("a.html", side("")), self.write("b.html", side("Reason"))  # fmt: skip
        image, _ = self.made("change", one, other, "--style", "ink", "--point", "text=Reason:New")  # fmt: skip
        half = image.crop((image.width // 2, 0, image.width, image.height))
        self.assertTrue(holds(half, RED) and holds(half, BLUE))

    def test_one_page_in_light_and_dark(self) -> None:
        source = self.write("a.html", page())
        image, _ = self.made("change", source, source, "--style", "ink", "--after-dark")
        top, bottom = (
            image.crop((0, y, image.width, y + image.height // 2))
            for y in (0, image.height // 2)
        )
        self.assertTrue(holds(top, WHITE) and holds(bottom, (16, 16, 16)))

    def test_a_part_that_only_moved_is_not_a_change(self) -> None:
        more = "<b style='position:absolute;left:{}px;top:300px'>Beside</b>{}"
        said = self.change(
            page(more=more.format(500, "")),
            page(
                more=more.format(
                    600, "<b style='position:absolute;left:500px;top:300px'>New one</b>"
                )
            ),
        )
        self.assertNotIn("grid", said)
        self.assertNotIn("Beside", said)

    def test_a_change_with_no_mark_is_named(self) -> None:
        said = self.change(
            page(),
            page(save="Store", rows=("Ada", "Bea", "Cleo")),
            "--point",
            "#save:New word",
        )
        self.assertRegex(said, r"warning: 1 more change with no mark: text=Bea")

    def test_a_redaction_covers_the_part_where_it_stands_on_each_side(self) -> None:
        red = "<b id=key style='position:absolute;left:400px;top:{}px;width:90px;height:40px;background:rgb(220,30,30)'></b>"
        old = self.write("a.html", page(more=red.format(300)))
        new = self.write("b.html", page(save="Store", more=red.format(420)))
        image, _ = self.made(
            "change",
            old,
            new,
            "--style",
            "ink",
            "--at",
            "300,250,400,300",
            "--redact",
            "#key",
        )
        self.assertFalse(holds(image, RED))

    def test_identical_sides_say_so_and_write_nothing(self) -> None:
        source = self.write("a.html", page())
        out = self.dir / "out.png"
        done = self.run_it("change", source, source, "--style", "ink", "-o", out)
        self.assertEqual(done.returncode, 0)
        self.assertIn("identical", done.stdout)
        self.assertFalse(out.exists())

    def test_a_saved_shot_works_as_the_before_side(self) -> None:
        before = self.dir / "before.png"
        self.run_it("raw", self.write("a.html", page()), "-o", before)
        _, said = self.made(
            "change", before, self.write("b.html", page(save="Store")), "--style", "ink"
        )
        self.assertIn("ink, zoom", said)

    def test_sides_of_different_sizes_stop_with_an_error(self) -> None:
        one, other = self.image("a.png", {}), self.image("b.png", {}, size=(900, 640))
        self.assertIn("1040x640", self.refused("change", one, other, "--style", "ink"))

    def test_the_slider_page_reports_the_share_that_changed(self) -> None:
        one = self.image("a.png", {(100, 100, 104, 64): BLUE})
        other = self.image("b.png", {(100, 100, 104, 64): RED})
        out = self.dir / "out.html"
        done = self.run_it("compare", one, other, "-o", out)
        self.assertIn("1.0% changed", done.stdout)
        self.assertEqual(out.read_text().count("data:image/webp;base64,"), 2)


@unittest.skipUnless(CHROME, "needs Chrome")
class Film(Case):
    def test_a_flow_is_filmed_to_its_result_with_its_steps(self) -> None:
        more = "<input id=name style='position:absolute;left:400px;top:200px'><div id=red hidden style='position:absolute;left:400px;top:300px;width:300px;height:200px;background:rgb(220,30,30)'></div><script>save.onclick=()=>red.hidden=false</script>"
        source = self.write("a.html", page(more=more))
        out = self.dir / "out.mp4"
        done = self.run_it(
            "film",
            source,
            "--style",
            "ink",
            "--do",
            "type #name=Gus:Type a name",
            "--do",
            "click #save:Save it",
            "-o",
            out,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(holds(frame_at(out, 0.2), RED))
        last = frame_at(out, seconds(out) - 0.2)
        spot = last.getpixel((last.width // 2, last.height // 2))
        self.assertTrue(all(abs(a - b) < 14 for a, b in zip(spot, RED)), spot)

    def test_a_film_with_no_step_says_how_to_add_one(self) -> None:
        said = self.refused(
            "film", self.write("a.html", page()), "--style", "ink", name="out.mp4"
        )
        self.assertIn("--do", said)


class Clip(Case):
    def recording(self) -> Path:
        path = self.dir / "in.mp4"
        subprocess.run(
            [
                *(imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y"),
                *("-f", "lavfi", "-i", "color=c=red:s=640x360:d=4:r=30"),
                *("-f", "lavfi", "-i", "color=c=blue:s=640x360:d=1:r=30"),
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

    def test_pauses_are_cut_unless_they_are_kept(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"
        self.run_it("clip", source, "-o", out)
        cut = seconds(out)
        self.run_it("clip", source, "-o", out, "--keep-pauses")
        self.assertLess(cut, 4)
        self.assertGreater(seconds(out), 5)

    def test_a_caption_adds_a_bar_under_the_clip(self) -> None:
        source, out = self.recording(), self.dir / "out.mp4"
        self.run_it(
            "clip", source, "-o", out, "--caption", "0-4:Red", "--caption", "4-5:Blue"
        )
        self.assertGreater(frame_at(out, 0).height, 360)


class Look(Case):
    def tokens(self, *args) -> int:
        done = self.run_it("look", *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return int(re.search(r"about (\d+) tokens", done.stdout)[1])

    def test_a_check_picture_is_small(self) -> None:
        self.assertLess(self.tokens(self.image("a.png", {}, size=(2250, 1565))), 700)

    @unittest.skipUnless(CHROME, "needs Chrome")
    def test_a_marked_spot_is_shown_apart_and_sharp(self) -> None:
        source = self.write("a.html", page())
        _, said = self.made(
            "shot", source, "--style", "ink", "--point", "#save:Now saves"
        )
        with Image.open(re.search(r"look: (\S+)", said)[1]) as check:
            whole = check.crop((0, 0, 388, 270))
            self.assertGreater(count(check, BLUE), 3 * count(whole, BLUE))

    def test_the_ruler_says_its_step_in_file_pixels(self) -> None:
        done = self.run_it(
            "look", "--ruler", self.image("a.png", {}, size=(2080, 1280))
        )
        self.assertIn("every 100 px", done.stdout)


if __name__ == "__main__":
    unittest.main()
