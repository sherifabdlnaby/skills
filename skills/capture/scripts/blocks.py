"""Interactive HTML blocks: each file opens on its own, and joins with others by `cat`."""

import html
import io
import json
import time
from base64 import b64encode
from pathlib import Path

from PIL import Image

import changes
import clips
from draw import Box, Color
from output import Fail, kb, tell, warn, writing
from page import Page, covered, level, open_page, read, same_size, secrets, where
from place import Busy, pin_at
from recording import Span
from stage import (
    INK,
    PALE,
    WHITE,
    View,
    look_of,
    must_look,
    paint_backdrop,
    read_mark,
    shared_ground,
)
from video import POINTER, aimed, check_steps, result_of

HERE = Path(__file__).resolve().parent
TILES = {"tint": 15, "dots": 15, "grid": 100}
CARDS = {
    False: ("#f6f6f7", "#5b6068", "#d5d8de"),
    True: ("#26292e", "#adb3bd", "#484c55"),
}
FONTS = {
    "sans": 'Inter, system-ui, "Segoe UI", sans-serif',
    "mono": '"IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace',
}
AREAS_LISTED = 6
# https://github.com/orgs/community/discussions/214960: no limit is documented, 3 MB is accepted and 6 MB can fail
SAFE_KB = 3000
FRAMES_KB = 2000
# The tab for a pull request artifact runs these attributes, and no <script>.
USED = "this.classList.add('used');"
SLIDE = "const s=this.form.style;s.setProperty('--split',this.value+'%');s.setProperty('--mix',this.value/100);this.form.querySelectorAll('.range').forEach(r=>r.value=this.value)"
TURN = "const f=this.form,r=[...f.pick],i=r.findIndex(o=>o.checked)+ +this.dataset.by;if(r[i]){r[i].checked=true;f.oninput()}"
TURNED = f"{USED}const r=[...this.pick],i=r.findIndex(o=>o.checked),[b,n]=this.querySelectorAll('.bar button');b.setAttribute('aria-disabled',i==0);n.setAttribute('aria-disabled',i==r.length-1);this.querySelector('output').value=i+1+' of '+r.length"
PIN = "const n=this.form.pick,o=n[this.textContent];(o.checked?n[0]:o).checked=true"
STOP = "clearInterval(f.timer);f.timer=0;f.querySelector('.play').textContent='Play';"
SEEK = f"const f=this.form;{STOP}f.scrub.value=+f.scrub.value+ +this.dataset.by;f.oninput()"
PLAY = (
    f"const f=this.form,a=f.scrub;if(f.timer){{{STOP}return}}if(a.value==a.max)a.value=0;const v=+a.value,t=performance.now();this.textContent='Pause';"
    f"f.timer=setInterval(()=>{{a.value=v+Math.floor((performance.now()-t)*f.dataset.fps/1000);f.oninput();if(a.value==a.max){{{STOP}}}}},1000/f.dataset.fps)"
)
SHOW = (
    f"{USED}const f=this,a=f.scrub,n=JSON.parse(f.dataset.order)[a.value],t=(a.value/f.dataset.fps).toFixed(2)+' s';if(event){{{STOP}}}"
    "f.querySelectorAll('.layer').forEach((e,i)=>e.classList.toggle('on',i<=n));f.querySelector('.clock').textContent=t;a.setAttribute('aria-valuetext',t)"
)
START = "this.form.querySelector('.play').click()"
RATES = (60, 30, 20, 10, 5)
FRAME_WIDEST = 1280
PLAYER_TALLEST = 720


def webp(image: Image.Image, **how) -> bytes:
    out = io.BytesIO()
    image.save(out, "WEBP", **(how or {"lossless": True, "method": 4}))
    return out.getvalue()


def uri(data: bytes) -> str:
    return f"data:image/webp;base64,{b64encode(data).decode()}"


def css(tone: Color) -> str:
    return "#" + "".join(f"{v:02x}" for v in tone[:3])


def on(tone: Color) -> Color:
    """The text color that reads best on `tone`."""

    def light(c: Color) -> float:
        r, g, b = (((v / 255 + 0.055) / 1.055) ** 2.4 for v in c[:3])
        return 0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05

    return WHITE if light(WHITE) / light(tone) >= light(tone) / light(INK) else INK


