# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the profile images in assets/. Edit the text or drawings here, then run:

    uv run scripts/build.py

Images come in a dark and a light version; README.md picks one by the visitor's theme.
Each SVG carries its own trimmed copy of Inter, because GitHub blocks images from
loading fonts. Colors match bilalirfanportfolio.online.
"""
import base64
import io
import random
import re
import urllib.request
from datetime import date
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT_URL = "https://cdn.jsdelivr.net/npm/@fontsource/inter@5/files/inter-latin-{}-normal.woff2"

CARD, SURFACE, LINE, DIM = "#121212", "#1c1c1c", "#3a3a3a", "#2e2e2e"
TEXT, MUTED = "#e8e8e8", "#9a9a9a"
ACCENT, RED, GREEN = "#6b8cff", "#ef4444", "#22c55e"

# What changes between the two versions of the banner and the card captions.
THEMES = {
    "dark": {"card": CARD, "strip": "#0a0a0a", "border": DIM, "text": TEXT, "muted": MUTED,
             "waiting": "#4a4a4a", "good": ACCENT, "bad": RED, "gate": TEXT, "far": "#555"},
    "light": {"card": "#f6f8fa", "strip": "#f6f8fa", "border": "#d1d9e0", "text": "#1a1a1a", "muted": "#59636e",
              "waiting": "#b4bcc6", "good": "#2d5bff", "bad": "#e5383b", "gate": "#1a1a1a", "far": "#999"},
}

fonts = {w: urllib.request.urlopen(FONT_URL.format(w)).read() for w in (500, 600)}


def font_face(weight: int, chars: str) -> str:
    """Inter at one weight, cut down to the characters an image uses."""
    font = TTFont(io.BytesIO(fonts[weight]), recalcTimestamp=False)
    options = subset.Options(flavor="woff2", layout_features=["kern", "calt", "ccmp"])
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=chars)
    subsetter.subset(font)
    font.flavor = "woff2"
    buffer = io.BytesIO()
    font.save(buffer)
    data = base64.b64encode(buffer.getvalue()).decode()
    return f"@font-face{{font-family:Inter;font-weight:{weight};src:url(data:font/woff2;base64,{data})}}"


def text(x, y, value, size=38, fill=TEXT, weight=500, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{value}</text>')


def box(x, y, w, h, r=20, fill=SURFACE, stroke=LINE, width=2):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')


def check(x, y, s, color, cls=""):
    return (f'<path class="{cls}" d="M{x} {y}l{s * .35} {s * .35}l{s * .65} {-s * .75}" fill="none" stroke="{color}" '
            f'stroke-width="{s * .17}" stroke-linecap="round" stroke-linejoin="round"/>')


def embed(filename: str) -> str:
    """A picture from scripts/ as a data URI, because an SVG image can't load other files."""
    return "data:image/webp;base64," + base64.b64encode((Path(__file__).parent / filename).read_bytes()).decode()


def save(name: str, w: int, h: int, label: str, body: str, css: str = "", fonts_used=tuple(fonts)):
    chars = "".join(sorted(set(body)))
    faces = "".join(font_face(weight, chars) for weight in fonts_used)
    # Without the animations every drawing rests in its finished state. The looping ones
    # start 2.6s in, so the first thing anyone sees is also the finished drawing.
    motion = f"@media (prefers-reduced-motion:no-preference){{{css}}}"
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f"<style>{faces}text{{font-family:Inter,system-ui,sans-serif}}{motion}</style>{body}</svg>\n")
    print(f"{name}.svg")


