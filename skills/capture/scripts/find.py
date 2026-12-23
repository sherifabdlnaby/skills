"""Find things on a saved page by the text that a person sees, or by a CSS selector."""

import difflib
import re
from dataclasses import dataclass, field
from functools import cached_property, lru_cache

from draw import Box

OFFERED = 14


@dataclass(eq=False)
class Element:
    tag: str
    attrs: dict[str, str]
    box: Box
    look: str = ""
    parent: "Element | None" = None
    parts: list = field(default_factory=list)
    hidden: bool = False
    covered: bool = False
    clipped: bool = False
    foreign: bool = False
    cell: Box | None = None

    @classmethod
    def read(cls, data: dict, shift: tuple[float, float], parent=None) -> "Element":
        def moved(box: list[float]) -> Box:
            return Box(box[0] + shift[0], box[1] + shift[1], *box[2:])

        flags = {k: k in data for k in ("hidden", "covered", "clipped", "foreign")}
        made = cls(
            data["tag"],
            data["attrs"],
            moved(data["box"]),
            data["look"],
            parent,
            **flags,
        )
        made.cell = moved(data["cell"]) if "cell" in data else None
        made.parts = [
            part if isinstance(part, str) else cls.read(part, shift, made)
            for part in data.get("kids", [])
        ]
        return made

    @property
    def room(self) -> Box:
        """All of a table cell, where `box` is only its text."""
        return self.cell or self.box

    @property
    def kids(self) -> list["Element"]:
        return [p for p in self.parts if isinstance(p, Element)]

    @cached_property
    def all(self) -> list["Element"]:
        """Everything in it, in the order of the page."""
        return [e for kid in self.kids for e in (kid, *kid.all)]

    @cached_property
    def says(self) -> str:
        return tidy("".join(p if isinstance(p, str) else p.whole for p in self.parts))

    @cached_property
    def whole(self) -> str:
        inline = self.tag in ("span", "b", "i", "em", "strong", "a", "code", "small")
        text = "".join(p if isinstance(p, str) else p.whole for p in self.parts)
        return text if inline else f" {text} "

    @cached_property
    def own(self) -> str:
        """Its text without that of the elements in it."""
        text = tidy(" ".join(p for p in self.parts if isinstance(p, str)))
        shape = self.tag in ("img", "svg", "canvas", "video", "input")
        return (
            text
            or self.attrs.get("placeholder")
            or self.attrs.get("alt")
            or (self.tag.upper() if shape else "")
        )

    @property
    def name(self) -> str:
        button = self.tag == "input" and self.attrs.get("type") in ("submit", "button")
        return tidy(
            self.attrs.get("aria-label")
            or self.attrs.get("placeholder")
            or self.attrs.get("alt")
            or (self.attrs.get("value", "") if button else "")
        )

    @property
    def seen(self) -> bool:
        return (
            not self.hidden
            and self.tag != "option"
            and (self.box.w > 0 or self.box.h > 0)
        )

    @property
    def classes(self) -> list[str]:
        return self.attrs.get("class", "").split()

    @property
    def kind(self) -> str:
        return self.tag + "".join(f".{c}" for c in self.classes[:1])

    def over(self) -> list["Element"]:
        return [self.parent, *self.parent.over()] if self.parent else []

    def says_or_named(self, text: str) -> bool:
        return text in self.says.lower() or text in self.name.lower()


def tidy(text: str) -> str:
    return " ".join(text.split())


TOKEN = re.compile(
    r"""(?P<space>\s*[>+~]\s*|\s+)|\#(?P<id>[\w-]+)|\.(?P<class>(?:[\w-]|\\.)+)|(?P<tag>\*|[a-zA-Z][\w-]*)"""
    r"""|\[\s*(?P<attr>[\w-]+)\s*(?:(?P<op>[~|^$*]?=)\s*(?:"(?P<dq>[^"]*)"|'(?P<sq>[^']*)'|(?P<bare>[^\]\s]+))\s*i?)?\s*\]"""
    r"""|:(?P<pseudo>[\w-]+)(?:\((?P<arg>(?:[^()]|\([^()]*\))*)\))?"""
)