def marked(args, page: Page) -> str:
    accent = look_of(args.style, page, args.accent).accent
    return f"--mark:{css(accent)};--on-mark:{css(on(accent))}"


def backdrop(args, page: Page) -> str:
    name = look_of(args.style, page, backdrop=args.backdrop).backdrop
    ground = shared_ground(args, page)
    if tile := TILES.get(name):
        image = paint_backdrop(name, ground, tile, tile, 2)
        return f"url({uri(webp(image))}) 0 0/{tile}px"
    image = paint_backdrop(name, ground, 900, 600, 0.25)
    return f"url({uri(webp(image, quality=90))}) center/cover"


def hint(text: str) -> str:
    return f'<span class="hint"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{POINTER}"/></svg>{text}</span>'


def block(args, page: Page, kind: str, bar: str, stage: str, below="", **attrs) -> str:
    look = look_of(args.style, page, args.accent)
    card, muted, canvas = CARDS[page.dark]
    text = css(PALE if page.dark else INK)
    names = {
        "accent": css(look.accent),
        "on-accent": css(on(look.accent)),
        "card": card,
        "text": text,
        "muted": muted,
        "canvas": canvas,
        "line": f"{text}1f",
        "font": FONTS[look.font],
        "corner": f"{min(look.radius(16), 99):.0f}px",
    }
    theme = ";".join(f"--capture-{name}:{value}" for name, value in names.items())
    head = f"<h2>{html.escape(args.title)}</h2>" if args.title else ""
    head += f"<p>{html.escape(args.caption)}</p>" if args.caption else ""
    top = f"<div>{head}</div>" if head else ""
    top += f'<div class="bar">{bar}</div>' if bar else ""
    attrs = {"onclick": USED, "oninput": USED, **attrs}
    more = "".join(f' {k}="{html.escape(v)}"' for k, v in attrs.items())
    picks = "\n".join(
        f".capture:has([name=pick][value='{i}']:checked) [data-pick='{i}'] {{ display: block; }}"
        for i in range(stage.count("data-pick="))
    )
    return (
        '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(args.title or kind)}</title>\n"
        f"<style>\n:root {{ {theme} }}\n{(HERE / 'blocks.css').read_text(encoding='utf-8')}{picks}\n</style>\n"
        f'<form class="capture" aria-label="{html.escape(args.title or kind)}" autocomplete="off" onsubmit="return false" style="{html.escape(theme)};background:{backdrop(args, page)}"{more}>\n'
        f'<div class="card">{top}\n<div class="stage">{stage}</div>{below}</div>\n</form>\n'
    )


def choice(name: str, legend: str, options: list[tuple[str, str]]) -> str:
    radios = "".join(
        f'<label><input type="radio" name="{name}" value="{value}"{" checked" if not i else ""}>{html.escape(text)}</label>'
        for i, (value, text) in enumerate(options)
    )
    return f'<fieldset aria-label="{legend}">{radios}</fieldset>'


def listing(kind: str, texts: list[str], first: str | None = None) -> str:
    rows = [("none", "", first)] if first else []
    rows += [(str(i), f"<b>{i + 1}</b>", text) for i, text in enumerate(texts)]
    items = "".join(
        f'<li><label><input type="radio" name="pick" value="{value}"{" checked" if not i else ""}>{number}<span>{html.escape(text)}</span></label></li>'
        for i, (value, number, text) in enumerate(rows)
    )
    return f'<ol class="{kind}">{items}</ol>'


def picture(page: Page, alt: str) -> str:
    wide, tall = page.image.size
    return f'<img src="{uri(webp(page.image))}" width="{wide}" height="{tall}" alt="{html.escape(alt)}">'


def placed(region: Box, page: Page) -> str:
    wide, tall = page.size
    x, y = max(region.x, 0), max(region.y, 0)
    right, bottom = min(region.right, wide), min(region.bottom, tall)
    return f"left:{x / wide:.3%};top:{y / tall:.3%};width:{(right - x) / wide:.3%};height:{(bottom - y) / tall:.3%}"


def shot(
    args,
    page: Page,
    inside: str,
    over="",
    pick: int | None = None,
    above="",
    tag="div",
    most=1e6,
) -> str:
    picked = "" if pick is None else f' data-pick="{pick}"'
    return f'<{tag} class="shot"{picked} style="--wide:{min(page.size[0], most):.0f}px;{marked(args, page)}">{above}<div class="view">{inside}</div>{over}</{tag}>'


