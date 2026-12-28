import math
import re
from dataclasses import dataclass

from PIL import Image, ImageChops, ImageStat

from draw import Box
from find import Element, matches
from page import Page

CELL = 8
SEEN = 24
SAME = 1.5
NEAR = 24
CLOCK = re.compile(
    r"\b(just now|now|\d+ ?(s|secs?|seconds?|m|mins?|minutes?|h|hours?|days?) ago|\d{1,2}:\d\d(:\d\d)?)\b",
    re.I,
)
THIN = 9
LARGE = 0.25


@dataclass
class Change:
    region: Box
    areas: list[Box]
    selector: str = ""
    text: str = ""
    kin: str = ""
    home: Box | None = None


@dataclass
class Told:
    box: Box
    kind: str
    text: str
    look: str
    selector: str
    key: str
    kin: str
    head: bool
    title: str
    home: Box | None


def showing(page: Page) -> list[Element]:
    return [e for e in page.elements if e.box.w and e.box.h and not e.covered]


def column(cell: Element) -> tuple[int, str]:
    at = [k for k in cell.parent.kids if k.tag in ("td", "th")].index(cell)
    table = next((up for up in cell.over() if up.tag == "table"), None)
    first = next((e for e in table.all if e.tag == "tr"), None) if table else None
    heads = first.kids if first else []
    return at, heads[at].says if at < len(heads) else ""


def told(e: Element) -> Told:
    cell = next((up for up in (e, *e.over()) if up.tag in ("td", "th")), None)
    up, text = e.parent, e.own
    kin, title = f"{up.kind if up else ''}>{e.kind}", ""
    if cell:
        at, title = column(cell)
        kin = f"column {at}"
    small = up and not cell and e.box.w < 60 and up.box.w <= 240 and up.box.h <= 80
    if name := e.attrs.get("id"):
        selector = f"#{name}"
    else:
        selector = f"text={text}" if text and len(text) <= 30 else e.kind
    return Told(
        e.box, e.kind, text, e.look, selector,
        kin if cell else e.attrs.get("id") or kin, kin,
        bool(cell) and cell.tag == "th", title, up.box if small else None,
    )  # fmt: skip


def shared(a: Box, b: Box) -> float:
    across = min(a.right, b.right) - max(a.x, b.x)
    down = min(a.bottom, b.bottom) - max(a.y, b.y)
    return max(0, across) * max(0, down)


def named(page: Page, found: list[Box]) -> list[tuple[list[Told], Told | None]]:
    every, names = showing(page), []
    for area in found:
        hit = [(e, over) for e in every if (over := shared(e.room, area)) > 0]

        def fit(one: tuple[Element, float], area: Box = area) -> float:
            box, over = one[0].room, one[1]
            return over / (box.w * box.h + area.w * area.h - over)

        best = max(hit, key=fit, default=None)
        says = [told(e) for e, _ in hit if e.own]
        names.append((says, told(best[0]) if best else None))
    return names


@dataclass
class Twin:
    """The same element on the other side: what stood in its place, and how it looks there."""

    was: str
    look: str | None


def twin(page: Page, e: Told) -> Twin:
    alike = [o for o in showing(page) if o.kind == e.kind]
    same = [o for o in alike if o.own == e.text]
    near = min(same, key=lambda o: math.dist(o.box[:2], e.box[:2]), default=None)
    y = e.box.y + e.box.h / 2
    was = ""
    for x in (e.box.x + e.box.w / 2, e.box.x + 6, e.box.right - 6):
        under = [o for o in alike if o.room.holds((x, y))]
        if under:
            was = under[-1].own
            break
    return Twin(was, near.look if near else None)


def apart(one: Image.Image, other: Image.Image) -> Image.Image:
    """How far each pixel is from the other, in the color channel that differs most."""
    red, green, blue = ImageChops.difference(one, other).split()
    return ImageChops.lighter(ImageChops.lighter(red, green), blue)


