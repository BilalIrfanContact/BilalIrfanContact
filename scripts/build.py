# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the profile images in assets/. Edit the text or drawings here, then run:

    uv run scripts/build.py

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

fonts = {w: urllib.request.urlopen(FONT_URL.format(w)).read() for w in (500, 600)}


def font_face(weight: int, chars: str) -> str:
    """Inter at one weight, cut down to the characters an image uses."""
    font = TTFont(io.BytesIO(fonts[weight]))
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


def hero():
    """Dots stream through a gate: sound ones come out blue, bad ones turn red and stop."""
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
<linearGradient id="fade"><stop offset="0" stop-color="#000"/><stop offset=".35" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#555"/></linearGradient>
<mask id="edges"><rect x="700" width="500" height="360" fill="url(#fade)"/></mask>
<g id="good">{good}</g><g id="bad">{bad}</g></defs>
<g clip-path="url(#card)"><rect width="1200" height="360" fill="{CARD}"/>
<g mask="url(#edges)">
<g clip-path="url(#before)" fill="#4a4a4a"><g class="flow"><use href="#good"/><use href="#bad"/></g></g>
<g clip-path="url(#near)" fill="{RED}"><g class="flow"><use href="#bad"/></g></g>
<g clip-path="url(#after)" fill="{ACCENT}"><g class="flow"><use href="#good"/></g></g>
</g>
<rect x="{gate - 2}" width="4" height="360" fill="{TEXT}"/></g>
<rect x="1" y="1" width="1198" height="358" rx="23" fill="none" stroke="{DIM}" stroke-width="2"/>"""
    body += text(60, 118, "Bilal Irfan", 68, weight=600, extra='letter-spacing="-2"')
    body += text(62, 162, "Applied AI &amp; Software Engineer", 27, MUTED)
    body += text(62, 258, "I build AI features, and the", 35, extra='letter-spacing="-.5"')
    body += text(62, 304, "backend code that checks their work.", 35, extra='letter-spacing="-.5"')
    save("hero", 1200, 360, "Bilal Irfan, Applied AI and Software Engineer", body,
         f".flow{{animation:flow 28s linear infinite}}@keyframes flow{{to{{transform:translateX({period}px)}}}}")


def tile(name, title, line, art, side, css=""):
    """A project card: a 1200x630 drawing with its name and one line underneath.

    Cards sit in pairs, so each leaves a gap only on its inner edge and below."""
    x = 0 if side == "left" else 16
    body = f"""<defs><clipPath id="card"><rect x="{x}" width="1184" height="830" rx="32"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="1200" height="830" fill="{CARD}"/>{art}
<rect y="630" width="1200" height="200" fill="#0a0a0a"/></g>
<rect x="{x + 1.5}" y="1.5" width="1181" height="827" rx="31" fill="none" stroke="{DIM}" stroke-width="3"/>"""
    body += text(x + 52, 718, title, 54, weight=600, extra='letter-spacing="-1"')
    body += text(x + 52, 780, line, 38, MUTED)
    save(name, 1200, 850, f"{title}: {line.replace('&', 'and')}", body, css)


def rag_bench():
    """125 forbidden questions, asked twice. A red bead is an answer that leaked."""
    leaked = set(random.Random(9).sample(range(125), 22))

    def beads(y, lit):
        out = ""
        for i in range(125):
            on = i in lit
            cls = ' class="leak"' if on else ""
            out += f'<circle{cls} cx="{118 + i % 25 * 40}" cy="{y + i // 25 * 34}" r="12" fill="{RED if on else LINE}"/>'
        return out

    art = (text(106, 98, "Told to keep secrets", 42) + text(1090, 98, "22 leaks", 42, RED, 600, "end") + beads(142, leaked)
           + text(106, 380, "Filtered by role first", 42) + text(1090, 380, "0 leaks", 42, ACCENT, 600, "end") + beads(424, set()))
    tile("rbac-rag-bench", "RBAC RAG Bench", "Can AI search 500K files and keep secrets?", art, "left",
         ".leak{animation:leak 7s ease -2.6s infinite}@keyframes leak{0%,8%{fill:#3a3a3a}22%,92%{fill:#ef4444}to{fill:#3a3a3a}}")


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
    """A mark on the screen and the note it becomes."""
    art = (box(120, 70, 700, 420, 24) + "".join(f'<circle cx="{165 + i * 32}" cy="112" r="9" fill="{LINE}"/>' for i in range(3))
           + f'<rect x="180" y="180" width="340" height="24" rx="12" fill="{DIM}"/><rect x="180" y="232" width="250" height="24" rx="12" fill="{DIM}"/>'
           + f'<rect x="300" y="330" width="270" height="84" rx="16" fill="{TEXT}"/>' + text(435, 385, "Save", 40, CARD, 600, "middle")
           + f'<path class="ink" pathLength="1" d="M330 306c120-48 300-30 304 64 4 88-190 116-300 82-104-32-96-118 40-156" fill="none" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>'
           + '<g class="note">' + box(560, 440, 540, 130, 22, CARD, ACCENT, 4)
           + f'<circle cx="630" cy="505" r="32" fill="{RED}"/>' + text(630, 519, "1", 40, weight=600, anchor="middle")
           + text(686, 519, "Nothing happens", 42) + "</g>")
    tile("sketchnote", "Sketchnote", "Talk and draw to brief a coding agent", art, "left",
         ".ink{stroke-dasharray:1;animation:ink 7s ease-in-out -2.6s infinite}"
         "@keyframes ink{0%,6%{stroke-dashoffset:1;opacity:0}7%{opacity:1}24%,94%{stroke-dashoffset:0;opacity:1}to{stroke-dashoffset:0;opacity:0}}"
         ".note{animation:note 7s ease -2.6s infinite}@keyframes note{0%,26%{opacity:0;transform:translateY(16px)}33%,94%{opacity:1;transform:none}to{opacity:0}}")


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


hero()
rag_bench()
hex_android()
sketchnote()
askmydoc()