def named(given: list[str] | None, count: int, flag: str, what: str) -> list[str]:
    if count > 1 and not given:
        raise Fail(
            f"{count} {what} need their names, in the same order: {flag} 'Light,Dark'."
        )
    names = given or [""]
    if len(names) != count:
        raise Fail(
            f"{flag} has {len(names)} names for {count} {what}. Give one for each, with a comma between them."
        )
    return names


def html_out(args) -> None:
    must_look(args)
    if args.out.suffix != ".html":
        raise Fail(f"{args.out.name}: write a .html file.")


def opened(args, sources: list[str]) -> list[Page]:
    pages = [open_page(path, args.scale, args.address, args.sheet) for path in sources]
    for page in pages:
        page.strict = False
    return pages


def redact(args, pages: list[Page]) -> None:
    for spec in args.redact:
        if not any(secrets(page, [spec]) for page in pages):
            pages[0].region(spec)
    for page in pages:
        page.redact(secrets(page, args.redact))


def written(args, text: str, what: str, since: float, pages: list[Page]) -> None:
    with writing(args.out) as tmp:
        tmp.write_text(text, encoding="utf-8")
    size = kb(args.out)
    print(
        f"{args.out}  {args.style}, {what}  {size:.0f} KB  {time.perf_counter() - since:.1f} s"
    )
    if size > SAFE_KB:
        warn(
            f"{args.out.name} is over {SAFE_KB} KB, and GitHub can refuse a pull request artifact of that size. Show less in it, or make two."
        )
    tell([text for page in pages for text in page.notes])


def compare(args) -> None:
    since = time.perf_counter()
    html_out(args)
    if len(args.images) % 2:
        raise Fail(
            f"{len(args.images)} screenshots make no pairs. Give each before with its after: old.png new.png."
        )
    count = len(args.images) // 2
    names = named(args.states, count, "--states", "pairs")
    pages = opened(args, args.images)
    redact(args, pages)
    kept, views, areas = [], [], []
    for name, before, after in zip(names, pages[::2], pages[1::2]):
        level(before, after)
        same_size(before, after)
        at = after.region(args.at)[0] if args.at else None
        found = changes.areas(before, after)
        if at:
            found = [area for area in found if area.meets(at)]
            box = [round(v * after.scale) for v in (at.x, at.y, at.right, at.bottom)]
            for page in (before, after):
                page.image = page.image.crop(box)
        mask = changes.apart(before.image, after.image)
        share = 1 - mask.histogram()[0] / (mask.width * mask.height)
        if not share:
            print(
                f"Before and after are identical{f' in {name}' if name else ''}: every pixel matches ({mask.width}x{mask.height}). {'It is left out of the page' if count > 1 else 'No page is written'}. For a change with no visible effect, this line is the proof."
            )
            continue
        labels = f'<div class="names"><span>{html.escape(args.before_label)}</span>{hint("Drag to compare")}<span>{html.escape(args.after_label)}</span></div>'
        note = f'<p class="note">Black is identical. Any color is a changed pixel: {share:.1%} of them.</p>'
        inside = f'<div class="pair">{picture(before, args.before_label)}<div class="after">{picture(after, args.after_label)}</div></div>'
        inside += f'<input class="range" type="range" min="0" max="100" step="0.1" value="50" aria-label="Move between before and after" oninput="{SLIDE}"><div class="handle"></div>'
        views.append(
            shot(
                args,
                after,
                inside,
                pick=len(kept) if count > 1 else None,
                above=labels + note,
            )
        )
        kept.append((name, after))
        listed = (
            "  ".join(where(a) for a in found[:AREAS_LISTED]) or "too faint to list"
        )
        more = len(found) - AREAS_LISTED
        areas.append(
            f"{f'{name}: ' if name else ''}{share:.1%} changed. Areas (X,Y,W,H): {listed}"
            + (f"  and {more} more" if more > 0 else "")
        )
    if not kept:
        return
    picks = [(str(i), name) for i, (name, _) in enumerate(kept)]
    bar = choice("pick", "State", picks) if count > 1 else ""
    bar += choice(
        "mode",
        "View",
        [
            ("slide", "Slider"),
            ("side", "Side by side"),
            ("fade", "Fade"),
            ("diff", "Difference"),
        ],
    )
    bar += choice("size", "Size", [("fit", "Fit"), ("full", "Actual size")])
    text = block(args, kept[0][1], "Before and after", bar, "".join(views))
    written(
        args,
        text,
        f"{len(kept)} pair{'s' if len(kept) > 1 else ''}, lossless",
        since,
        pages,
    )
    print("\n".join(areas))


