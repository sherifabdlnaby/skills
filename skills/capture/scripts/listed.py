"""Read the elements that a simulator tool lists as a page, so that marks can name them.

Each tool has its own JSON. All of them give an element a name and an object with x, y, width and height.
"""

import re

from PIL import Image

from draw import Box
from find import Element

SIDES = ("x", "y", "width", "height")
NAMES = ("text", "label", "AXLabel", "name", "title", "value", "AXValue")
IDS = ("identifier", "AXUniqueId", "id")
PHONE = 400
PORTRAIT = 1.6


def is_area(part: object) -> bool:
    return isinstance(part, dict) and all(
        isinstance(part.get(side), (int, float)) for side in SIDES
    )


def first(data: dict, keys: tuple[str, ...]) -> str:
    return next((v for k in keys if isinstance(v := data.get(k), str) and v), "")


def elements(data: object, parent: Element | None = None) -> list[Element]:
    if isinstance(data, list):
        return [e for part in data for e in elements(part, parent)]
    if not isinstance(data, dict):
        return []
    name = first(data, NAMES)
    area = next((part for part in (data, *data.values()) if is_area(part)), None)
    if not area or (area is data and not name):
        return [e for part in data.values() for e in elements(part, parent)]
    kind = re.sub(r".*\.|XCUIElementType", "", first(data, ("type", "role"))).lower()
    made = Element(
        kind or "div",
        {"aria-label": name, "id": first(data, IDS)},
        Box(*(float(area[side]) for side in SIDES)),
        parent=parent,
    )
    kids = [e for p in data.values() if p is not area for e in elements(p, made)]
    made.parts = kids or [name]
    return [made]


def pixels_of_a_unit(found: list[Element], image: Image.Image) -> float:
    """iOS lists points and Android lists pixels, and no tool says which."""
    for e in found:
        x, y, w, h = e.box
        if x == y == 0 and w and abs(h / w - image.height / image.width) < 0.02:
            return image.width / w

    def share_inside(ratio: int) -> float:
        inside = [
            e.box.right * ratio <= image.width + 2
            and e.box.bottom * ratio <= image.height + 2
            for e in found
        ]
        return sum(inside) / len(inside)

    return next((ratio for ratio in (3, 2) if share_inside(ratio) >= 0.9), 1)


def ratio_of(image: Image.Image, unit: float) -> float:
    if unit == 1 and image.height > PORTRAIT * image.width:
        return image.width / PHONE
    return unit


def screen(found: list[Element], image: Image.Image, scale: float | None):
    flat = [e for top in found for e in (top, *top.all)]
    unit = pixels_of_a_unit(flat, image)
    scale = scale or ratio_of(image, unit)
    for e in flat:
        e.box = Box(*(v * unit / scale for v in e.box))
    root = Element("body", {}, Box(0, 0, image.width / scale, image.height / scale))
    root.parts = found
    for e in found:
        e.parent = root
    return root, scale
