"""Where a label and its arrow go: near the target, on an empty part of the page."""

import heapq
import math
from array import array
from dataclasses import dataclass, field

from PIL import Image, ImageChops

from draw import Box, Point

CELL = 6
FINE = 12
GAP = 8
STEP = 10


def bow(a: Point, b: Point, bend: float) -> Point:
    return (
        (a[0] + b[0]) / 2 - (b[1] - a[1]) * bend,
        (a[1] + b[1]) / 2 + (b[0] - a[0]) * bend,
    )


def roomy(r: Box) -> bool:
    return r.w > 170 and r.h > 80


def row(r: Box) -> bool:
    return r.w > 240 and r.w > r.h * 4


def clamp(v: float, low: float, high: float) -> float:
    return max(low, min(high, v))


def _pooled(image: Image.Image, pick) -> Image.Image:
    """The lightest or darkest of each FINE x FINE square, at its top left corner."""
    for by in (1, 2, 4, 4):
        for across, down in ((-by, 0), (0, -by)):
            image = pick(image, ImageChops.offset(image, across, down))
    return image


class Busy:
    """How much text and how many controls stand on each part of a picture."""

    def __init__(self, width: float, height: float, views: list) -> None:
        self.cols, self.rows = math.ceil(width / CELL), math.ceil(height / CELL)
        cells = [0.0] * (self.cols * self.rows)
        shown = 0.0
        for view in views:
            box = view.inside
            shown += box.w * box.h
            x0, y0 = math.floor(box.x / CELL), math.floor(box.y / CELL)
            across = min(self.cols, math.ceil(box.right / CELL)) - x0
            down = min(self.rows, math.ceil(box.bottom / CELL)) - y0
            crop, k = view.crop, view.page.scale
            per = CELL / view.s * k
            start = (
                crop.x * k + (x0 * CELL - box.x) / view.s * k,
                crop.y * k + (y0 * CELL - box.y) / view.s * k,
            )
            gray = view.page.gray.transform(
                (across * FINE, down * FINE),
                Image.Transform.AFFINE,
                (per / FINE, 0, start[0], 0, per / FINE, start[1]),
                Image.Resampling.BILINEAR,
            ) if per < FINE * 1.5 else view.page.gray.resize(
                (across * FINE, down * FINE),
                Image.Resampling.BILINEAR,
                box=(
                    max(0, start[0]),
                    max(0, start[1]),
                    min(view.page.gray.width, start[0] + across * per),
                    min(view.page.gray.height, start[1] + down * per),
                ),
            )  # fmt: skip
            size = (across, down)
            spread = ImageChops.subtract(
                _pooled(gray, ImageChops.lighter), _pooled(gray, ImageChops.darker)
            )
            corners = spread.transform(
                size, Image.Transform.AFFINE, (FINE, 0, 0, 0, FINE, 0), Image.Resampling.NEAREST
            )  # fmt: skip
            for i, v in enumerate(corners.tobytes()):
                if v > 14:
                    cells[(y0 + i // across) * self.cols + x0 + i % across] = (
                        1 if v > 46 else 0.12
                    )
            if view.top:
                for y in range(
                    math.floor(view.y / CELL), math.ceil((view.y + view.top) / CELL)
                ):
                    for x in range(x0, x0 + across):
                        at = x * CELL - view.x
                        middle = abs(at - view.w / 2) < 180
                        cells[y * self.cols + x] = (
                            1 if at < 130 or at > view.w - 84 or middle else 0.14
                        )
        self.cells = cells
        self.share = sum(c == 1 for c in cells) / (shown / CELL / CELL)
        wide = self.cols + 1
        sums = array("d", bytes(8 * wide * (self.rows + 1)))
        for y in range(self.rows):
            total = 0.0
            for x in range(self.cols):
                total += cells[y * self.cols + x]
                sums[(y + 1) * wide + x + 1] = sums[y * wide + x + 1] + total
        self.sums = sums

    def under(self, r: Box) -> float:
        cols, rows, sums = self.cols, self.rows, self.sums
        x0 = min(cols, max(0, math.floor(r.x / CELL)))
        x1 = min(cols, max(0, math.ceil(r.right / CELL)))
        y0 = min(rows, max(0, math.floor(r.y / CELL))) * (cols + 1)
        y1 = min(rows, max(0, math.ceil(r.bottom / CELL))) * (cols + 1)
        return sums[y1 + x1] - sums[y1 + x0] - sums[y0 + x1] + sums[y0 + x0]

    def at(self, p: Point) -> float:
        x = min(self.cols - 1, max(0, math.floor(p[0] / CELL)))
        y = min(self.rows - 1, max(0, math.floor(p[1] / CELL)))
        return self.cells[y * self.cols + x]


@dataclass
class Spot:
    box: Box
    covers: float
    start: Point = (0, 0)
    end: Point = (0, 0)
    bend: float = 0
    points: list[Point] = field(default_factory=list)
    crossing: int = 0


def _ends(r: Box, start: Point) -> list[tuple[float, float, bool]]:
    gap = -20 if roomy(r) else GAP
    side = -8 if row(r) else gap

    def far(v: float, low: float, size: float) -> float:
        rim = min(12, size / 2)
        return clamp(v, low + rim, low + size - rim)

    x, y = far(start[0], r.x, r.w), far(start[1], r.y, r.h)
    found = []
    if start[1] < r.y:
        found.append((x, r.y - gap, True))
    if start[1] > r.bottom:
        found.append((x, r.bottom + gap, True))
    if start[0] < r.x:
        found.append((r.x - side, y, False))
    if start[0] > r.right:
        found.append((r.right + side, y, False))
    return found


def best(
    mark,
    marks: list,
    others: list[Spot],
    busy: Busy,
    bounds: Box,
    views: list,
    taken: list[Box],
) -> Spot | None:
    """The cheapest spot. Candidates come cheapest first, so the search ends at the first one that no cheaper one can beat."""
    w, h, k, target = mark.w, mark.h, mark.k, mark.target
    blocked = [
        *(o.target.grown(6) for o in marks if o is not mark and not roomy(o.target)),
        *(o.box.grown(8) for o in others),
        *(r.grown(6) for r in taken),
    ]
    own = target.grown(5)
    lines = [p for o in others for p in o.points]
    edges = [v.inside for v in views]
    phones = [v.inside for v in views if v.handheld]
    open_target = roomy(target) or row(target)
    reach, center = 250 * k, target.center
    queue = []
    y = max(bounds.y, target.y - reach)
    while y <= min(bounds.bottom - h, target.bottom + reach):
        x = max(bounds.x, target.x - reach - w)
        while x <= min(bounds.right - w, target.right + reach):
            box = Box(x, y, w, h)
            x += STEP
            if box.meets(own) or any(box.meets(r) for r in blocked):
                continue
            cost = busy.under(box.grown(3)) * 0.9
            for e in edges:
                inside = (
                    box.x >= e.x
                    and box.right <= e.right
                    and box.y >= e.y
                    and box.bottom <= e.bottom
                )
                if not inside and box.meets(e):
                    cost += 2.5
            if any(box.meets(e) for e in phones):
                cost += 9
            middle = box.center
            cost += math.hypot(middle[0] - center[0], middle[1] - center[1]) * 0.004
            for ex, ey, up in _ends(target, middle):
                if (
                    abs(ey - middle[1]) > abs(ex - middle[0]) * 0.9
                    or box.x < ex < box.right
                ):
                    start = (
                        clamp(ex, box.x + w * 0.3, box.x + w * 0.7),
                        box.y - 5 if ey < box.y else box.bottom + 5,
                    )
                else:
                    start = (box.x - 8 if ex < box.x else box.right + 8, middle[1])
                length = math.hypot(ex - start[0], ey - start[1])
                if length < mark.least * k or box.grown(18 * k).holds((ex, ey)):
                    continue
                total = (
                    cost
                    + abs(length - 78 * k) * 0.022
                    + max(0, length - 130 * k) * 0.16
                )
                if up and row(target):
                    total += 12
                heapq.heappush(queue, (total, len(queue), box, start, (ex, ey), up))
        y += STEP
    top, least = None, math.inf
    while queue:
        low, _, box, start, end, up = heapq.heappop(queue)
        if low >= least:
            break
        if open_target:
            low += busy.under(Box(end[0] - 9, end[1] - 9, 18, 18)) * 0.9
        elif busy.at(end) == 1:
            low += 5
        if low >= least or any(box.grown(5).holds(p) for p in lines):
            continue
        for bend in (0.2, -0.2):
            c = bow(start, end, bend)
            points = [
                (
                    (1 - t) ** 2 * start[0] + 2 * t * (1 - t) * c[0] + t * t * end[0],
                    (1 - t) ** 2 * start[1] + 2 * t * (1 - t) * c[1] + t * t * end[1],
                )
                for t in ((i + 1) / 20 for i in range(19))
            ]
            near = box.grown(6)
            if any(near.holds(p) for p in points[8:]):
                continue
            deep = target.grown(-24)
            if any(
                box.holds(p)
                or deep.holds(p)
                or (not open_target and target.holds(p))
                or p[0] < 4
                or p[1] < 4
                or p[0] > bounds.right
                or p[1] > bounds.bottom
                or any(r.holds(p) for r in blocked)
                or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 14 for q in lines)
                for p in points
            ):
                continue
            crossing = sum(busy.at(p) == 1 for p in points)
            across = abs(points[18][0] - points[14][0])
            down = abs(points[18][1] - points[14][1])
            landing = across - down if up else down - across
            total = low + crossing * 0.85 + max(0, landing) * 0.4
            if total < least:
                least = total
                top = Spot(
                    box, busy.under(box.grown(1)), start, end, bend, points, crossing
                )
    return top


