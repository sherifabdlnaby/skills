import json
import re
from dataclasses import dataclass

from PIL import ImageChops, ImageStat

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
SAYS = "e => ([...e.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join(' ').trim() || e.placeholder || e.alt || (/^(IMG|SVG|CANVAS|VIDEO|INPUT)$/i.test(e.tagName) ? e.tagName : '')).replace(/\\s+/g, ' ')"
KIND = "e => e.tagName.toLowerCase() + [...e.classList].slice(0, 1).map(c => '.' + CSS.escape(c)).join('')"
LOOK = "e => { const s = getComputedStyle(e); return [s.color, s.backgroundColor, s.borderRadius, s.fontSize, s.fontWeight, s.borderColor].join() + '|' + s.textAlign }"
ALL = "[...document.body.querySelectorAll('*')].map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width && r.height && !capture.covered(e))"
NAME = f"""(areas => {{
  const says = {SAYS}, kind = {KIND}, look = {LOOK}, all = {ALL}
  const told = (e, r) => {{
    if (/^T[DH]$/.test(e.tagName) && says(e)) {{ const text = document.createRange(); text.selectNodeContents(e); r = text.getBoundingClientRect() }}
    const column = e.closest('td, th'), up = e.parentElement, home = up && up.getBoundingClientRect()
    const kin = column ? `column ${{column.cellIndex}}` : (up ? kind(up) : '') + '>' + kind(e)
    return {{
      rect: [r.left, r.top, r.width, r.height], kind: kind(e), text: says(e), look: look(e), selector: e.id ? '#' + CSS.escape(e.id) : says(e) && says(e).length <= 30 ? 'text=' + says(e) : kind(e),
      key: column ? `column ${{column.cellIndex}}` : e.id || kin, kin, head: !!column && column.tagName === 'TH',
      title: column ? (column.closest('table')?.rows[0]?.cells[column.cellIndex]?.innerText || '').trim() : '',
      home: !column && home && r.width < 60 && home.width <= 240 && home.height <= 80 ? [home.left, home.top, home.width, home.height] : null,
    }}
  }}
  return areas.map(([x, y, w, h]) => {{
    const hit = all.map(([e, r]) => [e, r, Math.max(0, Math.min(r.right, x + w) - Math.max(r.left, x)) * Math.max(0, Math.min(r.bottom, y + h) - Math.max(r.top, y))]).filter(([,, over]) => over > 0)
    const best = hit.map(([e, r, over]) => [over / (r.width * r.height + w * h - over), e, r]).sort((a, b) => b[0] - a[0])[0]
    return {{ says: hit.filter(([e]) => says(e)).map(([e, r]) => told(e, r)), best: best ? told(best[1], best[2]) : null }}
  }})
}})(%s)"""
COLUMNS = "[...document.querySelectorAll('th')].map(e => e.innerText.trim())"
TWIN = f"""(asked => {{
  const says = {SAYS}, kind = {KIND}, look = {LOOK}, all = {ALL}
  return asked.map(({{ kind: k, text, rect: [x, y, w, h] }}) => {{
    const near = all.filter(([e]) => kind(e) === k && says(e) === text).map(([e, r]) => [Math.hypot(r.left - x, r.top - y), e]).sort((a, b) => a[0] - b[0])[0]
    const under = [x + w / 2, x + 6, x + w - 6].map(left => document.elementFromPoint(left, y + h / 2)).filter(e => e && kind(e) === k).map(says)[0]
    return {{ was: under || '', twin: near ? look(near[1]) : null }}
  }})
}})(%s)"""


@dataclass
class Change:
    region: list[float]
    areas: list[list[float]]
    selector: str = ""
    text: str = ""
    kin: str = ""
    home: list[float] | None = None


def areas(before: Page, after: Page) -> list[list[float]]:
    bands = ImageChops.difference(before.image, after.image).split()
    mask = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2]).point(
        lambda v: 255 if v > SEEN else 0
    )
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
            found.append(
                [
                    v / after.scale
                    for v in (
                        left + tight[0],
                        top + tight[1],
                        tight[2] - tight[0],
                        tight[3] - tight[1],
                    )
                ]
            )
    return sorted(found, key=lambda a: (a[1], a[0]))


