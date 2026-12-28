"""Builds the static README artwork (light + dark SVGs) into assets/.

Usage: python tools/build_art.py <Outfit.ttf> <portrait.webp> <event photos folder>
Needs: fonttools, pillow. Text is converted to outlines so it looks the same everywhere.
Every animation starts from a complete picture and stops for prefers-reduced-motion.
"""
import base64, io, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = TTFont(sys.argv[1]); CMAP = FONT.getBestCmap(); UPM = FONT["head"].unitsPerEm
SETS = {}

def T(s, x, y, size, fill, w=400, anchor="start", track=0, extra=""):
    gs = SETS.setdefault(w, FONT.getGlyphSet(location={"wght": w}))
    k = size / UPM
    names = [CMAP[ord(c)] for c in s]
    width = sum(gs[n].width * k + track for n in names) - track
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += gs[n].width * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'

THEMES = {
    "light": dict(bg="#fff4e6", card="#ffffff", line="#ead9c5", ink="#0f1b3d", mut="#4a5578",
                  hot="#ff7a00", hot2="#ffc24a", txt="#b84a00", blue="#3d7bff", soft="#f7ebdc", off="#d9c8b4"),
    "dark": dict(bg="#0b1430", card="#0f1b3d", line="#26365f", ink="#fff6ea", mut="#aeb9d8",
                 hot="#ff7a00", hot2="#ffc24a", txt="#ffb04d", blue="#7ba5ff", soft="#182750", off="#3a4b78"),
}
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

