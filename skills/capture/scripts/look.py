import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

import clips
from draw import Box
from output import Fail

WIDTH = 760
WHOLE = 380
PLAIN = 640
TALLEST = 480
READER = 0.42
GAP = 8
GROUND = "#8b8f96"
NOTE = 0x010E
FRAME = 366
FRAMES = 6
PATCH = 28
CLIPS = (".mp4", ".gif", ".webm", ".mov")
SHOWN = (".png", ".webp", *CLIPS)
TITLE = 20
COLUMNS = 4


@dataclass
class Board:
    image: Image.Image
    places: list[Box]


@dataclass(frozen=True)
class Reader:
    """The largest picture that a model reads without shrinking it.

    https://platform.claude.com/docs/en/build-with-claude/vision#evaluate-image-size
    """

    edge: int
    tokens: int

    def share(self, width: int, height: int) -> float:
        room = (self.tokens / tokens(width, height)) ** 0.5
        return min(1, self.edge / max(width, height), room)


SHARP, COARSE = Reader(2576, 4784), Reader(1568, 1568)


def tokens(width: int, height: int) -> int:
    return math.ceil(width / PATCH) * math.ceil(height / PATCH)


def noted(kind: str, told: list | dict) -> bytes:
    exif = Image.Exif()
    exif[NOTE] = f"{kind} {json.dumps(told, separators=(',', ':'))}"
    return exif.tobytes()


def remember(spots: list[list[float]]) -> bytes:
    return noted("capture", [[round(v, 4) for v in spot] for spot in spots])


def note_of(image: Image.Image, kind: str) -> list | dict | None:
    note = str(image.getexif().get(NOTE, ""))
    return json.loads(note[len(kind) + 1 :]) if note.startswith(f"{kind} ") else None


def recall(image: Image.Image) -> list[list[float]] | None:
    return note_of(image, "capture")


def merged(spots: list[list[float]]) -> list[list[float]]:
    left = [list(s) for s in spots]
    again = True
    while again:
        again = False
        for i, a in enumerate(left):
            for j, b in enumerate(left[i + 1 :], i + 1):
                x, y = min(a[0], b[0]), min(a[1], b[1])
                w = max(a[0] + a[2], b[0] + b[2]) - x
                h = max(a[1] + a[3], b[1] + b[3]) - y
                if w * h <= 1.15 * (a[2] * a[3] + b[2] * b[3]):
                    left[i] = [x, y, w, h]
                    del left[j]
                    again = True
                    break
            if again:
                break
    return left


def flat(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", image.size, "white"), image).convert(
        "RGB"
    )


def scaled(image: Image.Image, width: float) -> Image.Image:
    if width >= image.width:
        return image
    height = max(1, round(image.height * width / image.width))
    return image.resize((round(width), height), Image.Resampling.LANCZOS)


def tiles_of(path: Path) -> list[Image.Image]:
    if path.suffix in CLIPS:
        return frames_of(path)
    try:
        with Image.open(path) as opened:
            spots = recall(opened)
            image = flat(opened)
    except UnidentifiedImageError:
        raise Fail(f"{path} is not a picture or a clip.") from None
    if not spots:
        return [scaled(image, min(PLAIN, 1.4 * TALLEST * image.width / image.height))]
    tiles = [scaled(image, min(WHOLE, TALLEST * image.width / image.height))]
    for x, y, w, h in merged(spots):
        box = (
            x * image.width,
            y * image.height,
            (x + w) * image.width,
            (y + h) * image.height,
        )
        crop = image.crop(tuple(round(v) for v in box))
        tiles.append(scaled(crop, min(crop.width * READER, WIDTH - 2 * GAP)))
    return tiles


def frames_of(path: Path) -> list[Image.Image]:
    seconds, told = clips.facts(path)
    noted = re.search(r"capture ([\d., ]+)", told)
    times = (
        [float(t) for t in noted[1].split(",") if t.strip()]
        if noted
        else [seconds * (i + 0.5) / FRAMES for i in range(FRAMES)]
    )
    return [clips.frame(path, min(at, seconds - 0.1), FRAME) for at in times]