PSEUDOS = {
    "not", "is", "where", "has", "checked", "disabled", "open", "visible", "first-child", "last-child", "only-child",
    "first-of-type", "last-of-type", "nth-child", "nth-last-child", "nth-of-type",
}  # fmt: skip


class Unknown(Exception):
    """The selector is not one that this file reads."""


def _nth(text: str, at: int) -> bool:
    text = {"odd": "2n+1", "even": "2n"}.get(text.strip(), text.replace(" ", ""))
    if re.fullmatch(r"-?\d+", text):
        return at == int(text)
    found = re.fullmatch(r"([+-]?\d*)n([+-]\d+)?", text)
    if not found:
        raise Unknown(text)
    step = int(found[1] + "1" if found[1] in ("", "+", "-") else found[1])
    left = at - int(found[2] or 0)
    return left == 0 if step == 0 else left % step == 0 and left // step >= 0


def _pseudo(e: Element, name: str, arg: str | None) -> bool:
    kin = e.parent.kids if e.parent else [e]
    same = [k for k in kin if k.tag == e.tag]
    if name in ("not", "is", "where"):
        return matches(e, arg or "") is (name != "not")
    if name == "has":
        return any(matches(k, arg or "") for k in e.all)
    if name in ("checked", "disabled", "open"):
        return name in e.attrs
    if name == "visible":
        return e.seen
    places = {
        "first-child": lambda: kin[0] is e,
        "last-child": lambda: kin[-1] is e,
        "only-child": lambda: len(kin) == 1,
        "first-of-type": lambda: same[0] is e,
        "last-of-type": lambda: same[-1] is e,
        "nth-child": lambda: _nth(arg or "", kin.index(e) + 1),
        "nth-last-child": lambda: _nth(arg or "", len(kin) - kin.index(e)),
        "nth-of-type": lambda: _nth(arg or "", same.index(e) + 1),
    }
    return places[name]()


def _attr(e: Element, name: str, op: str | None, want: str) -> bool:
    if name not in e.attrs:
        return False
    has = e.attrs[name]
    return {
        None: lambda: True,
        "=": lambda: has == want,
        "~=": lambda: want in has.split(),
        "|=": lambda: has == want or has.startswith(want + "-"),
        "^=": lambda: bool(want) and has.startswith(want),
        "$=": lambda: bool(want) and has.endswith(want),
        "*=": lambda: bool(want) and want in has,
    }[op]()


@lru_cache(maxsize=256)
def _chain(selector: str, relative: bool) -> list[tuple[str, list[re.Match]]]:
    """The selector as (combinator, tests), from left to right. A relative one starts with its combinator."""
    text = selector.rstrip() if relative else selector.strip()
    chain, at = [("", [])], 0
    while at < len(text):
        token = TOKEN.match(text, at)
        if not token or (token["pseudo"] or "not") not in PSEUDOS:
            raise Unknown(selector)
        if token["space"]:
            chain.append((token["space"].strip() or " ", []))
        else:
            chain[-1][1].append(token)
        at = token.end()
    if any(not tests for _, tests in chain[1:]):
        raise Unknown(selector)
    return chain


def _fits(e: Element, tests: list[re.Match]) -> bool:
    for t in tests:
        if t["tag"]:
            ok = t["tag"] in ("*", e.tag) or t["tag"].lower() == e.tag
        elif t["id"]:
            ok = e.attrs.get("id") == t["id"]
        elif t["class"]:
            ok = t["class"].replace("\\", "") in e.classes
        elif t["attr"]:
            want = next((v for v in (t["dq"], t["sq"], t["bare"]) if v is not None), "")
            ok = _attr(e, t["attr"], t["op"], want)
        else:
            ok = _pseudo(e, t["pseudo"], t["arg"])
        if not ok:
            return False
    return True


