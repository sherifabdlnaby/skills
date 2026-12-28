"""What can stand around a screenshot. Every measure of a hardware is a share of the width of its body."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from PIL import Image

from draw import Box, Canvas, Color, Shadow, circle, color
from output import Fail
from page import Page

BEZEL, CAMERA, LENS = color("#141517"), color("#050506"), color("#23283a")
METAL, SHADE, UNDER = color("#c9cbd0"), color("#9599a0"), color("#85888f")
FLOOR = (Shadow(0, 0, 0.5, 0.35), Shadow(6, 7, -3, 0.34))
SEEN, BLACK = 24, 40
CLOCK = re.compile(r"\d{1,2}:\d\d")


def side_buttons(*buttons: tuple[int, float, float]) -> Callable:
    """Buttons on the left (-1) or the right (1), each with its top and its height."""

    def paint(on: Canvas, body: Box, edge: Color) -> None:
        out, deep = body.w * 0.008, body.w * 0.03
        for side, top, tall in buttons:
            x = body.x - out if side < 0 else body.right + out - deep
            box = Box(x, body.y + top * body.w, deep, tall * body.w)
            on.rect(box, edge, out)

    return paint


def deck(on: Canvas, foot: Box) -> None:
    corner, lip, wide = foot.h * 0.45, foot.h * 0.5, foot.w * 0.15
    on.shadows(foot, corner, FLOOR)
    on.rect(foot, UNDER, corner)
    on.rect(Box(foot.x, foot.y, foot.w, foot.h * 0.7), METAL, foot.h * 0.3)
    notch = foot.x + (foot.w - wide) / 2
    on.rect(Box(notch, foot.y, wide, lip), SHADE, lip * 0.5)
    on.rect(Box(notch, foot.y, wide, lip * 0.5), SHADE)


def stand(on: Canvas, foot: Box) -> None:
    middle, plate = foot.center[0], foot.h * 0.13
    base = Box(foot.x, foot.bottom - plate, foot.w, plate)
    on.shadows(base, plate / 2, FLOOR)
    top, low = foot.w * 0.30, foot.w * 0.34
    neck = [
        (middle - top, foot.y),
        (middle + top, foot.y),
        (middle + low, base.y + 1),
        (middle - low, base.y + 1),
    ]
    on.strokes([], METAL, 0, 1, [(neck, METAL)], shadow=False)
    shade = [(middle - top, foot.y), (middle + top, foot.y)]
    shade += [
        (middle + top, foot.y + foot.h * 0.12),
        (middle - top, foot.y + foot.h * 0.12),
    ]
    on.strokes([], SHADE, 0, 1, [(shade, SHADE)], shadow=False)
    on.rect(base, color("#a5a8ae"), plate / 2)


@dataclass(frozen=True)
class Hardware:
    use: str
    rim: float
    corner: float
    edge: Color
    least_and_most_height: tuple[float, float]
    window: str = ""
    handheld: bool = False
    camera: tuple[float, float, float] | None = None
    status_bar: float = 0
    body: float = 1
    foot: tuple[float, float] = (0, 0)
    buttons: Callable | None = None
    paint_foot: Callable | None = None


HARDWARE = {
    "phone": Hardware(
        "a narrow page, by itself",
        rim=0.03, corner=0.153, edge=color("#5d6066"), least_and_most_height=(0, 99), handheld=True,
    ),
    "iphone": Hardware(
        "an iOS app, or a web page on iOS",
        rim=0.028, corner=0.165, edge=color("#8b8d92"), least_and_most_height=(1.5, 2.6),
        window="390x844", handheld=True, camera=(0.3, 0.088, 0.03), status_bar=0.142,
        buttons=side_buttons((-1, 0.38, 0.08), (-1, 0.54, 0.145), (-1, 0.72, 0.145), (1, 0.6, 0.23)),
    ),
    "android": Hardware(
        "an Android app, or a web page on Android",
        rim=0.024, corner=0.115, edge=color("#6f757c"), least_and_most_height=(1.5, 2.6),
        window="412x915", handheld=True, camera=(0.055, 0.055, 0.032), status_bar=0.115,
        buttons=side_buttons((1, 0.46, 0.13), (1, 0.66, 0.26)),
    ),
    "laptop": Hardware(
        "only when the user asks for one",
        rim=0.014, corner=0.022, edge=color("#9a9da3"), least_and_most_height=(0.45, 0.8),
        window="1280x800", body=0.88, foot=(1, 0.021), paint_foot=deck,
    ),
    "monitor": Hardware(
        "only when the user asks for one",
        rim=0.013, corner=0.014, edge=color("#8b8e94"), least_and_most_height=(0.4, 0.8),
        window="1440x810", foot=(0.26, 0.12), paint_foot=stand,
    ),
}  # fmt: skip
HANDHELD = tuple(name for name, one in HARDWARE.items() if one.handheld)
NARROW = 500
TALLEST_STATUS_BAR, CLEAR, HOLE_ROOM = 0.16, 0.4, 0.05
FRAMES = {
    "browser": "a page that was saved in a browser, by itself. --address changes its text",
    **{name: one.use for name, one in HARDWARE.items()},
    "none": "no browser bar and no phone, on a backdrop",
}


def is_narrow(page: Page) -> bool:
    return bool(page.finder) and page.size[0] <= NARROW


def frame_of(args, page: Page) -> str | None:
    if getattr(args, "bare", False) or args.frame == "none":
        return None
    if args.frame:
        return args.frame
    if is_narrow(page):
        return "phone"
    return "browser" if page.address and not args.no_browser else None


def screen_width(name: str, wide: float) -> float:
    one = HARDWARE[name]
    return wide * one.body * (1 - 2 * one.rim)


def must_agree(args) -> None:
    if args.no_browser and (args.address or args.frame == "browser"):
        raise Fail(
            "--no-browser leaves the browser bar out, and --address and --frame browser ask for it. Leave out one of the two."
        )


def must_be_bare(args) -> None:
    if args.bare and (args.address or args.frame not in (None, "none")):
        raise Fail(
            "--bare has no frame, so it takes no --frame and no --address. Leave out --bare, and give a --style."
        )


def must_fit(name: str | None, page: Page) -> None:
    if name == "browser" and not page.address:
        raise Fail(
            f'nothing says which address {page.source} has. Pass --address "app.example.com/members" with --frame browser.'
        )
    if name not in HARDWARE:
        return
    one, (wide, tall) = HARDWARE[name], page.size
    least, most = one.least_and_most_height
    if not least <= tall / wide <= most:
        raise Fail(
            f"{page.source} shows {wide:.0f}x{tall:.0f}, which is no screen of --frame {name}. "
            f"Take it in a window of about {one.window}, scroll to what matters, and leave out --full. Or leave out --frame."
        )


def has_camera(name: str | None) -> bool:
    return name in HARDWARE and HARDWARE[name].camera is not None


def spread(tones: Image.Image) -> int:
    low, high = tones.getextrema()
    return high - low


def needs_strip(name: str | None, *pages: Page) -> bool:
    """A web page has no status bar, and an app draws its own around the camera."""
    if not has_camera(name):
        return False
    wide, tall, top = HARDWARE[name].camera

    def covers(page: Page) -> bool:
        across = page.image.width

        def tones(share: float, trim: float = 0) -> Image.Image:
            left, right = (0.5 - share / 2) * across, (0.5 + share / 2) * across
            low, high = (top + trim) * across, (top + tall - trim) * across
            return page.image.crop(tuple(map(round, (left, low, right, high)))).convert(
                "L"
            )

        band = tones(CLEAR)
        if spread(band) <= SEEN:
            return False
        solid_black = tones(wide / 2, tall / 4).getextrema()[1] < BLACK
        beside = band.copy()
        hole = round((CLEAR - wide - HOLE_ROOM) / 2 * across)
        beside.paste(band.getpixel((0, 0)), (hole, 0, band.width - hole, band.height))
        return not (solid_black and spread(beside) <= SEEN)

    def has_clock(page: Page) -> bool:
        end = TALLEST_STATUS_BAR * page.size[0]
        return any(
            e.box.bottom <= end
            and isinstance(part, str)
            and CLOCK.fullmatch(part.strip())
            for e in page.elements
            for part in e.parts
        )

    return any(covers(p) or (p.address and not has_clock(p)) for p in pages)


def paint_camera(on: Canvas, box: Box) -> None:
    on.rect(box, CAMERA, box.h / 2)
    r = box.h * 0.17
    lens = circle(box.right - box.h / 2, box.center[1], r)
    on.strokes([], LENS, 0, 1, [(lens, LENS)], shadow=False)