def hero(theme: str):
    """Dots stream through a gate: sound ones come out blue, bad ones turn red and stop."""
    t = THEMES[theme]
    step, cols, rows, gate = 30, 20, 11, 935
    period = step * cols
    rng = random.Random(4)
    good, bad = "", ""
    for row in range(rows):
        for col in range(cols):
            is_bad = rng.random() < .13
            for copy in range(2):
                dot = f'<circle cx="{645 + (col + copy * cols - cols) * step}" cy="{30 + row * step}" r="7"/>'
                if is_bad:
                    bad += dot
                else:
                    good += dot
    body = f"""<defs>
<clipPath id="card"><rect width="1200" height="360" rx="24"/></clipPath>
<clipPath id="before"><rect x="600" width="{gate - 600}" height="360"/></clipPath>
<clipPath id="after"><rect x="{gate}" width="400" height="360"/></clipPath>
<clipPath id="near"><rect x="{gate - 95}" width="95" height="360"/></clipPath>
<linearGradient id="fade"><stop offset="0" stop-color="#000"/><stop offset=".35" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="{t["far"]}"/></linearGradient>
<mask id="edges"><rect x="700" width="500" height="360" fill="url(#fade)"/></mask>
<g id="good">{good}</g><g id="bad">{bad}</g></defs>
<g clip-path="url(#card)"><rect width="1200" height="360" fill="{t["card"]}"/>
<g mask="url(#edges)">
<g clip-path="url(#before)" fill="{t["waiting"]}"><g class="flow"><use href="#good"/><use href="#bad"/></g></g>
<g clip-path="url(#near)" fill="{t["bad"]}"><g class="flow"><use href="#bad"/></g></g>
<g clip-path="url(#after)" fill="{t["good"]}"><g class="flow"><use href="#good"/></g></g>
</g>
<rect x="{gate - 2}" width="4" height="360" fill="{t["gate"]}"/></g>
<rect x="1" y="1" width="1198" height="358" rx="23" fill="none" stroke="{t["border"]}" stroke-width="2"/>"""
    body += text(60, 118, "Bilal Irfan", 68, t["text"], weight=600, extra='letter-spacing="-2"')
    body += text(62, 162, "Applied AI &amp; Software Engineer", 27, t["muted"])
    body += text(62, 258, "I build AI features, and the", 35, t["text"], extra='letter-spacing="-.5"')
    body += text(62, 304, "backend code that checks their work.", 35, t["text"], extra='letter-spacing="-.5"')
    save(f"hero-{theme}", 1200, 360, "Bilal Irfan, Applied AI and Software Engineer", body,
         f".flow{{animation:flow 28s linear infinite}}@keyframes flow{{to{{transform:translateX({period}px)}}}}")


def tile(name, title, line, art, side, css=""):
    """A project card: a 1200x630 drawing with its name and one line underneath.

    The drawing is the same on both themes and only the caption changes. Cards sit in
    pairs, so each leaves a gap only on its inner edge and below."""
    x = 0 if side == "left" else 16
    for theme, t in THEMES.items():
        body = f"""<defs><clipPath id="card"><rect x="{x}" width="1184" height="830" rx="32"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="1200" height="830" fill="{CARD}"/>{art}
<rect y="630" width="1200" height="200" fill="{t["strip"]}"/></g>
<rect x="{x + 1.5}" y="1.5" width="1181" height="827" rx="31" fill="none" stroke="{t["border"]}" stroke-width="3"/>"""
        body += text(x + 52, 718, title, 54, t["text"], 600, extra='letter-spacing="-1"')
        body += text(x + 52, 780, line, 38, t["muted"])
        save(f"{name}-{theme}", 1200, 846, f"{title}: {line.replace('&', 'and')}", body, css)


def rag_bench():
    """The opening of the results page, without its menu."""
    art = f'<rect width="1200" height="630" fill="#C93219"/><image x="83" y="44" width="1018" height="542" href="{embed("rbac-rag-bench-opening.webp")}"/>'
    tile("rbac-rag-bench", "RBAC RAG Bench", "7 ways to search, 4 ways to keep secrets", art, "left")