def _parts(selector: str) -> list[str]:
    parts, depth, last = [], 0, 0
    for i, char in enumerate(selector):
        depth += (char in "([") - (char in ")]")
        if char == "," and not depth:
            parts.append(selector[last:i])
            last = i + 1
    return [*parts, selector[last:]]


def matches(e: Element, selector: str, scope: Element | None = None) -> bool:
    return any(
        _ends_at(e, _chain(part, scope is not None), scope) for part in _parts(selector)
    )


def _ends_at(e: Element, chain: list, scope: Element | None) -> bool:
    link, tests = chain[-1]
    if not tests and len(chain) == 1:
        return e is scope
    if not _fits(e, tests):
        return False
    if len(chain) == 1:
        return True
    rest = chain[:-1]
    if link == ">":
        before = [e.parent] if e.parent else []
    elif link == " ":
        before = e.over()
    else:
        kin = e.parent.kids if e.parent else []
        before = kin[: kin.index(e)] if kin else []
        before = before[-1:] if link == "+" else before
    if not rest[0][1] and len(rest) == 1:
        return any(b is scope for b in before)
    return any(_ends_at(b, rest, scope) for b in before)


HAS_TEXT = re.compile(r""":(?:has-text|contains)\(\s*(["'])(.*?)\1\s*\)""", re.S)
AND = re.compile(r" & (?=text=|[#.\[]|[a-z]+[:.#\[])")
PSEUDO = re.compile(r"(:|[a-z-]+\()")
CONTROL = (
    "button",
    "a",
    "input",
    "select",
    "textarea",
    "summary",
    "label",
    "h1",
    "h2",
    "h3",
    "th",
)


@dataclass
class Found:
    box: Box
    text: str
    count: int
    clipped: bool
    row: Box | None = None


