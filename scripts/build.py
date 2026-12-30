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
import urllib.request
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


def save(name: str, w: int, h: int, label: str, body: str, css: str = ""):
    chars = "".join(sorted(set(body)))
    faces = "".join(font_face(weight, chars) for weight in fonts)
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
    tile("rbac-rag-bench", "RBAC RAG Bench", "7 retrieval techniques, 4 RBAC strategies", art, "left")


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


for theme in THEMES:
    hero(theme)
rag_bench()
hex_android()
sketchnote()
askmydoc()
link_icons()