def hex_android():
    """The floating mic bar, mid-sentence."""
    heights = [30, 58, 96, 70, 124, 150, 88, 132, 64, 104, 142, 78, 48, 90, 34]
    bars = "".join(
        f'<rect class="bar" style="animation-delay:{-i * .37:.2f}s" x="{400 + i * 28}" y="{455 - h * .38}" width="11" '
        f'height="{h * .76}" rx="5.5" fill="{ACCENT}"/>' for i, h in enumerate(heights))
    art = (text(600, 190, "Friday tak deployment", 62, anchor="middle") + text(588, 270, "ho jaani chahiye", 62, anchor="middle")
           + f'<rect class="caret" x="840" y="216" width="6" height="68" rx="3" fill="{ACCENT}"/>'
           + box(210, 370, 780, 170, 85, width=3)
           + f'<circle cx="298" cy="455" r="58" fill="{LINE}"/><path d="M278 435l40 40m0-40l-40 40" stroke="{TEXT}" stroke-width="8" stroke-linecap="round"/>'
           + bars + f'<circle cx="902" cy="455" r="58" fill="{TEXT}"/>' + check(878, 460, 50, CARD))
    tile("hex-android", "Hex for Android", "Offline dictation in Roman Urdu and English", art, "right",
         ".bar{transform-box:fill-box;transform-origin:center;animation:bar 1.3s ease-in-out infinite alternate}"
         "@keyframes bar{from{transform:scaleY(.35)}to{transform:scaleY(1.1)}}"
         ".caret{animation:caret 1.1s steps(1) infinite}@keyframes caret{50%{opacity:0}}")


def sketchnote():
    """The social preview from get.sketchnote.workers.dev."""
    art = f'<rect width="1200" height="630" fill="#FEC919"/><image y="19" width="1184" height="592" href="{embed("sketchnote-preview.webp")}"/>'
    tile("sketchnote", "Sketchnote", "Talk and draw to brief a coding agent", art, "left")


def askmydoc():
    """Two numbers traced from a filing into an answer that has been checked."""
    def figure(x, value, year):
        return (text(x, 135, year, 34, MUTED, anchor="end")
                + f'<rect x="{x - 200}" y="170" width="222" height="80" rx="12" fill="{ACCENT}" opacity=".24"/>'
                + text(x, 226, value, 48, weight=600, anchor="end"))

    art = (box(110, -30, 980, 340, 24) + text(170, 226, "Net sales", 46) + figure(740, "177,866", "2017") + figure(1020, "135,987", "2016")
           + f'<path class="trace" d="M651 250v65q0 30 30 30h219q30 0 30-30v-65M790 345v65" fill="none" stroke="{ACCENT}" stroke-width="4"/>'
           + box(330, 410, 540, 150, stroke=ACCENT, width=4) + text(385, 508, "+30.8%", 72, weight=600) + check(740, 492, 68, GREEN, "tick"))
    tile("askmydoc", "AskMyDoc", "Answers from a 10-K, with every number checked", art, "right",
         ".trace{animation:trace 7s ease -2.6s infinite}@keyframes trace{0%,5%{opacity:0}18%,94%{opacity:1}to{opacity:0}}"
         ".tick{animation:tick 7s ease -2.6s infinite}@keyframes tick{0%,24%{opacity:0}30%,94%{opacity:1}to{opacity:0}}")