def areas(before: Page, after: Page) -> list[Box]:
    mask = apart(before.image, after.image).point(lambda v: 255 if v > SEEN else 0)
    step = round(CELL * after.scale)
    cells = mask.reduce(step)
    lit = cells.load()
    seen, found = set(), []
    for y in range(cells.height):
        for x in range(cells.width):
            if not lit[x, y] or (x, y) in seen:
                continue
            seen.add((x, y))
            stack, x0, y0, x1, y1 = [(x, y)], x, y, x, y
            while stack:
                cx, cy = stack.pop()
                x0, y0, x1, y1 = min(x0, cx), min(y0, cy), max(x1, cx), max(y1, cy)
                for nx in range(max(0, cx - 2), min(cells.width, cx + 3)):
                    for ny in range(max(0, cy - 1), min(cells.height, cy + 2)):
                        if lit[nx, ny] and (nx, ny) not in seen:
                            seen.add((nx, ny))
                            stack.append((nx, ny))
            left, top = x0 * step, y0 * step
            tight = mask.crop((left, top, (x1 + 1) * step, (y1 + 1) * step)).getbbox()
            edges = (
                left + tight[0],
                top + tight[1],
                tight[2] - tight[0],
                tight[3] - tight[1],
            )
            found.append(Box(*(v / after.scale for v in edges)))
    return sorted(found, key=lambda a: (a[1], a[0]))


def union(regions: list[Box]) -> Box:
    whole = regions[0]
    for one in regions[1:]:
        whole = whole.around(one)
    return whole


def shifted(before: Page, after: Page, region: Box) -> bool:
    across, down = after.size
    if region[2] * region[3] > across * down * LARGE:
        return False
    s = after.scale
    x, y, w, h = (round(v * s) for v in region)
    now = after.image.crop((x, y, x + w, y + h)).convert("L")
    for far in range(1, round(NEAR * s) + 1):
        for dx, dy in ((far, 0), (-far, 0), (0, far), (0, -far)):
            was = before.image.crop((x + dx, y + dy, x + dx + w, y + dy + h))
            apart = ImageChops.difference(now, was.convert("L"))
            if ImageStat.Stat(apart).mean[0] < SAME:
                return True
    return False


def kin_at(page: Page, regions: list[Box]) -> set[str]:
    return {best.kin for _, best in named(page, regions) if best}


def closest(area: Box, elements: list[Told]) -> list[Told]:
    def fit(e: Told) -> float:
        over = shared(e.box, area)
        return over / (e.box.w * e.box.h + area.w * area.h - over)

    return sorted(elements, key=fit, reverse=True)[:1]


def grouped(
    before: Page, after: Page, found: list[Box]
) -> tuple[list[Change], list[Change]]:
    if not after.finder:
        return [Change(area, [area]) for area in found], []
    names = named(after, found)
    pairs = [
        (area, e)
        for area, (says, _) in zip(found, names)
        for e in (says if before.finder else closest(area, says))
    ]
    twins: list[Twin | None] = [None] * len(pairs)
    columns = []
    if before.finder:
        twins = [twin(before, e) for _, e in pairs]
        columns = [e.says for e in before.elements if matches(e, "th")]
    groups: dict[str, list] = {}
    known, minor = set(), []

    def shift(area: Box, e: Told) -> None:
        minor.append(Change(area, [area], e.selector, e.text[:40]))

    for (area, e), other in zip(pairs, twins):
        if other and ticks(other.was, e.text):
            known.add(area)
            after.note(f"'{e.text}' is a clock, so it does not count as a change.")
            continue
        if other is None:
            same = not area.meets(e.box) or shifted(before, after, e.box)
        else:
            same = other.look == e.look
        if same:
            shift(area, e)
            continue
        known.add(area)
        groups.setdefault(e.key, []).append((area, e, other))
    texted = {area for area, _ in pairs}
    for area, (_, e) in zip(found, names):
        if area in texted or e is None:
            continue
        if min(area.w, area.h) < THIN or shifted(before, after, e.box):
            shift(area, e)
        else:
            groups.setdefault(e.key, []).append((area, e, None))
    changes = []
    for members in groups.values():
        _, e, other = min(members, key=lambda m: m[1].head)
        boxes = [m.box for _, m, _ in members]
        changes.append(
            Change(e.box, boxes, e.selector, caption(other, e, columns), e.kin, e.home)
        )
    return changes, minor


def ticks(was: str, now: str) -> bool:
    return bool(CLOCK.search(was)) and CLOCK.sub("", was) == CLOCK.sub("", now)


def caption(other: Twin | None, e: Told, columns: list[str]) -> str:
    if e.title and columns:
        return f"{'New look' if e.title in columns else 'New column'}: {e.title}"
    short = e.text if len(e.text) <= 24 else ""
    if other is None:
        return f"Now: {short}" if short else "Changed"
    if other.look:
        aligned = other.look.split("|")[0] == e.look.split("|")[0]
        what = "Moved" if aligned else "New look"
        return f"{what}: {short}" if short else what
    if other.was and len(other.was) <= 24 and short:
        return f"{other.was} \u2192 {short}"
    return f"New: {short}" if short else "New"