def union(regions: list[list[float]]) -> list[float]:
    x = min(r[0] for r in regions)
    y = min(r[1] for r in regions)
    return [
        x,
        y,
        max(r[0] + r[2] for r in regions) - x,
        max(r[1] + r[3] for r in regions) - y,
    ]


def meets(a: list[float], b: list[float]) -> bool:
    return (
        a[0] < b[0] + b[2]
        and b[0] < a[0] + a[2]
        and a[1] < b[1] + b[3]
        and b[1] < a[1] + a[3]
    )


def shifted(before: Page, after: Page, region: list[float]) -> bool:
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


def kin_at(page: Page, regions: list[list[float]]) -> set[str]:
    if page.tab is None:
        return set()
    named = page.asks(NAME % json.dumps(regions))
    return {name["best"]["kin"] for name in named if name["best"]}


def closest(area: list[float], elements: list[dict]) -> list[dict]:

    def fit(element: dict) -> float:
        x, y, w, h = element["rect"]
        across = max(0, min(x + w, area[0] + area[2]) - max(x, area[0]))
        down = max(0, min(y + h, area[1] + area[3]) - max(y, area[1]))
        return across * down / (w * h + area[2] * area[3] - across * down)

    return sorted(elements, key=fit, reverse=True)[:1]


def grouped(
    before: Page, after: Page, found: list[list[float]]
) -> tuple[list[Change], list[Change]]:
    if after.tab is None:
        return [Change(area, [area]) for area in found], []
    named = after.asks(NAME % json.dumps(found))
    pairs = [
        (area, e)
        for area, name in zip(found, named)
        for e in (name["says"] if before.tab else closest(area, name["says"]))
    ]
    twins, columns = [None] * len(pairs), []
    if before.tab:
        twins = before.asks(TWIN % json.dumps([e for _, e in pairs]))
        columns = before.tab.evaluate(COLUMNS)
    groups: dict[str, list] = {}
    told, minor = set(), []

    def shift(area: list[float], element: dict) -> None:
        minor.append(Change(area, [area], element["selector"], element["text"][:40]))

    for (area, element), other in zip(pairs, twins):
        if other and ticks(other["was"], element["text"]):
            told.add(id(area))
            after.note(
                f"'{element['text']}' is a clock, so it does not count as a change."
            )
            continue
        if other is None:
            same = not meets(area, element["rect"]) or shifted(
                before, after, element["rect"]
            )
        else:
            same = other["twin"] == element["look"]
        if same:
            shift(area, element)
            continue
        told.add(id(area))
        groups.setdefault(element["key"], []).append((area, element, other))
    named_areas = {id(area) for area, _ in pairs}
    for area, name in zip(found, named):
        element = name["best"]
        if id(area) in named_areas or element is None:
            continue
        if min(area[2:]) < THIN or shifted(before, after, element["rect"]):
            shift(area, element)
        else:
            groups.setdefault(element["key"], []).append((area, element, None))
    changes = []
    for members in groups.values():
        _, element, other = min(members, key=lambda m: m[1]["head"])
        changes.append(
            Change(
                element["rect"],
                [e["rect"] for _, e, _ in members],
                element["selector"],
                caption(other, element, columns),
                element["kin"],
                element["home"],
            )
        )
    return changes, minor


def ticks(was: str, now: str) -> bool:
    return bool(CLOCK.search(was)) and CLOCK.sub("", was) == CLOCK.sub("", now)


def caption(other: dict | None, element: dict, columns: list[str]) -> str:
    title = element["title"]
    if title and columns:
        return f"{'New look' if title in columns else 'New column'}: {title}"
    now = element["text"]
    short = now if len(now) <= 24 else ""
    if other is None:
        return f"Now: {short}" if short else "Changed"
    if other["twin"]:
        aligned = other["twin"].split("|")[0] == element["look"].split("|")[0]
        what = "Moved" if aligned else "New look"
        return f"{what}: {short}" if short else what
    if other["was"] and len(other["was"]) <= 24 and short:
        return f"{other['was']} \u2192 {short}"
    return f"New: {short}" if short else "New"