def place(
    marks: list, busy: Busy, bounds: Box, views: list, taken: list[Box]
) -> list[Spot | None]:
    """Spots for arrows that keep clear of each other. Two more rounds let the first ones move for the last ones."""
    put: list[Spot | None] = []
    for mark in marks:
        others = [p for p in put if p]
        put.append(best(mark, marks, others, busy, bounds, views, taken))
    if len(marks) > 1:
        for _ in range(2):
            for i, mark in enumerate(marks):
                others = [p for j, p in enumerate(put) if p and j != i]
                put[i] = best(mark, marks, others, busy, bounds, views, taken)
    return put


def beside(mark, busy: Busy, bounds: Box, blocked: list[Box]) -> Spot | None:
    """The emptiest spot that touches the target, for a mark without an arrow."""
    w, h, t, g = mark.w, mark.h, mark.target.grown(9), 9
    cx, cy = t.center
    spots = [
        (t.right + g, cy - h / 2),
        (t.x - g - w, cy - h / 2),
        (cx - w / 2, t.y - g - h),
        (cx - w / 2, t.bottom + g),
        (t.x, t.y - g - h),
        (t.x, t.bottom + g),
        (t.right - w, t.y - g - h),
        (t.right - w, t.bottom + g),
    ]
    free = [
        Spot(b, busy.under(b))
        for b in (Box(x, y, w, h) for x, y in spots)
        if b.x >= bounds.x
        and b.y >= bounds.y
        and b.right <= bounds.right
        and b.bottom <= bounds.bottom
        and not any(b.meets(r) for r in blocked)
    ]
    return min(free, key=lambda s: s.covers, default=None)


def pin_at(
    r: Box, busy: Busy, used: list[Box], targets: list[Box], bounds: Box
) -> Spot:
    """Where the number of a target stands: beside it, on nothing else."""
    s, far = 24, 17
    cx, cy = r.center
    spots = [
        (r.x - far, cy),
        (r.right + far, cy),
        (cx, r.y - far),
        (cx, r.bottom + far),
        (r.x - 4, r.y - 4),
        (r.right + 4, r.y - 4),
    ]

    def cost(i: int) -> float:
        box = Box(spots[i][0] - s / 2, spots[i][1] - s / 2, s, s)
        return (
            busy.under(box)
            + i * 0.4
            + (4 if i > 3 else 0)
            + (90 if any(u.meets(box) for u in used) else 0)
            + (30 if i < 4 and any(t.meets(box) for t in targets) else 0)
            + (60 if box.x < bounds.x - 8 or box.right > bounds.right + 8 else 0)
        )

    x, y = spots[min(range(len(spots)), key=cost)]
    box = Box(x - s / 2, y - s / 2, s, s)
    return Spot(box, busy.under(box), end=(x, y))
