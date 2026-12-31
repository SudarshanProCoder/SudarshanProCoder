"""Builds every animated SVG in ../assets from photo.png + the CONFIG below.

Run:  python scripts/build.py
Everything is CSS keyframes inside SVG, fonts and photo embedded as base64,
so it renders inside GitHub's <img> sandbox (no JS, no external requests).
"""
import base64, io, html, pathlib
from PIL import Image, ImageEnhance, ImageOps
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
FONTS = HERE / "fonts"

# ----------------------------------------------------------------- CONFIG ---
NAME = "Sudarshan Date"
ROLE = "SDE 1 @ Vector Consulting Group"
MOTTO = "Good Code. Better Future."
EMAIL = "sudarshandate21@gmail.com"
QUESTS = [  # player-card checklist (from the chalkboard in my photo)
    "SDE 1 @ Vector Consulting Group",
    "B.Tech Computer Engg (SAKEC 2023-26)",
    "Diploma in IT (2020-2023)",
    "CGPA 8.5  |  Diploma 88.19%",
]
STATS = [("FRONTEND", 85), ("BACKEND", 90), ("DATABASES", 80), ("DEVOPS", 70)]
SKILLS = {
    "FRONTEND": ["React", "TypeScript", "JavaScript", "Angular", "HTML / CSS", "Tailwind"],
    "BACKEND": ["C# / ASP.NET", "Python / Django", "Java / Spring Boot", "Node / Express", "Rust", "REST APIs"],
    "DATA & DEVOPS": ["MS SQL Server", "PostgreSQL", "MongoDB", "Redis / Kafka", "Azure DevOps", "Docker / Actions"],
}
ACHIEVEMENTS = [("63", "PUBLIC REPOS"), ("6+", "YEARS ON GITHUB"), ("8.5", "B.TECH CGPA"),
                ("88.19%", "DIPLOMA SCORE"), ("17", "FOLLOWERS")]
DIALOG = [
    "Hey traveler! I'm Sudarshan, an SDE at Vector Consulting.",
    "I build with React TS, .NET, Django and Spring Boot.",
    "Daily loop: Code > Debug > Learn > Improve > Repeat.",
    "Small progress every day leads to big results.",
]
CARTS = [  # slug, title lines, tagline, language, colours, label art
    ("winevents", ["WIN", "EVENTS"], "Event Viewer for Windows", "Rust", ("#ff7a45", "#3b1206"), "timeline"),
    ("Digital-Banking-System", ["DIGITAL", "BANKING"], "Microservices + Kafka + SAGA", "Java", ("#4ade80", "#06281a"), "blocks"),
    ("Resume-Builder", ["RESUME", "BUILDER"], "Spring Boot + Mongo + React", "Java / TS", ("#5ec8ff", "#071f33"), "doc"),
    ("optics-framework", ["OPTICS", "FRAMEWORK"], "Cross-device test automation", "Python", ("#a78bfa", "#1b1038"), "lens"),
    ("Expense-Tracker", ["EXPENSE", "TRACKER"], "Track incomes and expenses", "JavaScript", ("#ffd84d", "#2e2405"), "bars"),
    ("NLP_MODEL_CHATBOT", ["NLP", "CHATBOT"], "Conversational NLP model", "Python", ("#ff6fae", "#33081c"), "chat"),
]
# Photo coordinates (photo.png is 800x800)
EYES = [(378, 155), (428, 155)]
CROP_CARD, CROP_AVATAR, CROP_ASCII = (230, 30, 590, 510), (330, 70, 490, 230), (285, 40, 545, 400)

# ----------------------------------------------------------------- THEME ----
BG, PANEL, LINE, INK, MUTED = "#0b1020", "#121a2e", "#26314f", "#e8ecf5", "#8b95b0"
Y, P, B, G, V, O = "#ffd84d", "#ff6fae", "#5ec8ff", "#7ee787", "#a78bfa", "#ff9f43"
FONT_FILES = {"Px": "pixel.woff2", "Mono": "mono.woff2", "Chalk": "caveat.woff2"}
ASCII_TEXT = "".join(chr(c) for c in range(32, 127)) + "•→▼♥·–|"


def esc(s):
    return html.escape(s, quote=True)


_ff = {}
def font_face(name):
    if name not in _ff:
        f = TTFont(FONTS / FONT_FILES[name])
        opts = subset.Options(); opts.flavor = "woff2"
        s = subset.Subsetter(opts); s.populate(text=ASCII_TEXT); s.subset(f)
        buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
        _ff[name] = (f"@font-face{{font-family:'{name}';"
                     f"src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")
    return _ff[name]