def contribution_levels(user: str) -> dict[tuple[int, int], int]:
    """The last year of public contributions as {(week, weekday): 0 to 4}, with weeks starting on Sunday.

    Levels split the active days into four equal groups. GitHub's own levels are set by the
    single busiest day, which leaves almost every other day looking the same."""
    page = urllib.request.urlopen(f"https://github.com/users/{user}/contributions").read().decode()
    dates = {re.search(r'id="([^"]+)"', cell)[1]: date.fromisoformat(re.search(r'data-date="([^"]+)"', cell)[1])
             for cell in re.findall(r"<td[^>]*data-date[^>]*>", page)}
    counts = {dates[day]: 0 if n == "No" else int(n.replace(",", ""))
              for day, n in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', page)}
    if len(counts) < 365:
        raise SystemExit(f"Read only {len(counts)} days of contributions; GitHub's page may have changed.")
    first = min(counts)
    active = sorted(n for n in counts.values() if n)
    offset = first.isoweekday() % 7
    return {divmod((day - first).days + offset, 7): 1 + 4 * active.index(n) // len(active) if n else 0
            for day, n in counts.items()}


def sea(theme: str, levels: dict[tuple[int, int], int]):
    """Karachi's sea on a grid of dots, like an LED sign. The water is the contribution chart.

    Each day is a square of four dots, laid out like GitHub's chart, and a swell rolls across them.

    Night with a moon on the dark theme, day with a sun and clouds on the light one."""
    night = theme == "dark"
    c = {"bg": CARD, "grid": "#1b1b1b", "glow": "#34343a", "disc": "#f3ead7", "drift": "#28325c", "water": ["#1b2140", "#3d53a6", "#4d69c9", "#7b99ff", "#c6d2ff"],
         "sail": TEXT, "seam": "#bdbdbd", "wood": "#a8643a", "trim": "#e0a15f", "border": DIM} if night else {
         "bg": "#e6f2fd", "grid": "#d3e5f6", "glow": "#fbd38a", "disc": "#f9a826", "drift": "#b0d0f6", "water": ["#c9e0f9", "#85b1f3", "#5c93ee", "#2d63e2", "#1a3fa8"],
         "sail": "#e2553d", "seam": "#bf3f2a", "wood": "#7a4526", "trim": "#b87840", "border": "#c5d9ec"}
    step, w, h, horizon = 10, 1200, 390, 25
    rng = random.Random(11)

    def dots(cells, color, size=7.0, cls="", extra=""):
        # A zero-length line with round ends is a dot, and far shorter to write than a <circle>.
        d = "".join(f"M{x * step + 5} {y * step + 5}h0" for x, y in cells)
        return f'<path class="{cls}" d="{d}" stroke="{color}" stroke-width="{size}" stroke-linecap="round" {extra}/>'

    sky = [(x, y) for y in range(horizon) for x in range(w // step)]
    mx, my, radius = 92, 10, 6.6
    moon = [(x, y) for x, y in sky if (x - mx) ** 2 + (y - my) ** 2 <= radius ** 2]
    craters = [(x, y) for x, y in moon if (x - 90) ** 2 + (y - 8) ** 2 <= 2.5 or (x - 94) ** 2 + (y - 12) ** 2 <= 4.5 or (x, y) == (95, 7)]
    glow = [(x, y) for x, y in sky if radius ** 2 < (x - mx) ** 2 + (y - my) ** 2 <= 11.5 ** 2 and (x + y) % 2 == 0]
    open_sky = [(x, y) for x, y in sky if y < horizon - 3 and (x - mx) ** 2 + (y - my) ** 2 > 14 ** 2]
    stars = rng.sample(open_sky, 66)

    body = dots(sky, c["grid"], 3) + dots(glow, c["glow"], 4.5)
    if night:
        body += "".join(dots(stars[i::3], MUTED, 4.5, "star", f'style="animation-delay:-{i * 1.7}s"') for i in range(3))
        body += dots([dot for dot in moon if dot not in craters], c["disc"]) + dots(craters, "#b9ae98", 5.5)
    else:
        # Each cloud is a few round puffs on a flat base: (left, right, base row), then the puffs.
        clouds = []
        for left, right, base, puffs in [(7, 22, 10, [(11, 8, 2), (15, 6, 3), (19, 8, 2)]),
                                         (52, 64, 7, [(55, 5, 2), (59, 4, 2.6), (62, 5, 1.5)]),
                                         (105, 118, 16, [(109, 14, 2), (112, 13, 2.6), (116, 14, 1.5)])]:
            clouds += [(x, y) for x, y in sky if y <= base and (
                (left + (y == base - 1) <= x <= right - (y == base - 1) and y >= base - 1)
                or any((x - px) ** 2 + (y - py) ** 2 <= r * r + 1 for px, py, r in puffs))]
        body += dots(clouds, "#ffffff", 8) + dots(moon, c["disc"])

    # Quiet water: faint dashes drifting over a flat tone, always dimmer than a day with contributions.
    # Each row repeats every card width, and nearer rows run longer and faster.
    cols, swell = w // step, 12
    body += dots([(x, y) for y in range(horizon, h // step) for x in range(cols)], c["water"][0])
    for row in range(horizon, h // step):
        near = (row - horizon) / (h // step - horizon - 1)
        dashes, x = [], rng.randint(0, 5)
        while x < cols - 12:
            length = rng.randint(3, 5 + round(near * 6))
            dashes += [(i + shift, row) for i in range(x, x + length) for shift in (-cols, 0)]
            x += length + rng.randint(4, 14)
        body += f'<g class="drift" style="animation-duration:{round(150 - near * 80)}s">{dots(dashes, c["drift"])}</g>'

    # Days with contributions. Dots that brighten together share a path: one per tone and step of the swell.
    left = (cols - 2 * (max(week for week, _ in levels) + 1)) // 2
    water: dict[tuple[int, int], list] = {}
    for y in range(horizon, h // step):
        for x in range(cols):
            if level := levels.get(((x - left) // 2, (y - horizon) // 2), 0):
                water.setdefault((level, (x // 2 + (y - horizon) // 2 * 2) % swell), []).append((x, y))
    for (level, phase), cells in sorted(water.items()):
        body += dots(cells, c["water"][level], 7, "swell", f'style="animation-delay:{phase * 6 / swell - 6:.1f}s"')

    # The dhow: a lateen sail hung from a slanted yard, high at the stern and low at the bow.
    yard = [(round(8 + y * 1.17), y) for y in range(18)]
    sail = [(x, y) for top, y in yard for x in range(round(8 - y * .12), top)] + [(x, 18) for x in range(7, 22)]
    seam = [(x, y) for x, y in sail if x in (12, 18)]
    mast = [(15, y) for y in range(19, 22)]
    hull = [(x, y) for y, (a, b) in enumerate([(0, 2), (0, 28), (1, 26), (3, 24)], 21) for x in range(a, b + 1)] + [(28, 21), (29, 20), (30, 19)]
    trim = [(x, 22) for x in range(1, 28)]
    boat = (dots(hull, c["bg"], 15) + dots([dot for dot in sail if dot not in seam], c["sail"]) + dots(seam, c["seam"])
            + dots(yard + mast, c["wood"]) + dots(hull, c["wood"]) + dots(trim, c["trim"])
            + (dots([(1, 19)], "#ffd27a", 9, "star") if night else ""))
    body = f"""<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="24"/></clipPath></defs>
<g clip-path="url(#card)" fill="none"><rect width="{w}" height="{h}" fill="{c["bg"]}"/>{body}
<g transform="translate(270 20)"><g class="sail"><g class="bob">{boat}</g></g></g></g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="23" fill="none" stroke="{c["border"]}" stroke-width="2"/>"""
    save(f"sea-{theme}", w, h, f"A dhow sailing past the {'moon at night' if night else 'sun'}, drawn in dots, on a sea made from a year of contributions", body,
         f".drift{{animation:drift 90s steps({cols}) infinite}}@keyframes drift{{to{{transform:translateX({w}px)}}}}"
         ".swell{animation:swell 6s ease-in-out infinite}@keyframes swell{50%{opacity:.72}}"
         # The boat leaves on the right and comes back in on the left.
         ".sail{animation:sail 160s steps(156) -61s infinite}@keyframes sail{from{transform:translateX(-610px)}to{transform:translateX(950px)}}"
         ".bob{animation:bob 5s steps(1) infinite}@keyframes bob{50%{transform:translateY(10px)}}"
         ".star{animation:star 5s ease-in-out infinite}@keyframes star{50%{opacity:.25}}", fonts_used=())


def link_icons():
    """Icons for the contact links, in one gray that reads on both GitHub themes.

    The space before the link's text is part of the image, so the link underline doesn't run under it."""
    color = "#7d8590"
    outlines = {
        "portfolio": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20"/>',
        "resume": '<path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5zM14 2v6h6M8 13h8M8 17h8"/>',
        "linkedin": '<rect x="2" y="2" width="20" height="20" rx="4"/><path d="M7.5 11v6M7.5 7v.01M11.5 17v-6M11.5 13.5a2.5 2.5 0 0 1 5 0V17"/>',
        "x": '<path d="M4 3h4.2L20 21h-4.2zM4.5 21l6.3-7M19.5 3l-6.3 7"/>',
        "email": '<rect x="2" y="4" width="20" height="16" rx="2.5"/><path d="m2.5 7 9.5 6.5L21.5 7"/>',
    }
    for name, shape in outlines.items():
        (OUT / f"icon-{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 24" fill="none" stroke="{color}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round">{shape}</svg>\n')


levels = contribution_levels("BilalIrfanContact")
for theme in THEMES:
    hero(theme)
    sea(theme, levels)
rag_bench()
hex_android()
sketchnote()
askmydoc()
link_icons()
