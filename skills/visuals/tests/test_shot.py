"""What shot.py writes for each command, checked on the pixels and files it produces."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageChops

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "shot.py"
WHITE, RED, BLUE = (255, 255, 255), (220, 30, 30), (30, 60, 220)


def colors(image: Image.Image) -> set:
    rgb = image.convert("RGB")
    return {color for _, color in rgb.getcolors(rgb.width * rgb.height)}


def frames_at(path: Path, *times: float) -> list:
    frames = imageio_ffmpeg.read_frames(str(path), pix_fmt="rgb24")
    meta = next(frames)
    wanted = [round(t * meta["fps"]) for t in times]
    found = [
        Image.frombytes("RGB", meta["size"], frame)
        for index, frame in zip(range(max(wanted) + 1), frames)
        if index in wanted
    ]
    frames.close()
    return found


def differ(one: Image.Image, other: Image.Image) -> bool:
    visible = ImageChops.difference(one, other).convert("L").point(lambda v: v > 60)
    return visible.getbbox() is not None


def seconds(path: Path) -> float:
    frames = imageio_ffmpeg.read_frames(str(path))
    duration = next(frames)["duration"]
    frames.close()
    return duration


class ShotCase(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def shot(self, name: str, blocks: dict, size=(400, 300)) -> Path:
        image = Image.new("RGB", size, WHITE)
        for (x, y, w, h), color in blocks.items():
            image.paste(color, (x, y, x + w, y + h))
        path = self.dir / name
        image.save(path)
        return path

    def run_shot(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True,
            text=True,
            env={**os.environ, "TMPDIR": str(self.dir)},
        )

    def refused(self, out: Path, *args) -> None:
        done = self.run_shot(*args, "-o", out)
        self.assertEqual(done.returncode, 1)
        self.assertTrue(done.stderr.startswith("error:"), done.stderr)
        self.assertFalse(out.exists())

    def made(self, *args) -> Image.Image:
        out = self.dir / "out.webp"
        done = self.run_shot(*args, "-o", out)
        self.assertEqual(done.returncode, 0, done.stderr)
        with Image.open(out) as image:
            return image.copy()

    def recording(self, name: str, source: str) -> Path:
        path = self.dir / name
        subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-v",
                "error",
                "-y",
                *source.split(),
                "-pix_fmt",
                "yuv420p",
                str(path),
            ],
            check=True,
        )
        return path


class Still(ShotCase):
    def test_crop_cuts_to_the_region_in_css_pixels(self) -> None:
        shot = self.shot("shot.png", {}, size=(800, 600))
        result = self.made("still", shot, "--scale", 2, "--crop", "100,50,200,100")
        self.assertEqual(result.size, (400, 200))

    def test_redaction_removes_the_pixels_under_it(self) -> None:
        shot = self.shot("shot.png", {(50, 50, 100, 40): RED, (250, 200, 60, 40): BLUE})
        result = self.made("still", shot, "--frame", "none", "--redact", "50,50,100,40")
        self.assertNotIn(RED, colors(result))
        self.assertIn(BLUE, colors(result))

    def test_a_box_and_its_label_leave_the_subject_untouched(self) -> None:
        shot = self.shot("shot.png", {(150, 120, 100, 40): BLUE})
        result = self.made(
            "still", shot, "--frame", "none", "--box", "150,120,100,40:Now blue"
        )
        self.assertEqual(result.size, (400, 300))
        self.assertEqual(colors(result.crop((150, 120, 250, 160))), {BLUE})
        with Image.open(shot) as plain:
            drawn = ImageChops.difference(result.convert("RGB"), plain).getbbox()
        self.assertIsNotNone(drawn)

    def test_step_text_goes_below_the_picture_or_beside_the_number(self) -> None:
        shot = self.shot("shot.png", {(150, 120, 100, 40): BLUE})
        step = ("--frame", "none", "--step", "150,120,100,40:Look here")
        below = self.made("still", shot, *step)
        beside = self.made("still", shot, *step, "--step-text", "beside")
        self.assertGreater(below.height, 300)
        self.assertEqual(beside.size, (400, 300))

    def test_a_whole_window_gets_a_frame_and_a_crop_gets_none(self) -> None:
        shot = self.shot("shot.png", {(150, 120, 100, 40): BLUE})
        whole = self.made("still", shot)
        cropped = self.made("still", shot, "--crop", "100,100,200,100")
        self.assertGreater(whole.width, 400)
        self.assertGreater(whole.height, 300)
        self.assertEqual(cropped.size, (200, 100))

    def test_a_clear_backdrop_is_transparent_around_the_window(self) -> None:
        shot = self.shot("shot.png", {})
        result = self.made("still", shot, "--backdrop", "clear").convert("RGBA")
        self.assertEqual(result.getpixel((0, 0))[3], 0)
        self.assertEqual(
            result.getpixel((result.width // 2, result.height // 2)), (*WHITE, 255)
        )

    def test_bad_regions_stop_with_an_error_and_write_nothing(self) -> None:
        shot = self.shot("shot.png", {})
        out = self.dir / "out.png"
        for name, flags in {
            "crop outside the shot": ("--crop", "900,0,100,100"),
            "mark outside the crop": (
                "--crop",
                "0,0,100,100",
                "--box",
                "300,200,50,50",
            ),
            "region with three numbers": ("--box", "1,2,3"),
        }.items():
            with self.subTest(name):
                self.refused(out, "still", shot, *flags)


class Pair(ShotCase):
    def test_layout_puts_the_sides_beside_or_above_each_other(self) -> None:
        before = self.shot("before.png", {})
        after = self.shot("after.png", {(150, 120, 100, 40): BLUE})
        crop = ("--crop", "100,100,200,100")
        beside = self.made("pair", before, after, *crop, "--layout", "horizontal")
        above = self.made("pair", before, after, *crop, "--layout", "vertical")
        self.assertGreaterEqual(beside.width, 400)
        self.assertLess(beside.height, 200)
        self.assertGreaterEqual(above.height, 200)
        self.assertLess(above.width, 400)

    def test_shots_of_different_sizes_stop_with_an_error(self) -> None:
        before = self.shot("before.png", {}, size=(400, 300))
        after = self.shot("after.png", {}, size=(800, 600))
        self.refused(self.dir / "pair.png", "pair", before, after)


class Compare(ShotCase):
    def test_page_reports_where_the_shots_differ(self) -> None:
        before = self.shot("before.png", {})
        after = self.shot("after.png", {(120, 80, 60, 40): BLUE})
        out = self.dir / "compare.html"
        done = self.run_shot("compare", before, after, "-o", out)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("2.0% changed", done.stdout)
        x, y, w, h = map(
            float, re.search(r"X,Y,W,H\): ([\d.,]+)", done.stdout)[1].split(",")
        )
        self.assertLessEqual(x, 120)
        self.assertLessEqual(y, 80)
        self.assertGreaterEqual(x + w, 180)
        self.assertGreaterEqual(y + h, 120)
        page = out.read_text()
        self.assertNotIn("<script", page)
        self.assertIn('type="range"', page)

    def test_identical_shots_write_no_page(self) -> None:
        before = self.shot("before.png", {(120, 80, 60, 40): BLUE})
        after = self.shot("after.png", {(120, 80, 60, 40): BLUE})
        self.refused(self.dir / "compare.html", "compare", before, after)


class Clip(ShotCase):
    def test_pauses_are_cut_and_the_last_frame_is_held(self) -> None:
        recording = self.recording(
            "recording.mp4",
            "-f lavfi -i color=red:s=320x240:r=30:d=3 -f lavfi -i color=blue:s=320x240:r=30:d=3"
            " -filter_complex concat=n=2",
        )
        cut, kept = self.dir / "cut.mp4", self.dir / "kept.mp4"
        self.assertEqual(self.run_shot("clip", recording, "-o", cut).returncode, 0)
        done = self.run_shot("clip", recording, "-o", kept, "--keep-pauses")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertAlmostEqual(seconds(cut), 0.4 + 0.4 + 1.5, delta=0.2)
        self.assertAlmostEqual(seconds(kept), 6 + 1.5, delta=0.2)

    def test_a_clip_over_the_target_is_written_with_a_warning(self) -> None:
        recording = self.recording(
            "recording.mp4", "-f lavfi -i testsrc=s=160x120:r=30:d=14"
        )
        out = self.dir / "long.mp4"
        done = self.run_shot("clip", recording, "-o", out, "--keep-pauses")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(out.exists())
        self.assertIn("warning:", done.stderr)


class Redaction(ShotCase):
    def outputs(self, command: tuple, *flags) -> list:
        results = []
        for secret in (RED, BLUE):
            shot = self.shot("shot.png", {(50, 50, 100, 40): secret})
            results.append(self.made(*command, shot, *flags).convert("RGBA").tobytes())
        return results

    def test_what_is_under_a_redaction_never_changes_the_output(self) -> None:
        for name, flags in {
            "plain": ("--frame", "none"),
            "framed": (),
            "scaled down": ("--frame", "none", "--width", 150),
        }.items():
            with self.subTest(name):
                first, second = self.outputs(
                    ("still",), "--redact", "50,50,100,40", *flags
                )
                self.assertEqual(first, second)

    def test_a_pair_redacts_both_sides(self) -> None:
        before = self.shot("before.png", {(50, 50, 100, 40): RED})
        after = self.shot(
            "after.png", {(50, 50, 100, 40): RED, (250, 200, 60, 40): BLUE}
        )
        result = self.made("pair", before, after, "--redact", "50,50,100,40")
        self.assertNotIn(RED, colors(result))
        self.assertIn(BLUE, colors(result))


class Captions(ShotCase):
    def test_each_caption_over_a_still_stretch_shows_in_the_clip(self) -> None:
        recording = self.recording(
            "recording.mp4", "-f lavfi -i color=red:s=320x240:r=30:d=6"
        )
        out = self.dir / "clip.mp4"
        done = self.run_shot(
            "clip",
            recording,
            "-o",
            out,
            "--caption",
            "0-2:First",
            "--caption",
            "2-4:Second",
            "--caption",
            "4-6:Third",
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertAlmostEqual(seconds(out), 3 * 0.4 + 1.5, delta=0.2)
        first, second, third = (
            frame.crop((0, 240, frame.width, frame.height))
            for frame in frames_at(out, 0.2, 0.6, 1.0)
        )
        self.assertTrue(differ(first, second))
        self.assertTrue(differ(second, third))
        self.assertTrue(differ(first, third))
        still_picture = [
            frame.crop((0, 0, frame.width, 240)) for frame in frames_at(out, 0.2, 1.0)
        ]
        self.assertFalse(differ(*still_picture))

    def test_each_run_gets_its_own_check_sheet(self) -> None:
        recording = self.recording(
            "recording.mp4", "-f lavfi -i testsrc=s=160x120:r=30:d=1"
        )
        sheets = []
        for folder in ("one", "two"):
            (self.dir / folder).mkdir()
            done = self.run_shot(
                "clip", recording, "-o", self.dir / folder / "clip.mp4"
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            sheets.append(Path(re.search(r"in order: (.+)", done.stdout)[1]))
        self.assertNotEqual(sheets[0], sheets[1])
        for sheet in sheets:
            self.assertTrue(sheet.is_file())
            self.assertEqual(sheet.parent.resolve(), self.dir.resolve())


if __name__ == "__main__":
    unittest.main()