def svg(w, h, title, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{title}</title><style>{css}{RM}</style>{body}</svg>')

def save(name, s):
    (OUT / name).write_text(s, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- portrait
im = Image.open(sys.argv[2]).convert("RGBA")
im = im.crop(im.getbbox())
im = im.crop((0, 0, im.width, int(im.width * 1.42)))
PR = im.height / im.width
im = im.resize((620, int(620 * PR)), Image.LANCZOS)
buf = io.BytesIO(); im.save(buf, "WEBP", quality=84, method=6)
PORTRAIT = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

# ---------------------------------------------------------------- hero
LINES = ["AI agents that plan, call tools and act.", "LLM apps that check their own answers.", "From idea to live, in days not months."]
HCSS = """
.l{opacity:0;animation:l 12s infinite}.l0{opacity:1}.l1{animation-delay:4s}.l2{animation-delay:8s}
@keyframes l{0%{opacity:0;transform:translateY(8px)}4%,30%{opacity:1;transform:none}34%,100%{opacity:0;transform:translateY(-8px)}}
.o{animation:o 26s linear infinite}.o2{animation:o 40s linear infinite reverse}@keyframes o{to{transform:rotate(360deg)}}
.p{animation:p 5s ease-in-out infinite;transform-origin:0 0}@keyframes p{50%{transform:scale(1.035)}}
"""
def disc(t, cx, cy, r):
    sat = "".join(f'<circle cx="{x}" cy="{y}" r="{s}" fill="{c}"/>' for x, y, s, c in
                  [(r + 26, 0, 9, t["blue"]), (-(r + 26) * .5, -(r + 26) * .866, 6, t["ink"]), (-(r + 26) * .5, (r + 26) * .866, 12, t["hot2"])])
    sat2 = "".join(f'<circle cx="{x}" cy="{y}" r="{s}" fill="{c}"/>' for x, y, s, c in
                   [(0, -(r + 56), 7, t["hot"]), ((r + 56) * .8, (r + 56) * .6, 5, t["blue"])])
    return (f'<g transform="translate({cx} {cy})"><circle class="p" r="{r}" fill="url(#g)"/>'
            f'<circle r="{r+26}" fill="none" stroke="{t["hot"]}" stroke-opacity=".45" stroke-width="1.5"/>'
            f'<circle r="{r+56}" fill="none" stroke="{t["hot"]}" stroke-opacity=".22" stroke-width="1.5"/>'
            f'<g class="o">{sat}</g><g class="o2">{sat2}</g></g>')

for m, t in THEMES.items():
    grad = '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffc24a"/><stop offset=".6" stop-color="#ff7a00"/><stop offset="1" stop-color="#ff5e00"/></linearGradient>'
    # desktop
    W, H = 840, 440; pw = 312
    b = f'<defs>{grad}<clipPath id="c"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{t["bg"]}"/>'
    b += disc(t, 672, 238, 142)
    b += T("Magudesh", 36, 172, 111, t["ink"], 800, track=-2.5) + T("waran H", 41, 270, 111, t["ink"], 800, track=-3)
    b += f'<image href="{PORTRAIT}" x="522" y="30" width="{pw}" height="{pw*PR:.0f}"/>'
    b += T("AI developer & vibe coder", 42, 330, 26, t["txt"], 600)
    b += "".join(f'<g class="l l{i}">{T(s, 42, 370, 21, t["mut"], 400)}</g>' for i, s in enumerate(LINES)) + "</g>"
    save(f"hero-{m}.svg", svg(W, H, "Magudeshwaran H, AI developer and vibe coder", HCSS, b))
    # phone
    W, H = 420, 560; pw = 270
    b = f'<defs>{grad}<clipPath id="c"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{t["bg"]}"/>'
    b += disc(t, 210, 430, 128)
    b += T("Magudesh", 24, 92, 80, t["ink"], 800, track=-2) + T("waran H", 28, 160, 80, t["ink"], 800, track=-2)
    b += T("AI developer & vibe coder", 28, 200, 23, t["txt"], 600)
    b += "".join(f'<g class="l l{i}">{T(s, 28, 230, 18, t["mut"], 400)}</g>' for i, s in enumerate(LINES))
    b += f'<image href="{PORTRAIT}" x="75" y="250" width="{pw}" height="{pw*PR:.0f}"/></g>'
    save(f"hero-phone-{m}.svg", svg(W, H, "Magudeshwaran H, AI developer and vibe coder", HCSS, b))

# ---------------------------------------------------------------- project cards
# Each drawing shows the project's mechanism inside a 410x150 stage.
def pentaigen(t):
    pts = [(62, 40), (62, 110), (348, 40), (348, 110), (205, 22)]
    css = ".d{animation:d 2.6s cubic-bezier(.5,0,.3,1) infinite}@keyframes d{0%{transform:none;opacity:1}70%{opacity:1}85%,100%{transform:translate(var(--x),var(--y));opacity:0}}.h{animation:h 2.6s infinite;transform-origin:205px 88px}@keyframes h{0%,65%,100%{transform:none}80%{transform:scale(1.12)}}"
    b = "".join(f'<path d="M{x} {y}L205 88" stroke="{t["line"]}" stroke-width="2"/>' for x, y in pts)
    for i, (x, y) in enumerate(pts):
        b += f'<circle class="d" style="--x:{205-x}px;--y:{88-y}px;animation-delay:{i*.12:.2f}s" cx="{x}" cy="{y}" r="6" fill="{t["hot"]}"/>'
        b += f'<circle cx="{x}" cy="{y}" r="13" fill="{t["card"]}" stroke="{[t["blue"],t["hot"]][i%2]}" stroke-width="4"/>'
    return css, b + f'<g class="h"><circle cx="205" cy="88" r="30" fill="{t["hot"]}"/><path d="M190 98l10-12 8 7 13-17" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></g>'

def aletheia(t):
    css = ".v{stroke-dasharray:300;animation:v 5s ease-in-out infinite backwards}@keyframes v{0%{stroke-dashoffset:300}35%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-300}}.k{animation:k 5s -2.6s infinite;transform-origin:330px 76px}@keyframes k{0%,28%{transform:scale(.8);opacity:.35}40%,90%{transform:none;opacity:1}100%{transform:scale(.8);opacity:.35}}"
    b = ""
    for i, (y, ok) in enumerate([(24, 1), (58, 1), (94, 0), (128, 1)]):
        end = "300 76" if ok else "232 118"
        c = t["hot"] if ok else t["off"]
        d = f"M76 76C130 76 120 {y} 170 {y}" + (f"S250 76 {end}" if ok else "L190 94")
        b += f'<path class="v" style="animation-delay:{i*.12-2.6:.2f}s" d="{d}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'
        if not ok: b += f'<path d="M201 87l14 14M215 87l-14 14" stroke="{t["mut"]}" stroke-width="4" stroke-linecap="round"/>'
    b += f'<circle cx="66" cy="76" r="16" fill="{t["blue"]}"/>'
    return css, b + f'<g class="k"><circle cx="330" cy="76" r="30" fill="{t["hot"]}"/><path d="M317 77l9 10 18-21" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'

def explainit(t):
    css = ".r{animation:r 5s ease-in-out infinite backwards}@keyframes r{0%{transform:scaleX(0)}30%,88%{transform:none}100%{transform:scaleX(0)}}"
    b = f'<rect x="44" y="14" width="140" height="124" rx="10" fill="{t["soft"]}"/>'
    for i, (w, s) in enumerate([(70, 0), (92, -1), (60, -1), (98, 1), (78, 1), (52, 0)]):
        y = 32 + i * 17
        c = {0: t["off"], -1: t["blue"], 1: t["hot"]}[s]
        b += f'<rect x="76" y="{y}" width="{w}" height="6" rx="3" fill="{c}"/>'
        if s: b += f'<path d="M57 {y+3}h9{f"M61.5 {y-1.5}v9" if s>0 else ""}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>'
    b += f'<path d="M198 76h24m-8-8l8 8-8 8" fill="none" stroke="{t["mut"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    b += f'<path d="M246 14h110a10 10 0 0 1 10 10v88a10 10 0 0 1-10 10h-84l-18 16v-16h-8a10 10 0 0 1-10-10v-88a10 10 0 0 1 10-10z" fill="{t["hot"]}"/>'
    for i, w in enumerate([92, 72, 98, 54]):
        b += f'<rect class="r" style="transform-origin:252px 0;animation-delay:{i*.25-2.6:.2f}s" x="252" y="{34+i*20}" width="{w}" height="7" rx="3.5" fill="#fff"/>'
    return css, b

def agriguard(t):
    css = ".s{animation:s 3.6s ease-in-out infinite alternate}@keyframes s{from{transform:translateX(-62px)}to{transform:translateX(62px)}}.q{animation:q 3.6s ease-in-out infinite alternate}@keyframes q{0%,45%{opacity:.35}60%,100%{opacity:1}}"
    c = t["hot"]
    b = f'<path d="M140 118C128 52 186 18 272 24C274 98 226 138 158 118" fill="{t["soft"]}" stroke="{t["ink"]}" stroke-width="4" stroke-linejoin="round"/><path d="M128 136C158 100 196 70 240 50M176 92l-6-32M176 92l42 6M204 72l-4-24M204 72l34 4" fill="none" stroke="{t["ink"]}" stroke-width="3.5" stroke-linecap="round"/>'
    b += f'<g class="q"><circle cx="222" cy="90" r="9" fill="{c}"/><circle cx="222" cy="90" r="17" fill="none" stroke="{c}" stroke-width="3"/></g>'
    b += f'<path d="M118 36v-20h20M292 36v-20h-20M118 120v20h20M292 120v20h-20" fill="none" stroke="{t["blue"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    return css, b + f'<path class="s" d="M205 20v116" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'

def audioflow(t):
    css = ".e{animation:e 1.1s ease-in-out infinite alternate}@keyframes e{from{transform:scaleY(.3)}to{transform:none}}"
    b = f'<rect x="44" y="40" width="92" height="62" rx="8" fill="{t["soft"]}" stroke="{t["ink"]}" stroke-width="4"/><path d="M34 116h112" stroke="{t["ink"]}" stroke-width="5" stroke-linecap="round"/>'
    hs = [18, 34, 26, 40, 22]
    for i, h in enumerate(hs):
        b += f'<rect class="e" style="transform-origin:0 71px;animation-delay:-{i*.37:.2f}s" x="{62+i*12}" y="{71-h/2}" width="7" height="{h}" rx="3.5" fill="{t["hot"]}"/>'
    for j, y in enumerate([26, 76, 126]):
        b += f'<path d="M150 74C186 74 186 {y} 222 {y}" fill="none" stroke="{t["line"]}" stroke-width="3"/><rect x="230" y="{y-18}" width="28" height="36" rx="7" fill="{t["ink"]}"/><circle cx="244" cy="{y+4}" r="7.5" fill="{t["hot"]}"/><circle cx="244" cy="{y-9}" r="3" fill="{t["hot2"]}"/>'
        for i in range(9):
            h = [12, 22, 30, 18, 26, 32, 16, 24, 12][(i + j * 2) % 9]
            b += f'<rect class="e" style="transform-origin:0 {y}px;animation-delay:-{(i*.29+j*.4):.2f}s" x="{272+i*11}" y="{y-h/2}" width="6" height="{h}" rx="3" fill="{[t["hot"],t["blue"],t["hot2"]][j]}"/>'
    return css, b

def taskslicer(t):
    css = ".c{animation:c 4.5s -2s cubic-bezier(.7,0,.2,1) infinite}@keyframes c{0%,12%{transform:translateX(var(--x))}38%,85%{transform:none}100%{transform:translateX(var(--x))}}"
    b = ""
    cols = [t["hot"], t["hot2"], t["blue"], t["ink"], t["hot"]]
    for i in range(5):
        x = 45 + i * 68
        b += f'<rect class="c" style="--x:{(2-i)*20}px" x="{x}" y="38" width="48" height="76" rx="7" fill="{cols[i]}"/>'
    return css, b

CARDS = [
    ("pentaigen", "PentAiGen", ["Five AI agents, one financial insight."], "Gemini, MCP, Flask", pentaigen),
    ("aletheia", "Aletheia", ["Reasons four ways, then votes."], "Tunix, DPO, TPU", aletheia),
    ("audioflow", "AudioFlow", ["One PC, every speaker, in sync."], "C#, .NET, Kotlin", audioflow),
    ("agriguard", "AgriGuard", ["Photograph a leaf, get a diagnosis."], "TypeScript, Gemini", agriguard),
    ("explainit", "ExplainIt", ["Diff in, plain English out."], "Python, Bedrock, Gemini", explainit),
    ("taskslicer", "TaskSlicer", ["Big scary task, small easy steps."], "Python, Streamlit", taskslicer),
]
for m, t in THEMES.items():
    for slug, name, desc, tech, fn in CARDS:
        css, art = fn(t)
        b = f'<rect x="1" y="1" width="408" height="278" rx="18" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/><g transform="translate(0 16)">{art}</g>'
        b += T(name, 26, 208, 30, t["ink"], 800, track=-.5) + T(desc[0], 26, 235, 18, t["mut"], 400) + T(tech, 26, 260, 15, t["txt"], 600)
        save(f"card-{slug}-{m}.svg", svg(410, 288, f"{name}: {desc[0]}", css, b))
    b = f'<rect width="300" height="64" rx="32" fill="{t["hot"]}"/><g class="z"><circle cx="38" cy="32" r="9" fill="#0f1b3d"/></g><circle cx="38" cy="32" r="16" fill="none" stroke="#0f1b3d" stroke-width="3"/>' + T("Light up a neuron", 68, 40, 25, "#0f1b3d", 700)
    save("button.svg", svg(300, 64, "Light up a neuron", ".z{animation:z 1.8s ease-in-out infinite}@keyframes z{50%{opacity:.25}}", b))

# ---------------------------------------------------------------- journey
STOPS = [  # year, role, place
    ("2023", "Web Intern", "Auro Tech Solutions"),
    ("2024", "ML Intern", "ABE Intelligence Group"),
    ("2024", "ML Intern", "Nura AI"),
    ("2026", "Gen AI App Dev Intern", "Zensar Technologies"),
    ("Now", "AI developer", "Agents, LLMs, MCP"),
]
def journey(t):
    xs = [90, 255, 420, 585, 750]; ys = [190, 130, 190, 130, 190]
    d = f"M0 160C30 160 50 {ys[0]} {xs[0]} {ys[0]}"
    for i in range(1, 5):
        d += f"C{xs[i-1]+80} {ys[i-1]} {xs[i]-80} {ys[i]} {xs[i]} {ys[i]}"
    d += "C790 190 810 175 840 160"
    css = f".m{{offset-path:path('{d}');offset-rotate:0deg;animation:m 11s ease-in-out infinite}}@keyframes m{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}@media (prefers-reduced-motion:reduce){{.m{{offset-distance:89%}}}}"
    b = f'<rect width="840" height="320" rx="24" fill="{t["bg"]}"/><path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="22"/><path d="{d}" fill="none" stroke="{t["hot"]}" stroke-width="4" stroke-dasharray="2 14" stroke-linecap="round"/>'
    for i, (y, r, p) in enumerate(STOPS):
        up = i % 2
        by = 52 if up else 244
        b += f'<circle cx="{xs[i]}" cy="{ys[i]}" r="15" fill="{t["hot"] if i == 4 else t["card"]}" stroke="{t["ink"]}" stroke-width="5"/>'
        b += T(y, xs[i], by, 26, t["ink"], 800, "middle") + T(r, xs[i], by + 24, 16.5, t["txt"], 600, "middle") + T(p, xs[i], by + 45, 14.5, t["mut"], 400, "middle")
    return css, b + f'<g class="m"><circle r="13" fill="{t["hot"]}" fill-opacity=".3"/><circle r="8" fill="{t["blue"]}"/></g>'

def journey_phone(t):
    b = f'<rect width="420" height="470" rx="24" fill="{t["bg"]}"/><path d="M46 0V470" stroke="{t["line"]}" stroke-width="20"/><path class="m" d="M46 0V470" stroke="{t["hot"]}" stroke-width="4" stroke-dasharray="2 14" stroke-linecap="round"/>'
    for i, (y, r, p) in enumerate(STOPS):
        cy = 56 + i * 88
        b += f'<circle cx="46" cy="{cy}" r="14" fill="{t["hot"] if i == 4 else t["card"]}" stroke="{t["ink"]}" stroke-width="5"/>'
        b += T(y, 82, cy + 9, 26, t["ink"], 800) + T(r, 160, cy - 2, 20, t["txt"], 600) + T(p, 160, cy + 22, 18, t["mut"], 400)
    return ".m{animation:m 1.6s linear infinite}@keyframes m{from{stroke-dashoffset:16}to{stroke-dashoffset:0}}", b

# ---------------------------------------------------------------- toolbox: two belts of tools
BELTS = [["Gemini", "LangGraph", "MCP", "LangChain", "Claude Code", "Ollama", "Vertex AI", "Cursor", "AI Studio", "GitHub Copilot"],
         ["Python", "PyTorch", "FastAPI", "Hugging Face", "TensorFlow", "Pandas", "Streamlit", "scikit-learn", "Flask", "OpenCV", "Firebase", "Vercel"]]
def text_width(s, size, w):
    gs = SETS.setdefault(w, FONT.getGlyphSet(location={"wght": w}))
    return sum(gs[CMAP[ord(c)]].width for c in s) * size / UPM

def toolbox(t, W):
    css, b = "", f'<defs><clipPath id="c"><rect width="{W}" height="176" rx="24"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="176" fill="{t["bg"]}"/>'
    for j, belt in enumerate(BELTS):
        x, row = 0, ""
        for i, name in enumerate(belt):
            w = text_width(name, 25, 600) + 44
            style = (i + j) % 3
            fill, ink, edge = [(t["hot"], "#0f1b3d", t["hot"]), (t["card"], t["ink"], t["line"]), (t["hot2"], "#0f1b3d", t["hot2"])][style]
            row += f'<rect x="{x+1:.0f}" y="1" width="{w:.0f}" height="54" rx="27" fill="{fill}" stroke="{edge}" stroke-width="2"/>' + T(name, x + 22, 37, 25, ink, 600)
            x += w + 12
        css += f".b{j}{{animation:b{j} {x/34:.0f}s linear infinite{' reverse' if j else ''}}}@keyframes b{j}{{to{{transform:translateX(-{x:.1f}px)}}}}"
        b += f'<g transform="translate(16 {24+j*72})"><g class="b{j}"><g id="r{j}">{row}</g><use href="#r{j}" x="{x:.1f}"/></g></g>'
    return css, b + "</g>"

# ---------------------------------------------------------------- event film strip
SHOTS = [("universe2", "GitHub Universe"), ("build", "Microsoft Build"), ("aws", "AWS Summit"), ("devfest", "GDG DevFest"),
         ("amd", "AMD AI DevDay"), ("agentic", "Agentic AI Day"), ("devcon", "AI DevCon India"), ("labs", "Google AI Labs")]
FILM = []
for slug, label in SHOTS:
    im = ImageOps.exif_transpose(Image.open(Path(sys.argv[3]) / f"{slug}.jpg")).convert("RGB")
    w = max(170, round(230 * im.width / im.height))
    im = ImageOps.fit(im, (round(w * 1.4), 322), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=70, method=6)
    FILM.append((w, label, base64.b64encode(buf.getvalue()).decode()))

def film(t, W):
    x, row = 0, ""
    for i, (w, label, data) in enumerate(FILM):
        row += f'<clipPath id="f{i}"><rect x="{x}" width="{w}" height="230" rx="14"/></clipPath><image href="data:image/webp;base64,{data}" x="{x}" width="{w}" height="230" clip-path="url(#f{i})"/>' + T(label, x + 2, 260, 19, t["ink"], 600)
        x += w + 16
    css = f".b{{animation:b {x/30:.0f}s linear infinite}}@keyframes b{{to{{transform:translateX(-{x}px)}}}}"
    return css, (f'<defs><clipPath id="c"><rect width="{W}" height="310" rx="24"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="310" fill="{t["bg"]}"/>'
                 f'<g transform="translate(20 22)"><g class="b"><g id="r">{row}</g><use href="#r" x="{x}"/></g></g></g>')

for m, t in THEMES.items():
    for name, w, h, title, (css, b) in [
        ("journey", 840, 320, "From web intern in 2023 to AI developer today", journey(t)),
        ("journey-phone", 420, 470, "From web intern in 2023 to AI developer today", journey_phone(t)),
        ("toolbox", 840, 176, "Tools I build with", toolbox(t, 840)),
        ("toolbox-phone", 420, 176, "Tools I build with", toolbox(t, 420)),
        ("events", 840, 310, "Photos from developer events", film(t, 840)),
        ("events-phone", 420, 310, "Photos from developer events", film(t, 420))]:
        save(f"{name}-{m}.svg", svg(w, h, title, css, b))