class Finder:
    def __init__(self, root: Element) -> None:
        self.root = root

    @staticmethod
    def by_text(root: Element, wanted: str) -> list[Element]:
        wanted = wanted.strip()
        if len(wanted) > 1 and wanted[0] == wanted[-1] and wanted[0] in "\"'":
            wanted = wanted[1:-1]
        text = tidy(wanted).lower()
        if not text:
            return []
        hits = [e for e in root.all if e.seen and e.says_or_named(text)]
        outer = {id(up) for e in hits for up in e.over()}
        inner = [e for e in hits if id(e) not in outer]
        exact = [e for e in inner if text in (e.says.lower(), e.name.lower())]
        return exact or inner

    def by_css(self, root: Element, css: str) -> list[Element]:
        first, *parts = HAS_TEXT.split(css)
        found = (
            [e for e in root.all if matches(e, first)] if first.strip() else root.all
        )
        for i in range(0, len(parts), 3):
            text, then = tidy(parts[i + 1]).lower(), parts[i + 2]
            found = [e for e in found if e.says_or_named(text)]
            if not i and not first.strip():
                outer = {id(up) for e in found for up in e.over()}
                found = [e for e in found if id(e) not in outer]
            if then.strip():
                found = [
                    k
                    for e in found
                    for k in (e, *(e.parent or e).all)
                    if self.after(k, then, e)
                ]
        found = list(dict.fromkeys(found))
        if found or len(parts) < 3 or first.strip() not in ("tr", "li"):
            return found
        return self.rows_with(root, parts[1])

    @staticmethod
    def after(e: Element, css: str, scope: Element) -> bool:
        if css[0] in " >+~":
            return e is not scope and matches(
                e, css if css.strip()[0] in ">+~" else f" {css.strip()}", scope
            )
        return e is scope and matches(e, css)

    def rows_with(self, root: Element, text: str) -> list[Element]:
        """A list built without tr or li: the part around the text that has siblings like itself."""

        def row(e: Element) -> Element | None:
            for up in (e, *e.over()):
                kin = up.parent.kids if up.parent else []
                alike = any(
                    k is not up and k.tag == up.tag and k.classes == up.classes
                    for k in kin
                )
                if alike and len(up.kids) > 1:
                    return up
            return None

        return list(dict.fromkeys(r for e in self.by_text(root, text) if (r := row(e))))

    def some(self, root: Element, part: str) -> list[Element]:
        if part.startswith("text="):
            return self.by_text(root, part[5:])
        return [e for e in self.by_css(root, part) if e.seen]

    def near(self, e: Element, part: str) -> list[Element]:
        """In it, or in the closest part around it that has one."""
        found = self.some(e, part)
        for up in e.over()[:4]:
            if found or up is self.root:
                break
            found = self.some(up, part)
        return found

    def one(self, spec: str) -> list[Element]:
        first, *rest = re.split(r"\s*>>\s*", spec)
        found = self.some(self.root, first)
        for part in rest:
            if nth := re.fullmatch(r"nth=(-?\d+)", part):
                at = int(nth[1])
                found = found[at:][:1]
            else:
                found = list(
                    dict.fromkeys(k for e in found for k in self.near(e, part))
                )
        free = [e for e in found if not e.covered]
        return free or found

    def field(self, e: Element) -> Element | None:
        """The field to type in, also when `e` is its label."""
        fields = "input, textarea, select, [contenteditable]"
        if matches(e, fields):
            return e
        if e.tag == "label" and (target := e.attrs.get("for")):
            return next((o for o in self.root.all if o.attrs.get("id") == target), None)
        return next(iter(self.near(e, fields)), None)

    def region(
        self, spec: str, labelled: bool, every: bool, typing: bool = False
    ) -> Found | None:
        """The longest start of `spec` that names something. The rest, after a colon, is the label."""
        cut = len(spec)
        while cut > 0:
            if not (labelled and PSEUDO.match(spec, cut + 1)):
                try:
                    parts = [self.one(part) for part in AND.split(spec[:cut])]
                    if typing:
                        parts = [list(filter(None, map(self.field, p))) for p in parts]
                except Unknown:
                    parts = [[]]
                if all(parts):
                    chosen = [e for p in parts for e in (p if every else p[:1])]
                    box = chosen[0].box
                    for e in chosen[1:]:
                        box = box.around(e.box)
                    count = sum(map(len, parts))
                    clipped = any(e.clipped for e in chosen)
                    line = next(
                        (
                            up.box
                            for up in (chosen[0], *chosen[0].over())
                            if up.tag in ("tr", "li")
                            or up.attrs.get("role") in ("row", "listitem")
                        ),
                        None,
                    )
                    line = line if line and line.h <= 120 else None
                    return Found(box, spec[cut + 1 :], count, clipped, line)
            cut = spec.rfind(":", 0, cut) if labelled else 0
        return None

    def dialog(self) -> Element | None:
        kinds = '[role=dialog], [role=alertdialog], dialog[open], [aria-modal="true"]'
        # a browser draws the last one on top
        return next(
            (
                e
                for e in reversed(self.root.all)
                if e.seen and not e.covered and matches(e, kinds)
            ),
            None,
        )

    def offers(self, spec: str) -> list[str]:
        """What a person sees, the closest to the wanted text first."""
        wanted = re.sub(r"^.*(text=|has-text\()[\"']?", "", spec).lower().split(":")[0]
        shown = [e for e in self.root.all if e.seen and not e.covered]

        def texts(some: list[Element]) -> list[str]:
            return [
                t
                for t in dict.fromkeys(e.says or e.name for e in some)
                if t and len(t) <= 40
            ]

        def close(offer: str) -> float:
            alike = difflib.SequenceMatcher(None, wanted, offer.lower()).ratio()
            same = set(re.findall(r"\w{2,}", wanted)) & set(
                re.findall(r"\w{2,}", offer.lower())
            )
            return alike + 0.3 * len(same)

        controls = [e for e in shown if e.tag in CONTROL or "role" in e.attrs]
        every = texts([e for e in shown if not e.kids or e in controls])[:1500]
        best = [o for o in sorted(every, key=close, reverse=True) if close(o) > 0.5]
        return list(dict.fromkeys(best[:OFFERED] + texts(controls)))[:OFFERED]