def packed(tiles: list[Image.Image], width: int = WIDTH) -> Board:
    order = [0, *sorted(range(1, len(tiles)), key=lambda i: -tiles[i].height)]
    placed: dict[int, Box] = {}

    def free(x: int, y: int, w: int, h: int) -> bool:
        return x + w + GAP <= width and all(
            x + w + GAP <= p.x
            or p.right + GAP <= x
            or y + h + GAP <= p.y
            or p.bottom + GAP <= y
            for p in placed.values()
        )

    for i in order:
        w, h = tiles[i].size
        corners = [(GAP, GAP)] + [
            spot
            for p in placed.values()
            for spot in (
                (p.right + GAP, p.y),
                (p.x, p.bottom + GAP),
                (GAP, p.bottom + GAP),
            )
        ]
        y, x = min((y, x) for x, y in corners if free(x, y, w, h))
        placed[i] = Box(x, y, w, h)
    size = (
        max(p.right for p in placed.values()) + GAP,
        max(p.bottom for p in placed.values()) + GAP,
    )
    image = Image.new("RGB", size, GROUND)
    for i, p in placed.items():
        image.paste(tiles[i], (p.x, p.y))
    return Board(image, [placed[i] for i in range(len(tiles))])


def titled(board: Image.Image, title: str) -> Image.Image:
    font = ImageFont.load_default(15)
    width = max(board.width, round(font.getlength(title)) + 2 * GAP)
    made = Image.new("RGB", (width, board.height + TITLE), "#17191e")
    ImageDraw.Draw(made).text((GAP, 1), title, font=font, fill="white")
    made.paste(board, (0, TITLE))
    return made


def least_shrunk(boards: list[Image.Image]) -> Board:
    widest = max(b.width for b in boards) + 2 * GAP
    shapes = [packed(boards, widest * n) for n in range(1, COLUMNS + 1)]
    return max(
        shapes, key=lambda s: (COARSE.share(*s.image.size), -tokens(*s.image.size))
    )


def look(paths: list[Path], to: Path) -> str:
    own = [packed(tiles_of(path)) for path in paths]
    several = len(paths) > 1
    same = len({path.name for path in paths}) < len(paths)
    names = [str(path) if same else path.name for path in paths]
    count = len(paths)
    head = TITLE if several else 0
    if several:
        boards = [titled(board.image, name) for board, name in zip(own, names)]
        while (
            SHARP.share(*(made := least_shrunk(boards[:count])).image.size) < 1 < count
        ):
            count -= 1
    else:
        made = Board(own[0].image, [Box(0, 0, *own[0].image.size)])
    places = {
        name: [at.x + board.places[0].x, at.y + head + board.places[0].y, board.places[0].w, board.places[0].h]
        for name, at, board in zip(names, made.places, own)
    }  # fmt: skip
    made.image.save(to, exif=noted("sheet", places))
    size = made.image.size
    said = f"{to}  {size[0]}x{size[1]}, about {tokens(*size)} tokens"
    if left := " ".join(map(str, paths[count:])):
        said += f"\nwarning: a model reads no more than these {count} on one sheet without shrinking them. Give the others to a second `look`: {left}"
    return said


@dataclass(frozen=True)
class Seen:
    sheet: Path
    name: str
    place: Box
    share: float

    @classmethod
    def on(cls, sheet: Path, source: str, width: int) -> "Seen":
        with Image.open(sheet) as opened:
            places = note_of(opened, "sheet")
        if places is None:
            raise Fail(f"{sheet} is not a picture that `look` made.")
        name = source if source in places else Path(source).name
        if name not in places:
            raise Fail(f"{source} is not on {sheet}. It shows: {', '.join(places)}.")
        place = Box(*places[name])
        return cls(sheet, name, place, place.w / width)

    def in_file(self, spec: str, seen: Box) -> Box:
        x, y = seen.x + seen.w / 2, seen.y + seen.h / 2
        at = self.place
        if not (at.x <= x <= at.right and at.y <= y <= at.bottom):
            raise Fail(
                f"{spec} is not on {self.name}, which stands at {at.x:.0f},{at.y:.0f},{at.w:.0f},{at.h:.0f} on {self.sheet}."
            )
        return Box(
            (seen.x - at.x) / self.share,
            (seen.y - at.y) / self.share,
            seen.w / self.share,
            seen.h / self.share,
        )
