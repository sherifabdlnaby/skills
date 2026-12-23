import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from chrome import Fail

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
RULER = 1100


def remember(spots: list[list[float]]) -> bytes:
    exif = Image.Exif()
    exif[NOTE] = "capture " + json.dumps(
        [[round(v, 4) for v in spot] for spot in spots], separators=(",", ":")
    )
    return exif.tobytes()


def recall(image: Image.Image) -> list[list[float]] | None:
    note = str(image.getexif().get(NOTE, ""))
    return json.loads(note[8:]) if note.startswith("capture ") else None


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


def tiles_of(path: Path, spots: list | None = None) -> list[Image.Image]:
    if path.suffix in (".mp4", ".gif", ".webm", ".mov"):
        return frames_of(path)
    try:
        with Image.open(path) as opened:
            spots = recall(opened) if spots is None else spots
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
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    told = subprocess.run(
        [ffmpeg, "-i", str(path)], capture_output=True, text=True, check=False
    ).stderr
    length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", told)
    if not length:
        raise Fail(f"{path} is not a clip that plays.")
    seconds = int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3])
    noted = re.search(r"capture ([\d., ]+)", told)
    times = (
        [float(t) for t in noted[1].split(",") if t.strip()]
        if noted
        else [seconds * (i + 0.5) / FRAMES for i in range(FRAMES)]
    )
    tiles = []
    with tempfile.TemporaryDirectory() as folder:
        for index, at in enumerate(times):
            name = f"{folder}/{index}.png"
            subprocess.run(
                [
                    *(ffmpeg, "-v", "error", "-ss", f"{min(at, seconds - 0.1):.2f}"),
                    *(
                        "-i",
                        str(path),
                        "-frames:v",
                        "1",
                        "-vf",
                        f"scale={FRAME}:-2",
                        name,
                    ),
                ],
                check=True,
            )
            with Image.open(name) as frame:
                tiles.append(frame.convert("RGB"))
    return tiles


def packed(tiles: list[Image.Image]) -> Image.Image:
    placed: list[tuple[int, int, Image.Image]] = []
    first, rest = tiles[0], sorted(tiles[1:], key=lambda t: -t.height)

    def free(x: int, y: int, w: int, h: int) -> bool:
        return x + w + GAP <= WIDTH and all(
            x + w + GAP <= px
            or px + p.width + GAP <= x
            or y + h + GAP <= py
            or py + p.height + GAP <= y
            for px, py, p in placed
        )

    for tile in (first, *rest):
        corners = [(GAP, GAP)] + [
            spot
            for px, py, p in placed
            for spot in (
                (px + p.width + GAP, py),
                (px, py + p.height + GAP),
                (GAP, py + p.height + GAP),
            )
        ]
        fits = [(y, x) for x, y in corners if free(x, y, tile.width, tile.height)]
        y, x = min(fits)
        placed.append((x, y, tile))
    size = (
        max(x + t.width for x, _, t in placed) + GAP,
        max(y + t.height for _, y, t in placed) + GAP,
    )
    board = Image.new("RGB", size, GROUND)
    for x, y, tile in placed:
        board.paste(tile, (x, y))
    return board


def save(board: Image.Image, stem: str, to: Path | None = None) -> str:
    name = to
    if to is None:
        handle, name = tempfile.mkstemp(prefix=f"{stem}.", suffix=".look.png")
        os.close(handle)
    board.save(name)
    return f"{name}  {board.width}x{board.height}, about {board.width * board.height // 750} tokens"


def look(paths: list[Path], spots: list | None = None, to: Path | None = None) -> str:
    boards = [packed(tiles_of(path, spots)) for path in paths]
    if len(boards) == 1:
        return save(boards[0], paths[0].stem, to)
    font = ImageFont.load_default(15)
    named = []
    for path, board in zip(paths, boards):
        head = Image.new("RGB", (board.width, board.height + 20), GROUND)
        ImageDraw.Draw(head).text((GAP, 4), path.name, font=font, fill="white")
        head.paste(board, (0, 20))
        named.append(head)
    whole = Image.new(
        "RGB", (max(b.width for b in named), sum(b.height for b in named)), GROUND
    )
    y = 0
    for board in named:
        whole.paste(board, (0, y))
        y += board.height
    return save(whole, "all", to)


def ruler(path: Path) -> str:
    try:
        with Image.open(path) as opened:
            image = flat(opened)
    except UnidentifiedImageError:
        raise Fail(f"{path} is not a picture.") from None
    small = scaled(image, RULER)
    share = small.width / image.width
    step = next(s for s in (20, 50, 100, 200, 500, 1000) if s * share >= 44)
    edge = 34
    board = Image.new("RGB", (small.width + edge, small.height + edge // 2), "#17191e")
    board.paste(small, (edge, edge // 2))
    draw = ImageDraw.Draw(board, "RGBA")
    font = ImageFont.load_default(11)
    for value in range(0, image.width, step):
        x = edge + value * share
        draw.line((x, edge // 2, x, board.height), fill=(255, 0, 90, 90))
        draw.text((x + 2, 1), str(value), font=font, fill="white")
    for value in range(0, image.height, step):
        y = edge // 2 + value * share
        draw.line((edge, y, board.width, y), fill=(255, 0, 90, 90))
        draw.text((2, y + 1), str(value), font=font, fill="white")
    return save(board, path.stem) + f". A line every {step} px of the file"