def photo_b64(box, size, q=82):
    im = Image.open(HERE / "photo.png").convert("RGB").crop(box).resize(size, Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


BASE_CSS = (".px{font-family:Px,monospace}.mono{font-family:Mono,monospace}.chalk{font-family:Chalk,cursive}"
            "@keyframes blink{50%{opacity:0}}"
            "@keyframes pop{0%{transform:scale(0);opacity:0}70%{transform:scale(1.12)}100%{transform:scale(1);opacity:1}}"
            ".pop{transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.3,1.6,.6,1) both}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def svg(name, w, h, title, body, css="", fonts=("Mono",)):
    ff = "".join(font_face(f) for f in fonts)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
           f"<defs><style>{ff}{BASE_CSS}{css}</style></defs>{body}</svg>")
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
    print(f"{name:32s} {len(doc) // 1024:5d} KB")


def typewriter(lines, x, y0, dy, size, cycle, bg, colors, start=0.6, cps=0.045, gap=0.5, clip=None):
    """Lines type in one after another, hold, then all backspace together. Returns (svg, css)."""
    cw = size * 0.6
    body, css, t = [], [], start
    for i, (text, col) in enumerate(zip(lines, colors)):
        n, w, y = len(text), len(text) * cw, y0 + i * dy
        a, b = t / cycle * 100, (t + n * cps) / cycle * 100
        nxt = (t + n * cps + gap) / cycle * 100 if i < len(lines) - 1 else 96
        css.append(f"@keyframes ty{i}{{0%,{a:.2f}%{{transform:translateX(0)}}{b:.2f}%,96%{{transform:translateX({w:.1f}px)}}100%{{transform:translateX(0)}}}}"
                   f"@keyframes cu{i}{{0%,{a:.2f}%{{opacity:0}}{a + .01:.2f}%,{nxt:.2f}%{{opacity:1}}{nxt + .01:.2f}%,100%{{opacity:0}}}}")
        body.append(f'<text x="{x}" y="{y}" class="mono" font-size="{size}" fill="{col}" xml:space="preserve">{esc(text)}</text>'
                    f'<g style="transform:translateX({w:.1f}px);animation:ty{i} {cycle}s steps({n}) infinite">'
                    f'<rect x="{x}" y="{y - size}" width="{w + cw + 4:.1f}" height="{size * 1.4:.1f}" fill="{bg}"/>'
                    f'<rect x="{x}" y="{y - size + 2}" width="{cw:.1f}" height="{size * 1.15:.1f}" fill="{col}" '
                    f'style="opacity:0;animation:cu{i} {cycle}s linear infinite"/></g>')
        t += n * cps + gap
    g = "".join(body)
    if clip:
        cx_, cy_, cw_, ch_ = clip
        g = (f'<clipPath id="twc"><rect x="{cx_}" y="{cy_}" width="{cw_}" height="{ch_}"/></clipPath>'
             f'<g clip-path="url(#twc)">{g}</g>')
    return g, "".join(css)


# ------------------------------------------------------------ 1. CHALKBOARD -
def glyph_paths(text, x, y, size, font="caveat.woff2"):
    f = TTFont(FONTS / font)
    gs = f.getGlyphSet(location={"wght": 700}) if "fvar" in f else f.getGlyphSet()
    cmap, s, out, cx = f.getBestCmap(), size / f["head"].unitsPerEm, [], x
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
        if pen.getCommands():
            out.append(pen.getCommands())
        cx += gs[g].width * s
    return out, cx - x


def hero():
    W, H, C = 900, 400, 16
    lines = [(NAME, 60, 118, 82, "#f6f3ea"), (ROLE, 64, 190, 42, Y), (MOTTO, 64, 248, 42, P)]
    body, i = [], 0
    for text, x, y, size, col in lines:
        paths, width = glyph_paths(text, x, y, size)
        for d in paths:
            body.append(f'<path d="{d}" pathLength="100" fill="{col}" stroke="{col}" class="gl" style="animation-delay:{i * 0.09:.2f}s"/>')
            i += 1
        if text == NAME:
            body.append(f'<path d="M{x} {y + 16} q{width / 2} 8 {width} -2" stroke="{B}" stroke-width="4" fill="none" '
                        f'stroke-linecap="round" pathLength="100" class="ul"/>')
    t_end = i * 0.09
    hx = 64 + glyph_paths(MOTTO, 0, 0, 42)[1] + 40
    heart = (f'<path d="M{hx:.0f} 236c-6-10-22-6-18 6 3 8 18 16 18 16s15-8 18-16c4-12-12-16-18-6z" fill="{P}" stroke="{P}" '
             f'pathLength="100" class="gl" style="animation-delay:{t_end:.2f}s"/>')
    notes = ""
    for k, (word, col, rot) in enumerate([("Code", Y, -4), ("Debug", P, 3), ("Learn", B, -2), ("Improve", G, 4)]):
        ny = 30 + k * 82
        notes += (f'<g class="note" style="animation-delay:{t_end + .3 + k * .35:.2f}s;transform-origin:{770}px {ny}px">'
                  f'<g transform="rotate({rot} 770 {ny + 34})"><rect x="702" y="{ny + 6}" width="136" height="64" fill="#000" opacity=".35"/>'
                  f'<rect x="698" y="{ny}" width="136" height="64" fill="{col}"/>'
                  f'<rect x="698" y="{ny}" width="136" height="12" fill="#fff" opacity=".18"/>'
                  f'<circle cx="766" cy="{ny + 8}" r="5" fill="#d33"/>'
                  f'<text x="766" y="{ny + 48}" text-anchor="middle" class="chalk" font-size="34" fill="#1b1b1b">{word}</text></g></g>')
    css = (f".gl{{stroke-width:1.4;stroke-dasharray:100;stroke-dashoffset:0;fill-opacity:.92;filter:url(#chalk);"
           f"animation:draw {C}s ease-in-out infinite both}}"
           f"@keyframes draw{{0%{{stroke-dashoffset:100;fill-opacity:0;opacity:1}}12%{{stroke-dashoffset:0;fill-opacity:0}}"
           f"18%,88%{{stroke-dashoffset:0;fill-opacity:.92;opacity:1}}94%,100%{{opacity:0;stroke-dashoffset:0}}}}"
           f".ul{{stroke-dasharray:100;filter:url(#chalk);animation:ul {C}s ease-out {t_end * .35:.2f}s infinite both}}"
           f"@keyframes ul{{0%{{stroke-dashoffset:100}}8%,88%{{stroke-dashoffset:0;opacity:1}}94%,100%{{opacity:0}}}}"
           f".note{{animation:drop {C}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
           f"@keyframes drop{{0%{{transform:translateY(-40px) rotate(-8deg);opacity:0}}4%,88%{{transform:none;opacity:1}}"
           f"94%,100%{{transform:translateY(10px);opacity:0}}}}")
    board = (
        '<filter id="chalk" x="-5%" y="-5%" width="110%" height="110%">'
        '<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="4" result="n"/>'
        '<feColorMatrix in="n" type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 3.6 0 0 0 -0.95" result="m"/>'
        '<feComposite in="SourceGraphic" in2="m" operator="in" result="g"/>'
        '<feDisplacementMap in="g" in2="n" scale="2.4"/></filter>'
        '<filter id="smudge"><feGaussianBlur stdDeviation="24"/></filter>'
        '<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5a32"/><stop offset="1" stop-color="#5b3a1f"/></linearGradient>'
        f'<rect width="{W}" height="{H}" rx="18" fill="url(#wood)"/>'
        f'<rect x="16" y="16" width="{W - 32}" height="{H - 48}" rx="8" fill="#1d2a24"/>'
        '<g filter="url(#smudge)" fill="#fff" opacity=".06"><ellipse cx="220" cy="140" rx="180" ry="60"/>'
        '<ellipse cx="520" cy="260" rx="200" ry="50"/><ellipse cx="760" cy="120" rx="120" ry="80"/></g>'
        f'<rect x="16" y="{H - 34}" width="{W - 32}" height="14" rx="4" fill="#6e4726"/>'
        f'<rect x="120" y="{H - 40}" width="44" height="9" rx="4" fill="#f4f1e8"/>'
        f'<rect x="180" y="{H - 39}" width="30" height="8" rx="4" fill="{Y}"/>'
        f'<rect x="226" y="{H - 39}" width="36" height="8" rx="4" fill="{B}"/>'
        f'<text x="64" y="318" class="mono" font-size="15" fill="{MUTED}" opacity=".9">'
        'React TS  •  .NET  •  Django  •  Spring Boot  •  Rust  •  Azure DevOps</text>'
    )
    svg("hero-chalkboard.svg", W, H, f"{NAME} writes on a chalkboard: {ROLE}. {MOTTO}",
        board + "".join(body) + heart + notes, css, fonts=("Chalk", "Mono"))


# ----------------------------------------------------------- 2. PLAYER CARD -
def player_card():
    W, H = 900, 430
    img = photo_b64(CROP_CARD, (270, 360))
    rows = ""
    for k, q in enumerate(QUESTS):
        y = 190 + k * 34
        d = 1.2 + k * .35
        rows += (f'<rect x="340" y="{y - 16}" width="20" height="20" rx="4" fill="none" stroke="{G}" stroke-width="2"/>'
                 f'<path d="M344 {y - 6} l5 5 9 -10" fill="none" stroke="{G}" stroke-width="3" stroke-linecap="round" '
                 f'pathLength="10" class="tick" style="animation-delay:{d:.2f}s"/>'
                 f'<text x="372" y="{y}" class="mono" font-size="16" fill="{INK}">{esc(q)}</text>')
    bars = ""
    for k, (label, val) in enumerate(STATS):
        x, y = 340 + (k % 2) * 270, 345 + (k // 2) * 40
        col = [B, P, G, Y][k]
        bars += (f'<text x="{x}" y="{y}" class="px" font-size="10" fill="{MUTED}">{label}</text>'
                 f'<rect x="{x}" y="{y + 8}" width="230" height="12" rx="2" fill="{LINE}"/>'
                 f'<rect x="{x}" y="{y + 8}" width="{230 * val / 100:.0f}" height="12" rx="2" fill="{col}" class="bar" '
                 f'style="animation-delay:{2.6 + k * .2:.1f}s"/>')
    body = (
        '<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#1a2440"/></pattern>'
        '<linearGradient id="holo" x1="0" y1="0" x2="1" y2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset=".65" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<clipPath id="pc"><rect x="36" y="40" width="270" height="360" rx="12"/></clipPath>'
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".18"/></pattern>'
        f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/><rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>'
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="17" fill="none" stroke="{B}" stroke-opacity=".5" stroke-width="2"/>'
        f'<rect x="30" y="34" width="282" height="372" rx="16" fill="none" stroke="{P}" stroke-width="3" class="glow"/>'
        f'<g clip-path="url(#pc)"><image href="{img}" x="36" y="40" width="270" height="360"/>'
        f'<rect x="36" y="40" width="270" height="360" fill="url(#scan)"/>'
        '<rect x="-300" y="40" width="270" height="360" fill="url(#holo)" class="sweep"/></g>'
        f'<text x="340" y="66" class="px" font-size="13" fill="{P}">PLAYER 1</text>'
        f'<circle cx="468" cy="61" r="5" fill="{G}" style="animation:blink 1.4s steps(1) infinite"/>'
        f'<text x="480" y="66" class="px" font-size="10" fill="{G}">ONLINE</text>'
        f'<text x="340" y="112" class="px" font-size="26" fill="{INK}">{esc(NAME.upper())}</text>'
        f'<text x="340" y="146" class="mono" font-size="16" fill="{Y}">CLASS: Full-Stack SDE   ·   GUILD: Vector Consulting</text>'
        + rows + bars
    )
    css = (".tick{stroke-dasharray:10;animation:tick .4s ease-out both}@keyframes tick{from{stroke-dashoffset:10}to{stroke-dashoffset:0}}"
           ".bar{transform-box:fill-box;transform-origin:left;animation:fill 1.2s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes fill{from{transform:scaleX(0)}}"
           ".sweep{animation:sweep 5s ease-in-out infinite}@keyframes sweep{0%,60%{transform:translateX(0)}100%{transform:translateX(640px)}}"
           ".glow{animation:glow 2.4s ease-in-out infinite}@keyframes glow{50%{stroke:#a78bfa}}")
    svg("player-card.svg", W, H, f"Player card: {NAME}, {ROLE}. " + "; ".join(QUESTS), body, css, fonts=("Px", "Mono"))


# --------------------------------------------------------------- 3. ASCII ---
def ascii_me():
    W, H, cols, fs = 900, 720, 100, 8
    cw = fs * 0.6
    x0, y0, x1, y1 = CROP_ASCII
    sw = (x1 - x0) / cols
    sh = sw * fs / cw  # source pixels per text row
    rows = round((y1 - y0) / sh)
    src = Image.open(HERE / "photo.png").convert("RGB").crop(CROP_ASCII)
    small = src.resize((cols, rows), Image.LANCZOS)
    gray = ImageOps.autocontrast(small.convert("L"), cutoff=1)
    small = ImageEnhance.Color(ImageEnhance.Contrast(small).enhance(1.3)).enhance(1.4)
    q = small.quantize(20, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:60]
    lift = lambda c: tuple(min(255, int(12 + v * 1.12)) for v in c)
    colors = ["#%02x%02x%02x" % lift(pal[i * 3:i * 3 + 3]) for i in range(20)]
    ramp = ".:;-=+*#%@"
    cx, cy = (415 - x0) / sw, (220 - y0) / sh  # person centre in grid units
    lines = []
    for r in range(rows):
        runs, prev = [], None
        for c in range(cols):
            lum = gray.getpixel((c, r)) / 255
            fall = max(0.0, 1 - (((c - cx) / (cols * 0.6)) ** 2 + ((r - cy) / (rows * 0.75)) ** 2))
            if fall < 0.05:
                ch = " "
            else:
                ch = ramp[min(9, int(lum * 10))]
            k = q.getpixel((c, r))
            if prev and prev[0] == k:
                prev[1] += ch
            else:
                prev = [k, ch]; runs.append(prev)
        lines.append("".join(f'<tspan class="c{k}">{esc(t)}</tspan>' for k, t in runs))
    ox, oy, band = 30, 20, 8
    art = ""
    for b0 in range(0, rows, band):
        g = "".join(f'<text x="{ox}" y="{oy + (r + 1) * fs}" xml:space="preserve">{lines[r]}</text>' for r in range(b0, min(rows, b0 + band)))
        cls = "hair" if b0 * sh + y0 < 130 else "gl"
        art += f'<g class="{cls}" style="animation-delay:{(b0 * 0.37) % 5:.2f}s">{g}</g>'
    blink = ""  # cover eye cells with background + a closed-lid dash
    for ex, ey in EYES:
        gx, gy = ox + (ex - x0) / sw * cw, oy + (ey - y0) / sh * fs
        blink += (f'<rect x="{gx - 12:.1f}" y="{gy - 6:.1f}" width="24" height="12" fill="{BG}"/>'
                  f'<text x="{gx - 11:.1f}" y="{gy + 4:.1f}" fill="#7a4a30">----</text>')
    term_lines = ["$ whoami", "sudarshan.date", "$ cat role.txt", ROLE, "$ ls stack/",
                  "react-ts dotnet django rust", "$ echo $MOTTO", "Build. Learn. Improve."]
    tw, tcss = typewriter(term_lines, 592, 140, 30, 14, 18, PANEL, [MUTED, G, MUTED, Y, MUTED, B, MUTED, P], clip=(575, 81, 298, 298))
    body = (
        f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>'
        f'<g class="mono breathe" font-size="{fs}"><g class="reveal">{art}</g><g class="blink">{blink}</g></g>'
        f'<rect x="574" y="80" width="300" height="300" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
        f'<circle cx="594" cy="100" r="5" fill="#ff5f57"/><circle cx="612" cy="100" r="5" fill="#febc2e"/><circle cx="630" cy="100" r="5" fill="#28c840"/>'
        f'<text x="724" y="104" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">~/sudarshan</text>'
        f'{tw}'
        f'<text x="724" y="440" text-anchor="middle" class="px" font-size="12" fill="{INK}">ME, IN ASCII</text>'
        f'<text x="724" y="470" text-anchor="middle" class="mono" font-size="12" fill="{MUTED}">{rows * cols} characters,</text>'
        f'<text x="724" y="488" text-anchor="middle" class="mono" font-size="12" fill="{MUTED}">20 colours from my photo,</text>'
        f'<text x="724" y="506" text-anchor="middle" class="mono" font-size="12" fill="{MUTED}">zero pixels.</text>'
    )
    css = ("".join(f".c{i}{{fill:{c}}}" for i, c in enumerate(colors)) + tcss +
           ".reveal{animation:reveal 2.4s steps(40) both}@keyframes reveal{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}"
           ".breathe{transform-origin:280px 700px;animation:breathe 4s ease-in-out infinite}@keyframes breathe{50%{transform:scale(1.006,1.012)}}"
           ".gl{animation:glitch 5s steps(1) infinite}@keyframes glitch{0%,93%,100%{transform:none}94%{transform:translateX(5px)}96%{transform:translateX(-4px)}}"
           ".hair{animation:hair 3s ease-in-out infinite}@keyframes hair{50%{transform:translateX(3px) skewX(-1.5deg)}}"
           ".blink{opacity:0;animation:eye 4.5s steps(1) infinite}@keyframes eye{0%,95%{opacity:0}96%,99%{opacity:1}}")
    svg("me-ascii.svg", W, H, f"{NAME} in animated colour ASCII art next to a terminal: {ROLE}", body, css, fonts=("Mono", "Px"))


# ---------------------------------------------------------- 4. SKILL TREE ---
def skill_tree():
    W, H = 900, 560
    heads = [(160, B), (450, P), (740, G)]
    body = [f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>',
            '<linearGradient id="shine" x1="0" x2="1"><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset=".7" stop-color="#fff" stop-opacity="0"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" values="-1;1" dur="3s" repeatCount="indefinite"/></linearGradient>',
            f'<g class="pop"><rect x="340" y="34" width="220" height="44" rx="22" fill="{PANEL}" stroke="{Y}" stroke-width="2"/>'
            f'<text x="450" y="62" text-anchor="middle" class="px" font-size="12" fill="{Y}">SKILL TREE</text></g>']
    t = 0.4
    for (hx, col), (head, leaves) in zip(heads, SKILLS.items()):
        body.append(f'<path d="M450 78 C450 110 {hx} 100 {hx} 136" stroke="{col}" stroke-width="2" fill="none" pathLength="100" class="ln" style="animation-delay:{t:.2f}s"/>')
        t += .3
        body.append(f'<g class="pop" style="animation-delay:{t:.2f}s"><rect x="{hx - 110}" y="136" width="220" height="40" rx="8" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="2"/>'
                    f'<text x="{hx}" y="162" text-anchor="middle" class="px" font-size="12" fill="{col}">{esc(head)}</text>'
                    f'<text x="{hx}" y="162" text-anchor="middle" class="px" font-size="12" fill="url(#shine)">{esc(head)}</text></g>')
        body.append(f'<path d="M{hx - 96} 176 V{206 + (len(leaves) - 1) * 54}" stroke="{col}" stroke-opacity=".5" stroke-width="2" fill="none" pathLength="100" class="ln" style="animation-delay:{t + .2:.2f}s"/>')
        for k, leaf in enumerate(leaves):
            y = 206 + k * 54
            t += .14
            body.append(f'<path d="M{hx - 96} {y} h16" stroke="{col}" stroke-opacity=".5" stroke-width="2"/>'
                        f'<g class="pop" style="animation-delay:{t + .3:.2f}s"><rect x="{hx - 84}" y="{y - 18}" width="210" height="36" rx="18" fill="{PANEL}" stroke="{LINE}"/>'
                        f'<rect x="{hx - 66}" y="{y - 5}" width="10" height="10" fill="{col}" transform="rotate(45 {hx - 61} {y})"/>'
                        f'<text x="{hx - 46}" y="{y + 5}" class="mono" font-size="14" fill="{INK}">{esc(leaf)}</text></g>')
    css = ".ln{stroke-dasharray:100;animation:ln .6s ease-out both}@keyframes ln{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
    alt = "Skill tree. " + " ".join(f"{h}: {', '.join(l)}." for h, l in SKILLS.items())
    svg("skill-tree.svg", W, H, alt, "".join(body), css, fonts=("Px", "Mono"))


# ----------------------------------------------------------- 5. CARTRIDGES --
def label_art(kind, c):
    if kind == "timeline":
        return "".join(f'<rect x="{60 + i * 22}" y="{150 - h}" width="14" height="{h}" fill="{c}" opacity="{.35 + (i % 3) * .2:.2f}"/>'
                       for i, h in enumerate([20, 44, 28, 70, 36, 18, 58, 30, 80, 40, 24, 52, 34]))
    if kind == "blocks":
        return "".join(f'<rect x="{70 + i * 70}" y="96" width="44" height="44" rx="6" fill="none" stroke="{c}" stroke-width="3" opacity=".8"/>'
                       + (f'<path d="M{114 + i * 70} 118 h26" stroke="{c}" stroke-width="3" stroke-dasharray="4 4"/>' if i < 3 else "")
                       for i in range(4))
    if kind == "doc":
        return (f'<rect x="150" y="70" width="100" height="120" rx="6" fill="none" stroke="{c}" stroke-width="3"/>'
                + "".join(f'<rect x="166" y="{92 + i * 18}" width="{68 - (i % 2) * 24}" height="6" rx="3" fill="{c}" opacity=".7"/>' for i in range(5)))
    if kind == "lens":
        return "".join(f'<circle cx="200" cy="128" r="{r}" fill="none" stroke="{c}" stroke-width="3" opacity="{1 - r / 90:.2f}"/>' for r in (14, 30, 46, 62, 78))
    if kind == "bars":
        return "".join(f'<rect x="{80 + i * 40}" y="{170 - h}" width="26" height="{h}" rx="3" fill="{c}" opacity=".8"/>' for i, h in enumerate([40, 70, 50, 96, 64, 84]))
    return (f'<rect x="70" y="80" width="150" height="44" rx="14" fill="none" stroke="{c}" stroke-width="3"/>'
            f'<rect x="180" y="134" width="150" height="44" rx="14" fill="{c}" opacity=".7"/>'
            f'<circle cx="110" cy="102" r="5" fill="{c}"/><circle cx="145" cy="102" r="5" fill="{c}"/><circle cx="180" cy="102" r="5" fill="{c}"/>')


def carts():
    for slug, title, tag, lang, (c, dark), art in CARTS:
        body = (
            f'<linearGradient id="lb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{dark}"/><stop offset="1" stop-color="#05070d"/></linearGradient>'
            '<linearGradient id="sh" x1="0" x2="1"><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/>'
            '<stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<clipPath id="lc"><rect x="34" y="42" width="332" height="176" rx="8"/></clipPath>'
            '<path d="M20 14 h360 a8 8 0 0 1 8 8 v248 a16 16 0 0 1 -16 16 h-344 a16 16 0 0 1 -16 -16 v-248 a8 8 0 0 1 8 -8z" fill="#2a3145"/>'
            '<path d="M20 14 h360 a8 8 0 0 1 8 8 v8 h-376 v-8 a8 8 0 0 1 8 -8z" fill="#3a4360"/>'
            + "".join(f'<rect x="{120 + i * 18}" y="256" width="8" height="22" rx="2" fill="#1c2233"/>' for i in range(9))
            + f'<g clip-path="url(#lc)"><rect x="34" y="42" width="332" height="176" fill="url(#lb)"/><g transform="translate(66 65) scale(.67)">{label_art(art, c)}</g>'
            f'<rect x="34" y="42" width="160" height="176" fill="url(#sh)" class="sh"/></g>'
            f'<rect x="34" y="42" width="332" height="176" rx="8" fill="none" stroke="{c}" stroke-opacity=".6" stroke-width="2"/>'
            + "".join(f'<text x="200" y="{74 + i * 26}" text-anchor="middle" class="px" font-size="20" fill="#fff" stroke="#000" stroke-width="4" paint-order="stroke">{esc(t)}</text>'
                      for i, t in enumerate(title))
            + f'<text x="200" y="208" text-anchor="middle" class="mono" font-size="13" fill="{INK}" stroke="#05070d" stroke-width="3" paint-order="stroke">{esc(tag)}</text>'
            f'<rect x="34" y="228" width="{len(lang) * 7.2 + 20:.0f}" height="20" rx="10" fill="{c}"/>'
            f'<text x="44" y="242" class="mono" font-size="12" fill="#0b1020">{esc(lang)}</text>'
            f'<text x="366" y="243" text-anchor="end" class="px" font-size="9" fill="{c}" style="animation:blink 1.2s steps(1) infinite">PRESS START</text>'
        )
        css = ".sh{animation:sh 4s ease-in-out infinite}@keyframes sh{0%,50%{transform:translateX(-200px)}100%{transform:translateX(400px)}}"
        svg(f"carts/{slug.lower()}.svg", 400, 300, f"{' '.join(title)} project cartridge: {tag}", body, css, fonts=("Px", "Mono"))


# -------------------------------------------------------- 6. ACHIEVEMENTS ---
def achievements():
    W, H, tw = 900, 250, 150
    body = [f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>',
            '<filter id="blur"><feGaussianBlur stdDeviation="40"/></filter>',
            f'<g filter="url(#blur)" opacity=".35"><circle cx="200" cy="120" r="110" fill="{V}" class="au"/>'
            f'<circle cx="650" cy="140" r="120" fill="{B}" class="au" style="animation-delay:-3s"/>'
            f'<circle cx="430" cy="60" r="90" fill="{P}" class="au" style="animation-delay:-6s"/></g>']
    gap = (W - 5 * tw) / 6
    for i, (val, label) in enumerate(ACHIEVEMENTS):
        x = gap + i * (tw + gap)
        mx = x + tw / 2
        col = [Y, B, G, P, V][i]
        body.append(f'<g class="pop" style="animation-delay:{i * .15:.2f}s"><rect x="{x:.0f}" y="30" width="{tw}" height="190" rx="14" fill="{PANEL}" fill-opacity=".85" stroke="{LINE}"/>'
                    f'<path d="M{mx - 18:.0f} 52 h36 v14 a18 18 0 0 1 -36 0z" fill="{col}"/>'
                    f'<path d="M{mx - 18:.0f} 56 h-8 a8 8 0 0 0 8 12 M{mx + 18:.0f} 56 h8 a8 8 0 0 1 -8 12" fill="none" stroke="{col}" stroke-width="3"/>'
                    f'<rect x="{mx - 4:.0f}" y="84" width="8" height="10" fill="{col}"/><rect x="{mx - 14:.0f}" y="94" width="28" height="6" rx="2" fill="{col}"/></g>')
        size = 30 if len(val) < 5 else 24
        cwid = size * 0.6
        sx = mx - len(val) * cwid / 2
        for j, ch in enumerate(val):
            cxp = sx + j * cwid
            if ch.isdigit():
                d = int(ch)
                body.append(f'<svg x="{cxp:.1f}" y="118" width="{cwid:.1f}" height="38" overflow="hidden">'
                            f'<g style="--y:{-d * 38}px;transform:translateY(var(--y));animation:roll 6s cubic-bezier(.2,.8,.2,1) {.4 + i * .15 + j * .1:.2f}s infinite both">'
                            + "".join(f'<text x="0" y="{30 + n * 38}" class="mono" font-size="{size}" fill="{INK}">{n}</text>' for n in range(d + 1))
                            + "</g></svg>")
            else:
                body.append(f'<text x="{cxp:.1f}" y="148" class="mono" font-size="{size}" fill="{INK}">{esc(ch)}</text>')
        body.append(f'<text x="{mx:.0f}" y="190" text-anchor="middle" class="px" font-size="8" fill="{col}">{esc(label)}</text>')
    css = ("@keyframes roll{0%{transform:translateY(0)}30%,100%{transform:translateY(var(--y))}}"
           ".au{animation:au 9s ease-in-out infinite}@keyframes au{50%{transform:translate(60px,30px)}}")
    svg("achievements.svg", W, H, "Achievements: " + ", ".join(f"{v} {l.lower()}" for v, l in ACHIEVEMENTS),
        "".join(body), css, fonts=("Px", "Mono"))


# -------------------------------------------------------------- 7. DIALOG ---
def dialog():
    W, H = 900, 230
    av = photo_b64(CROP_AVATAR, (130, 130))
    tw, tcss = typewriter(DIALOG, 200, 76, 36, 16, 16, PANEL, [INK, INK, Y, G], clip=(22, 22, 856, 186))
    body = (f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>'
            f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="10" fill="{PANEL}" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="20" y="20" width="{W - 40}" height="{H - 40}" rx="6" fill="none" stroke="{LINE}" stroke-width="2"/>'
            '<clipPath id="av"><rect x="40" y="36" width="130" height="130" rx="10"/></clipPath>'
            f'<image href="{av}" x="40" y="36" width="130" height="130" clip-path="url(#av)"/>'
            f'<rect x="40" y="36" width="130" height="130" rx="10" fill="none" stroke="{P}" stroke-width="3"/>'
            f'<rect x="46" y="156" width="118" height="26" rx="4" fill="{P}"/>'
            f'<text x="105" y="174" text-anchor="middle" class="px" font-size="10" fill="#0b1020">SUDARSHAN</text>'
            + tw +
            f'<path d="M850 190 l10 0 -5 8z" fill="{INK}" style="animation:bob 1s ease-in-out infinite"/>')
    css = tcss + "@keyframes bob{50%{transform:translateY(4px)}}"
    svg("dialog.svg", W, H, f"{NAME} says: " + " ".join(DIALOG), body, css, fonts=("Px", "Mono"))


# ---------------------------------------------------------- 8. SAVE POINT ---
def save_point():
    W, H = 900, 200
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#5ec8ff" stop-opacity=".6"/><stop offset="1" stop-color="#5ec8ff" stop-opacity="0"/></radialGradient>'
            '<circle cx="110" cy="100" r="80" fill="url(#glow)" class="pulse"/>'
            + "".join(f'<ellipse cx="110" cy="150" rx="{30 + k * 16}" ry="{8 + k * 4}" fill="none" stroke="{B}" stroke-width="2" class="ring" style="animation-delay:{k * .6:.1f}s"/>' for k in range(3))
            + f'<g class="spin"><path d="M110 40 l28 46 -28 46 -28 -46z" fill="{B}"/><path d="M110 40 l28 46 -28 46z" fill="#fff" opacity=".35"/></g>'
            f'<text x="200" y="86" class="px" font-size="22" fill="{INK}">SAVE POINT</text>'
            f'<text x="200" y="120" class="mono" font-size="17" fill="{MUTED}">Progress saved. Let\'s build something together.</text>'
            f'<text x="200" y="150" class="mono" font-size="17" fill="{Y}">{esc(EMAIL)}</text>'
            f'<g transform="translate(770 74)"><rect x="0" y="20" width="70" height="80" rx="10" fill="#2a3045" stroke="{LINE}"/>'
            f'<path d="M70 38 h12 a14 14 0 0 1 0 28 h-12" fill="none" stroke="#2a3045" stroke-width="8"/>'
            f'<text x="35" y="56" text-anchor="middle" class="px" font-size="9" fill="#fff">CHAI</text>'
            f'<text x="35" y="72" text-anchor="middle" class="px" font-size="9" fill="{Y}">&amp;</text>'
            f'<text x="35" y="88" text-anchor="middle" class="px" font-size="9" fill="#fff">CODE</text>'
            + "".join(f'<path d="M{20 + k * 15} 12 q-6 -10 0 -20 q6 -10 0 -20" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3" class="steam" style="animation-delay:{k * .5:.1f}s"/>' for k in range(3))
            + "</g>")
    css = (".pulse{transform-origin:110px 100px;animation:pl 2.4s ease-in-out infinite}@keyframes pl{50%{transform:scale(1.15);opacity:.6}}"
           ".spin{transform-origin:110px 86px;animation:sp 3s linear infinite}@keyframes sp{0%,100%{transform:scaleX(1) translateY(0)}25%{transform:scaleX(.15)}50%{transform:scaleX(1) translateY(-6px)}75%{transform:scaleX(.15)}}"
           ".ring{transform-box:fill-box;transform-origin:center;animation:rg 1.8s ease-out infinite}@keyframes rg{from{opacity:.9;transform:scale(.6)}to{opacity:0;transform:scale(1.2)}}"
           ".steam{animation:st 2s ease-in-out infinite}@keyframes st{0%{opacity:0;transform:translateY(6px)}50%{opacity:1}100%{opacity:0;transform:translateY(-10px)}}")
    svg("save-point.svg", W, H, f"Save point: let's build something together. {EMAIL}", body, css, fonts=("Px", "Mono"))


if __name__ == "__main__":
    for fn in (hero, player_card, ascii_me, skill_tree, carts, achievements, dialog, save_point):
        fn()