def states(args) -> None:
    since = time.perf_counter()
    html_out(args)
    names = named(args.names, len(args.images), "--names", "screenshots")
    if len(names) < 2:
        raise Fail("Give two or more screenshots. For one, use `shot`.")
    pages = opened(args, args.images)
    redact(args, pages)
    views = []
    for i, (name, page) in enumerate(zip(names, pages)):
        page.cut([], args.full)
        title = f"<figcaption>{html.escape(name)}</figcaption>"
        views.append(
            shot(args, page, picture(page, name), pick=i, above=title, tag="figure")
        )
    bar = choice(
        "pick", "State", [*((str(i), n) for i, n in enumerate(names)), ("all", "All")]
    )
    bar += hint("Pick a state")
    text = block(args, pages[0], "States", bar, "".join(views))
    written(args, text, f"{len(pages)} states", since, pages)


def steps(args) -> None:
    since = time.perf_counter()
    html_out(args)
    check_steps("steps", args.images, args.do)
    pages = opened(args, args.images)
    for page in pages:
        page.cut([])
    aims = [aimed(page, line) for page, line in zip(pages, args.do)]
    texts = [text or line.partition(":")[0] for (_, _, text), line in zip(aims, args.do)]  # fmt: skip
    end = None
    if args.result:
        end, text = result_of(pages[-1], args.result)
        texts.append(text)
    else:
        texts.append("Result")
    redact(args, pages)
    first = "Click the ring to go on" if aims[0][1] else "Press Next to go on"
    views, said = [], []
    for i, (page, text) in enumerate(zip(pages, texts)):
        region = end if i == len(aims) else aims[i][1]
        ring = ""
        if region:
            spot = placed(region.grown(4), page)
            said.append(f"{i + 1}. '{text}' at {where(region)}")
            ring = (
                f'<div class="target" style="{spot}"></div>'
                if i == len(aims)
                else f'<button type="button" class="target" style="{spot}" aria-label="{html.escape(text)}" data-by="1" onclick="{TURN}"></button>'
            )
        views.append(shot(args, page, picture(page, text), over=ring, pick=i))
    bar = (
        f'<button type="button" aria-disabled="true" data-by="-1" onclick="{TURN}">Back</button>'
        f'<button type="button" aria-disabled="false" data-by="1" onclick="{TURN}">Next</button>'
        f"<output>1 of {len(pages)}</output>{hint(first)}"
    )
    text = block(args, pages[0], "Steps", bar, "".join(views), listing("steps", texts), oninput=TURNED)  # fmt: skip
    written(args, text, f"{len(args.do)} steps", since, pages)
    print("\n".join(said))


def hotspots(args) -> None:
    since = time.perf_counter()
    html_out(args)
    if not args.point:
        raise Fail("Give one --point REGION:TEXT for each note.")
    [page] = opened(args, [args.image])
    marks = [read_mark(page, "point", spec) for spec in args.point]
    redact(args, [page])
    page.cut([m.region for m in marks], args.full)
    wide, tall = page.size
    view = View(page, 0, 0, wide, tall, 1, Box(0, 0, wide, tall))
    busy, used, targets = Busy(wide, tall, [view]), [], [m.region for m in marks]
    lit = pins = ""
    for i, mark in enumerate(marks):
        spot = pin_at(mark.region, busy, used, targets, view.inside)
        used.append(spot.box)
        x, y = (
            min(max(spot.end[0], 10), wide - 10),
            min(max(spot.end[1], 10), tall - 10),
        )
        lit += f'<div class="lit" data-pick="{i}" style="{placed(mark.region.grown(4), page)}"></div>'
        pins += f'<button type="button" class="pin" tabindex="-1" aria-hidden="true" style="left:{x / wide:.3%};top:{y / tall:.3%}" onclick="{PIN}">{i + 1}</button>'
    stage = shot(args, page, picture(page, args.title or "Screenshot") + lit, over=pins)
    notes = listing("notes", [m.text for m in marks], first="Whole screen")
    text = block(args, page, "Notes on a screen", hint("Click a number"), stage, notes)
    written(args, text, f"{len(marks)} notes", since, [page])
    print("\n".join(f"{i}. '{m.text}' at {where(m.region)}" for i, m in enumerate(marks, 1)))  # fmt: skip


def layers(
    args, part: Span, fps: int, size: tuple[int, int], hidden: list[Box], scale: float
) -> tuple[list[tuple[Box, bytes]], list[int]] | None:
    """The parts of the picture that change, and how many of them each frame shows. None when they are too large."""
    made, shown, order, weight = [], None, [], 0
    begin, end = round(part.begin * fps), round(part.end * fps)
    for i, data in enumerate(clips.raw(args.recording, fps, size, "rgb24")):
        if i >= end:
            break
        if i < begin:
            continue
        frame = Image.frombytes("RGB", size, data)
        covered(frame, hidden, scale)
        box = (0, 0, *size)
        if shown:
            box = changes.apart(frame, shown).point(clips.STIRRED).getbbox()
        if box:
            piece = frame.crop(box)
            shown = shown or frame.copy()
            shown.paste(piece, box[:2])
            x, y, right, bottom = box
            data = webp(piece, quality=82, method=4)
            made.append((Box(x, y, right - x, bottom - y), data))
            weight += len(data)
            if weight > FRAMES_KB * 1024:
                return None
        order.append(len(made) - 1)
    return made, order


def player(args) -> None:
    since = time.perf_counter()
    html_out(args)
    seconds, told = clips.facts(args.recording)
    part = Span.part(args.part, seconds)
    wide, tall = clips.size(told)
    shrink = min(1, FRAME_WIDEST / wide)
    size = (round(wide * shrink / 2) * 2, round(tall * shrink / 2) * 2)
    [first] = clips.stills(args.recording, [part.begin], size)
    page = read(str(args.recording), first, args.scale, args.address)
    page.sheet, page.strict = args.sheet, False
    hidden = [page.region(spec)[0] for spec in args.redact]
    page.redact(hidden)
    for fps in RATES:
        if found := layers(args, part, fps, size, hidden, page.scale):
            break
    else:
        raise Fail(
            f"{args.recording} moves too much to fit in a page. Give fewer seconds: --part 1-4."
        )
    made, order = found
    images = "".join(
        f'<img class="layer{"" if i else " on"}" src="{uri(data)}" alt="" style="left:{b.x / size[0]:.4%};top:{b.y / size[1]:.4%};width:{b.w / size[0]:.4%}">'
        for i, (b, data) in enumerate(made)
    )
    name = html.escape(args.title or "Clip")
    start = f'<button type="button" class="start" tabindex="-1" aria-hidden="true" onclick="{START}"><svg viewBox="0 0 24 24"><path d="M4 2 22 12 4 22Z"/></svg></button>'
    stage = shot(args, page, f'<div role="img" aria-label="{name}" style="aspect-ratio:{size[0]}/{size[1]}">{images}</div>', over=start, most=PLAYER_TALLEST * size[0] / size[1])  # fmt: skip
    bar = (
        f'<button type="button" class="play" onclick="{PLAY}">Play</button>'
        f'<button type="button" data-by="-1" onclick="{SEEK}">&minus;1 frame</button>'
        f'<button type="button" data-by="1" onclick="{SEEK}">+1 frame</button>'
        f'<input class="scrub" name="scrub" type="range" min="0" max="{len(order) - 1}" value="0" aria-label="Moment" aria-valuetext="0.00 s">'
        f'<span class="clock">0.00 s</span>'
    )
    text = block(args, page, "Clip", bar, stage, oninput=SHOW, **{"data-order": json.dumps(order), "data-fps": str(fps)})  # fmt: skip
    written(
        args, text, f"{len(order) / fps:.1f} s, {fps} frames a second", since, [page]
    )
    if fps < RATES[0]:
        print(f"note: {RATES[0]} frames a second did not fit. A shorter --part START-END shows more of them.")  # fmt: skip
