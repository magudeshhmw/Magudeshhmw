"""Draws the README: one tall building, sliced into images that the README stacks without gaps.

Usage: python tools/build_art.py <Outfit.ttf> <portrait.webp> <event photos folder> <AudioFlow docs/images folder>
Needs: fonttools, pillow.
Text is converted to outlines so it looks the same everywhere. Motion stops for prefers-reduced-motion.
"""
import base64, io, math, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shell import C, SHELL_CSS, WALL, above, height, outer, room, shaft, slabs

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
im.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)))  # trim the pale cut-out fringe
im = im.resize((620, int(620 * PR)), Image.LANCZOS)
buf = io.BytesIO(); im.save(buf, "WEBP", quality=84, method=6)
PORTRAIT = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


# ================================================================ content
LINES = ["AI agents that plan, call tools and act.", "LLM apps that check their own answers.", "From idea to live, in days not months."]
STOPS = [  # year, role, place
    ("2023", "Web Intern", "Auro Tech Solutions"),
    ("2024", "ML Intern", "ABE Intelligence Group"),
    ("2024", "ML Intern", "Nura AI"),
    ("2026", "Gen AI App Dev Intern", "Zensar Technologies"),
    ("Now", "AI developer", "Agents, LLMs, MCP"),
]
BELTS = [["Gemini", "LangGraph", "MCP", "LangChain", "Claude Code", "Ollama", "Vertex AI", "Cursor", "AI Studio", "GitHub Copilot"],
         ["Python", "PyTorch", "FastAPI", "Hugging Face", "TensorFlow", "Pandas", "Streamlit", "scikit-learn", "Flask", "OpenCV", "Firebase", "Vercel"]]
def text_width(s, size, w):
    gs = SETS.setdefault(w, FONT.getGlyphSet(location={"wght": w}))
    return sum(gs[CMAP[ord(c)]].width for c in s) * size / UPM

SHOTS = [("universe2", "GitHub Universe"), ("build", "Microsoft Build"), ("aws", "AWS Summit"), ("devfest", "GDG DevFest"),
         ("amd", "AMD AI DevDay"), ("agentic", "Agentic AI Day"), ("devcon", "AI DevCon India"), ("labs", "Google AI Labs")]
FILM = []
for slug, label in SHOTS:
    im = ImageOps.exif_transpose(Image.open(Path(sys.argv[3]) / f"{slug}.jpg")).convert("RGB")
    w = max(170, round(230 * im.width / im.height))
    im = ImageOps.fit(im, (round(w * 1.4), 322), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=70, method=6)
    FILM.append((w, label, base64.b64encode(buf.getvalue()).decode()))

PASSES = [  # title, header, note, date (left empty when unknown)
    (["AI DevDay", "India"], "AMD", ["Open AI for", "developers"], "Aug 2026"),
    (["AI DevCon", "India"], "AI DevCon", ["Developers", "conference"], "Mar 2026"),
    (["Universe", "on the Road"], "GitHub", ["GitHub's", "road show"], "2026"),
    (["Microsoft", "Build"], "Microsoft", ["Asked on stage,", "won a prize"], "2026"),
    (["GDG", "DevFest"], "Google", ["At the", "Google office"], "2026"),
    (["AWS", "Summit"], "AWS", ["Cloud", "conference"], ""),
    (["AI Labs", "2025"], "Google Cloud", ["Hands-on", "with Gemini"], "Aug 2025"),
    (["Agentic", "AI Day"], "Google Cloud", ["Hackathon", "finalist"], "Jul 2025"),
    (["Cyber", "Horizon"], "Livewire", ["With", "TechConverge"], "2025"),
    (["AI Hack", "Day"], "Hackathon", ["Building", "with AI"], ""),
    (["Hexaware", "session"], "Hexaware", ["Company visit", "and session"], ""),
    (["Paytm", "office"], "Paytm", ["Company", "visit"], ""),
]
NAVY, CREAM, GREEN, COCOA = "#0f1b3d", "#fff6ea", "#2fa36b", "#7a4526"
BODY, EDGE = "#ff7a00", "#d95f00"


def shot(name, w, crop):  # a real AudioFlow screenshot, from the app's public repo
    im = Image.open(Path(sys.argv[4]) / f"{name}.png").convert("RGB"); im = im.crop((0, 0, im.width, crop))
    im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=80, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
APP_PC, APP_PHONE = shot("windows-home", 760, 640), shot("phone-pc-remote", 260, 900)

GOLD = '<linearGradient id="au" x2="1" y2="1"><stop stop-color="#ffe7a3"/><stop offset=".5" stop-color="#d9a441"/><stop offset="1" stop-color="#a8721c"/></linearGradient><linearGradient id="ma" x2="1" y2="0"><stop stop-color="#ffffff"/><stop offset=".6" stop-color="#e9e2d8"/><stop offset="1" stop-color="#c9beb0"/></linearGradient>'
def plinth(cx, y, w, h, veins=True):  # marble, lit from the left, with a brass lip
    v = f'<path d="M{cx-w*.3:.0f} {y+14}q14 {h*.4:.0f} -4 {h-16}M{cx+w*.12:.0f} {y+12}q-16 {h*.3:.0f} 6 {h-14}" fill="none" stroke="#b9ad9c" stroke-width="2"/>' if veins else ""
    return (f'<ellipse cx="{cx+8}" cy="{y+h}" rx="{w*.54:.0f}" ry="8" fill="#000" fill-opacity=".28"/><rect x="{cx-w/2}" y="{y}" width="{w}" height="{h}" fill="url(#ma)"/>{v}'
            f'<rect x="{cx-w/2-9}" y="{y-7}" width="{w+18}" height="14" rx="3" fill="url(#au)"/>')
def beam(cx, H, w, o):
    return f'<path d="M{cx-20} 34L{cx-w} {H}H{cx+w}L{cx+20} 34z" fill="#fff6d8" fill-opacity="{o}"/><rect x="{cx-22}" y="8" width="44" height="14" fill="#2a2320"/><path d="M{cx-18} 22h36l6 14h-48z" fill="url(#au)"/>'
def panels(x0, x1, y0, y1, n):  # wall mouldings
    w = (x1 - x0) / n
    return "".join(f'<rect x="{x0+q*w+12:.0f}" y="{y0}" width="{w-24:.0f}" height="{y1-y0}" fill="none" stroke="url(#au)" stroke-opacity=".45" stroke-width="2.5"/>' for q in range(n))
def floor_(x0, x1, y, h, m):
    return f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{h-y}" fill="{"#d8c7ae" if m == "light" else "#2c2030"}"/><path d="M{x0} {y}H{x1}" stroke="url(#au)" stroke-width="5"/>'

AGENTS = ["Wealth", "Tax", "Portfolio", "Simulation", "Coach", "AutoPilot"]
def vault(k):  # a safe with six agents in orbit around it
    b = f'<g transform="scale({k})"><rect x="-116" y="-112" width="244" height="236" rx="22" fill="#000" fill-opacity=".28"/><rect x="-122" y="-120" width="244" height="236" rx="22" fill="#2b3338"/><rect x="-122" y="-120" width="244" height="236" rx="22" fill="none" stroke="url(#au)" stroke-width="7"/><rect x="-96" y="116" width="40" height="16" fill="#1a2023"/><rect x="56" y="116" width="40" height="16" fill="#1a2023"/>'
    b += '<circle cy="-2" r="92" fill="#3c474d"/><circle cy="-2" r="92" fill="none" stroke="#59676e" stroke-width="6"/>' + "".join(f'<circle cx="{80*math.cos(a*math.pi/6):.0f}" cy="{80*math.sin(a*math.pi/6)-2:.0f}" r="4.5" fill="url(#au)"/>' for a in range(12))
    b += '<g class="wh" style="transform-origin:0 -2px"><path d="M0 -56V52M-54 -2H54M-38 -40L38 36M38 -40L-38 36" stroke="url(#au)" stroke-width="9" stroke-linecap="round"/><circle cy="-2" r="42" fill="none" stroke="#d9a441" stroke-width="9"/></g><circle cy="-2" r="21" fill="url(#au)"/>' + '<path d="M-9 -14H9M-9 -7H9M-9 -14H-3a7.5 7.5 0 0 1 0 14H-9L5 12" fill="none" stroke="#2a1a05" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return b
def gem():  # four lines of reasoning, one agreed answer
    b = "".join(f'<path class="v" style="animation-delay:-{i*.35:.2f}s" d="M-104 {y}Q-60 {y} -34 -84" fill="none" stroke="{"#ffc24a" if i != 2 else "#b98a92"}" stroke-width="5" stroke-linecap="round"/><circle cx="-108" cy="{y}" r="8" fill="{"#ffc24a" if i != 2 else "#b98a92"}"/>' for i, y in enumerate([-160, -112, -64, -16]))
    b += '<g class="gm"><path d="M-40 -100L-18 -132H32L54 -100L7 -28z" fill="#7fd0ff"/><path d="M-40 -100L-18 -132L-8 -100z" fill="#d6f0ff"/><path d="M-18 -132H32L22 -100H-8z" fill="#aee2ff"/><path d="M32 -132L54 -100H22z" fill="#5fb6ee"/><path d="M-40 -100H-8L7 -28z" fill="#9ddaff"/><path d="M22 -100H54L7 -28z" fill="#3f93d1"/></g>'
    return b + '<circle cx="84" cy="-84" r="25" fill="url(#au)"/><path d="M73 -84l8 9 15-18" fill="none" stroke="#2a1a05" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
def eye():  # a watchful eye that starts to close, until the alarm rings
    b = '<path d="M-100 -84C-62 -146 62 -146 100 -84C62 -22 -62 -22 -100 -84z" fill="#fffaf0"/><clipPath id="ey"><path d="M-100 -84C-62 -146 62 -146 100 -84C62 -22 -62 -22 -100 -84z"/></clipPath><g clip-path="url(#ey)"><circle cy="-84" r="42" fill="#2fa36b"/><circle cy="-84" r="42" fill="none" stroke="#1d6b46" stroke-width="7"/><circle cy="-84" r="19" fill="#14100c"/><circle cx="-13" cy="-98" r="8" fill="#fff"/><rect class="li" x="-104" y="-150" width="208" height="70" fill="#d99a6c"/></g>'
    b += '<path d="M-100 -84C-62 -146 62 -146 100 -84C62 -22 -62 -22 -100 -84z" fill="none" stroke="url(#au)" stroke-width="7"/><path d="M-112 -132v-24h24M112 -132v-24h-24M-112 -36v24h24M112 -36v24h-24" fill="none" stroke="#ffc24a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path class="sc" d="M-94 -84H94" stroke="#ff5e3a" stroke-width="3"/>'
    return b + '<g class="be" style="transform-origin:78px -166px"><path d="M56 -138c8-6 6-16 8-26a15 15 0 0 1 30 0c2 10 0 20 8 26z" fill="url(#au)"/><circle cx="79" cy="-133" r="6" fill="#a8721c"/></g>'

# ================================================================ helpers
def fit(text, room_, w=800):
    return room_ * 100 / text_width(text, 100, w)
def shade(x, y, w, h, r=0, o=".16"):  # flat shadow, light always comes from the upper left
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#0f1b3d" fill-opacity="{o}"/>'
def plate(text, x, y, size, m):  # the sign that names a floor
    w = text_width(text, size, 700) + size * 1.3; h = size * 1.75
    return shade(x + 4, y + 5, round(w), round(h), 6, ".22") + f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="6" fill="{CREAM}"/>' + T(text, x + size * .65, y + size * 1.2, size, NAVY, 700)
def emit(name, small, m, w, h, title, css, b):
    save(f"{name}{'-phone' if small else ''}-{m}.svg", svg(w, h, title, SHELL_CSS + css, b))

for m in ("light", "dark"):
    t = C[m]; night = m == "dark"
    for small in (False, True):
        W = 420 if small else 840; R = 52 if small else 98; IN = W - (5 if small else 10); MID = (R + IN) / 2
        H = lambda n: height(n, small)
        Y = lambda n: above(n, small)

        # -------------------------------------------------------- roof
        h = H("roof"); sky = ("#16235a", "#3b2a66") if night else ("#6fb4ff", "#ffe0b5")
        b = f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient><linearGradient id="sun" x2=".6" y2="1"><stop stop-color="#ffd76a"/><stop offset="1" stop-color="#ff7a00"/></linearGradient><clipPath id="c"><path d="M0 {h}V26A26 26 0 0 1 26 0H{W-26}A26 26 0 0 1 {W} 26V{h}z"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="url(#sky)"/>'
        sx, sy, sr = (222, 392, 142) if small else (686, 262, 150)
        if night: b += "".join(f'<circle class="tw" style="animation-delay:-{i*.7:.1f}s" cx="{(i*137+30)%W}" cy="{(i*61+14)%(h*.6):.0f}" r="{1.4+i%3*.7:.1f}" fill="#fff6ea"/>' for i in range(26))
        b += f'<circle cx="{sx}" cy="{sy}" r="{sr+34}" fill="#ffc24a" fill-opacity=".22"/><circle class="su" style="transform-origin:{sx}px {sy}px" cx="{sx}" cy="{sy}" r="{sr}" fill="url(#sun)"/>'
        far, near = ("#2c2c6b", "#22235a") if night else ("#c9d3f0", "#a9bbe8")
        for col, base, step, seed in [(far, 150, 46, 5), (near, 96, 62, 11)]:
            for i in range(W // step + 1):
                bh = base + (i * seed * 17) % 70; bx = i * step
                b += f'<path d="M{bx} {h}V{h-bh}h{step-6}V{h}z" fill="{col}"/>'
                if night: b += "".join(f'<rect x="{bx+9+k%2*16}" y="{h-bh+12+k//2*20}" width="8" height="10" fill="#ffc24a" fill-opacity="{.75 if (i+k*seed)%3==0 else .12}"/>' for k in range(6))
        cl = "#4a4a8c" if night else "#ffffff"
        for i, (cx, cy, k) in enumerate([(70, 34, .8), (330, 30, .55)] if small else [(90, 40, 1), (470, 34, .7), (770, 60, .85)]):
            b += f'<g class="cl" style="animation-delay:-{i*7}s"><path transform="translate({cx} {cy}) scale({k})" d="M-50 16a16 16 0 0 1 6-31 26 26 0 0 1 48-8 20 20 0 0 1 32 11 15 15 0 0 1 4 28z" fill="{cl}" fill-opacity=".85"/></g>'
        # billboard on its posts
        bx, by, bw, bh = (20, 52, 380, 168) if small else (30, 112, 520, 238)
        post = t["slab"]
        if not small:
            b += f'<path d="M{bx+70} {by+bh}V{h}M{bx+bw-90} {by+bh}V{h}M{bx+70} {by+bh+10}L{bx+bw-90} {h}M{bx+bw-90} {by+bh+10}L{bx+70} {h}" stroke="{post}" stroke-width="9"/>'
        else:
            b += f'<path d="M44 {by+bh}V{h}M376 {by+bh}V{h}" stroke="{post}" stroke-width="8"/>'
        b += shade(bx + 10, by + 12, bw, bh, 12, ".25") + f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{BODY}"/><path d="M{bx+12} {by}H{bx+bw-12}a12 12 0 0 1 12 12v0H{bx}a12 12 0 0 1 12-12z" fill="#ff9a3c"/>'
        name = "Magudeshwaran H"
        if small:
            b += T("Hello, I'm", 210, by + 40, 20, NAVY, 600, "middle") + T(name, 210, by + 86, fit(name, 340), CREAM, 800, "middle") + T("AI developer & vibe coder", 210, by + 116, 22, NAVY, 700, "middle")
            b += f'<path d="M{bx} {by+130}H{bx+bw}V{by+bh-12}a12 12 0 0 1-12 12H{bx+12}a12 12 0 0 1-12-12z" fill="{NAVY}"/>' + "".join(f'<g class="l l{i}">{T(s, 210, by+155, 17.5, "#ffd76a", 600, "middle")}</g>' for i, s in enumerate(LINES))
        else:
            b += T("Hello, I'm", bx + 28, by + 52, 27, NAVY, 600) + T(name, bx + 25, by + 118, fit(name, 468), CREAM, 800) + T("AI developer & vibe coder", bx + 28, by + 160, 30, NAVY, 700)
            b += f'<path d="M{bx} {by+184}H{bx+bw}V{by+bh-12}a12 12 0 0 1-12 12H{bx+12}a12 12 0 0 1-12-12z" fill="{NAVY}"/>' + "".join(f'<g class="l l{i}">{T(s, bx+28, by+219, 23, "#ffd76a", 600)}</g>' for i, s in enumerate(LINES))
            for x in (bx + 90, bx + 260, bx + 430): b += f'<path d="M{x} {by}v-16h26" fill="none" stroke="{post}" stroke-width="5"/><path d="M{x+18} {by-24}h22l8 14h-38z" fill="{post}"/>'
        pw, px, py = (300, 72, 232) if small else (330, 520, 52)
        b += f'<image href="{PORTRAIT}" x="{px}" y="{py}" width="{pw}" height="{pw*PR:.0f}"/>'
        # parapet, with the lift's winding gear
        b += f'<path d="M0 {h}V{h-46}H{W}V{h}z" fill="{WALL[m]["corridor"]}"/><path d="M0 {h-46}H{W}v16H0z" fill="{t["slab"]}"/>' + "".join(f'<path d="M{x} {h-30}v22" stroke="{t["slab"]}" stroke-opacity=".18" stroke-width="4"/>' for x in range(28, W, 42))
        # the rooftop cat: strolls the ledge, stops to look at you, walks on
        fur, lit = ("#17191d", "#ffc24a") if not night else ("#0a0d1c", "#ffe066"); ck = .72 if small else 1
        cat = f'<path class="ta" style="transform-origin:-26px -24px" d="M-26 -24C-44 -26 -46 -44 -36 -54" fill="none" stroke="{fur}" stroke-width="7" stroke-linecap="round"/>'
        cat += "".join(f'<path class="lg{q%2}" style="transform-origin:{x}px -16px" d="M{x} -16V-2" stroke="{fur}" stroke-width="7" stroke-linecap="round"/>' for q, x in enumerate((-22, -13, 12, 21)))
        cat += f'<rect x="-31" y="-35" width="60" height="23" rx="11" fill="{fur}"/><path d="M18 -52l3-14 10 8h6l10-8 3 14a16 15 0 1 1-32 0z" fill="{fur}"/><g class="ey"><circle cx="28" cy="-47" r="3.4" fill="{lit}"/><circle cx="40" cy="-47" r="3.4" fill="{lit}"/></g><path d="M20 -33q12 6 24 -1" stroke="#ff7a00" stroke-width="5" fill="none" stroke-linecap="round"/><circle cx="33" cy="-28" r="4" fill="#ffc24a"/>'
        b += f'<g class="ct"><g transform="translate(0 {h-45}) scale({ck})">{cat}</g></g>'
        catcss = f".ct{{transform:translateX({W*.36:.0f}px);animation:ct 26s linear infinite}}@keyframes ct{{0%{{transform:translateX(-70px)}}22%,42%{{transform:translateX({W*.36:.0f}px)}}78%,100%{{transform:translateX({W+70}px)}}}}.lg0,.lg1{{animation:lg .5s ease-in-out infinite alternate}}.lg1{{animation-direction:alternate-reverse}}@keyframes lg{{from{{transform:rotate(-16deg)}}to{{transform:rotate(16deg)}}}}.ta{{animation:ta 1.8s ease-in-out infinite alternate}}@keyframes ta{{to{{transform:rotate(-20deg)}}}}.ey{{animation:ey 4s infinite;transform-origin:0 -47px}}@keyframes ey{{0%,92%,100%{{transform:none}}96%{{transform:scaleY(.1)}}}}"
        b += slabs(W, h, m, top=False) + "</g>"
        emit("roof", small, m, W, h, "Magudeshwaran H, AI developer and vibe coder", """
.l{opacity:0;animation:l 12s infinite}.l0{opacity:1}.l1{animation-delay:4s}.l2{animation-delay:8s}@keyframes l{0%{opacity:0;transform:translateY(8px)}4%,30%{opacity:1;transform:none}34%,100%{opacity:0;transform:translateY(-8px)}}
.su{animation:su 6s ease-in-out infinite}@keyframes su{50%{transform:scale(1.03)}}.cl{animation:cl 16s ease-in-out infinite alternate}@keyframes cl{to{transform:translateX(34px)}}.tw{animation:tw 3s infinite}@keyframes tw{50%{opacity:.25}}""" + catcss, b)

        # -------------------------------------------------------- corridor: a lift slice, then four doors
        h = H("corridor"); sw = W * .12; dw = W * .22; wall = WALL[m]["corridor"]; lo = "#ffac1f" if not night else "#211b45"
        lift = lambda name, hh, top, bottom, key: emit(f"lift-{name}", small, m, round(sw, 1), hh, "The lift", "", f'<rect width="{sw+1}" height="{hh}" fill="{WALL[m][key]}"/>' + (f'<path d="M0 {hh*.74:.0f}H{sw+1}V{hh}H0z" fill="{lo}"/>' if key == "corridor" else "") + shaft(hh, Y(name), m, small) + slabs(sw, hh, m, True, True))
        lift("corridor", h, True, True, "corridor")
        for i, (slug, label, col, icon) in enumerate([
            ("portfolio", "Portfolio", "#3d7bff", "M-20 -13h40v26h-40zM-28 21h56M-6 -4l-6 5 6 5M6 -4l6 5-6 5"),
            ("linkedin", "LinkedIn", "#ff5e3a", "M-15 -2v18M-15 -14v1M-3 16V-2M-3 7c0-12 18-12 18 0v9"),
            ("photos", "Photos", "#2fa36b", "M-22 -9h10l5-8h14l5 8h10v26h-44zM8 4a8 8 0 1 0-16 0a8 8 0 1 0 16 0"),
            ("hello", "Say hello", "#7a4526", "M-22 -14h44v28h-24l-12 10v-10h-8zM-10 0h.1M0 0h.1M10 0h.1")]):
            k = .5 if small else 1; cx = dw / 2; dh = 214 * k + (10 if small else 0); dww = 128 * k + (6 if small else 0); x = cx - dww / 2; y = h - 8 - dh
            b = f'<rect x="-1" width="{dw+2}" height="{h}" fill="{wall}"/><rect x="-1" y="{h*.74:.0f}" width="{dw+2}" height="{h}" fill="{lo}"/>'
            b += f'<rect x="{x-8*k-3}" y="{y-8*k-3}" width="{dww+16*k+6}" height="{dh+20}" fill="{t["slab"]}"/><rect x="{x}" y="{y}" width="{dww}" height="{dh}" fill="#ffe9a8"/>'
            b += f'<g class="dr" style="transform-origin:{x}px 0;animation-delay:-{i*2.2}s"><rect x="{x}" y="{y}" width="{dww}" height="{dh}" fill="{col}"/><path d="M{x+dww*.72} {y}h{dww*.28}v{dh}h-{dww*.28}z" fill="#0f1b3d" fill-opacity=".14"/><circle cx="{x+dww-13*k-3}" cy="{y+dh*.6}" r="{6*k+1}" fill="#ffc24a"/><g transform="translate({cx-2} {y+dh*.32}) scale({1.25*k+.1})"><circle r="38" fill="{CREAM}"/><path d="{icon}" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
            fs = 17.5 if small else 27; pw_ = text_width(label, fs, 700) + (10 if small else 28); ph = fs * 1.6; pyy = y - 8 * k - 3 - ph - (7 if small else 9)
            b += f'<rect x="{cx-pw_/2:.0f}" y="{pyy:.0f}" width="{pw_:.0f}" height="{ph:.0f}" rx="5" fill="{CREAM}"/>' + T(label, cx, pyy + ph * .7, fs, NAVY, 700, "middle")
            if i == 3: b += f'<rect x="{dw-(5 if small else 10)}" width="12" height="{h}" fill="{t["slab"]}"/>'
            emit(f"door-{slug}", small, m, round(dw, 1), h, label, ".dr{animation:dr 8.8s ease-in-out infinite}@keyframes dr{0%,12%,100%{transform:none}4%,8%{transform:scaleX(.8)}}", b + slabs(dw, h, m))

        # -------------------------------------------------------- showroom, hall one: AudioFlow, with the real app on show
        h = H("audioflow"); fl = h - (52 if small else 64); b = f"<defs>{GOLD}</defs>" + room(W, h, Y("audioflow"), m, "audioflow", small) + panels(R, IN, 76 if small else 84, fl - 18, 2 if small else 3)
        cx = MID if small else 612; b += beam(int(cx), h, 170 if small else 205, ".55" if not night else ".12") + floor_(R, IN, fl, h, m)
        lw = 250 if small else 322; lh = lw * 640 / 1100; lx = cx - lw / 2 - (18 if small else 20); ly = fl - lh - (62 if small else 92)
        b += plinth(cx, fl - (36 if small else 58), 310 if small else 392, 42 if small else 72)
        base = fl - (43 if small else 65)
        b += f'<rect x="{lx-9:.0f}" y="{ly-9:.0f}" width="{lw+18}" height="{lh+20:.0f}" rx="12" fill="#17191d"/><clipPath id="s1"><rect x="{lx:.0f}" y="{ly:.0f}" width="{lw}" height="{lh:.0f}" rx="3"/></clipPath><image clip-path="url(#s1)" href="{APP_PC}" x="{lx:.0f}" y="{ly:.0f}" width="{lw}" height="{lh:.0f}"/><path d="M{lx-34:.0f} {base}l14 -14H{lx+lw+20:.0f}l14 14z" fill="#aab0ba"/><rect x="{lx-34:.0f}" y="{base-3}" width="{lw+68}" height="6" rx="3" fill="#7d848f"/>'
        pw_ = 66 if small else 88; phh = pw_ * 900 / 432; px = lx + lw - (14 if small else 22); py = base - phh - 8
        b += f'<rect x="{px-5:.0f}" y="{py-5:.0f}" width="{pw_+10}" height="{phh+10:.0f}" rx="13" fill="#17191d"/><clipPath id="s2"><rect x="{px:.0f}" y="{py:.0f}" width="{pw_}" height="{phh:.0f}" rx="9"/></clipPath><image clip-path="url(#s2)" href="{APP_PHONE}" x="{px:.0f}" y="{py:.0f}" width="{pw_}" height="{phh:.0f}"/>'
        ink, mut = ("#2a1a12", "#6a5446") if not night else (CREAM, "#d5c7e0"); tech = "#96600f" if not night else "#ffc24a"
        if small:
            b += T("AudioFlow", MID, 118, 48, ink, 800, "middle") + T("One PC. Every speaker. In sync.", MID, 148, 21, ink, 700, "middle") + T("Mic-measured timing, drift correction,", MID, 176, 18, mut, 600, "middle") + T("and your phone as the remote.", MID, 198, 18, mut, 600, "middle") + T("C#, .NET, Kotlin", MID, 224, 18, tech, 700, "middle")
        else:
            b += T("AudioFlow", 124, 158, 50, ink, 800) + T("One PC. Every speaker.", 126, 196, 23, ink, 700) + T("In sync.", 126, 224, 23, ink, 700)
            b += "".join(T(s_, 126, 262 + q * 24, 18, mut, 600) for q, s_ in enumerate(["Mic-measured timing,", "clock-drift correction,", "phone as the remote."])) + T("C#, .NET, Kotlin", 126, 344, 19, tech, 700)
        b += plate("The showroom", R + 16, 20, 21 if small else 26, m)
        emit("show-audioflow", small, m, W, h, "AudioFlow. One PC, every speaker, in sync.", "", b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- hall two: PentAiGen, a vault run by agents
        h = H("pentaigen"); fl = h - (46 if small else 64); b = f"<defs>{GOLD}</defs>" + room(W, h, Y("pentaigen"), m, "pentaigen", small) + panels(R, IN, 30, fl - 18, 2 if small else 3)
        cx = MID if small else 300; cy = 350 if small else 214; k = .7 if small else .84; rx, ry = (128, 112) if small else (146, 146)
        b += beam(int(cx), h, 165 if small else 190, ".16") + floor_(R, IN, fl, h, m) + plinth(cx, cy + 132 * k + 7, 200 if small else 250, fl - cy - 132 * k + 4)
        b += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="url(#au)" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/><g transform="translate({cx} {cy})">{vault(k)}</g>'
        spots = [(-1, -.62), (1, -.62), (-1.0, .02), (1.0, .02), (-1, .64), (1, .64)]
        for q, (ag, (ax, ay_)) in enumerate(zip(AGENTS, spots)):
            fs = 16 if small else 18; tw = text_width(ag, fs, 700) + 20; ex, ey = cx + ax * rx * (.98 if small else 1), cy + ay_ * ry
            b += f'<g class="ag" style="animation-delay:-{q*.7:.1f}s"><rect x="{ex-tw/2+3:.0f}" y="{ey-fs+3:.0f}" width="{tw:.0f}" height="{fs*1.75:.0f}" rx="{fs*.87:.0f}" fill="#000" fill-opacity=".25"/><rect x="{ex-tw/2:.0f}" y="{ey-fs:.0f}" width="{tw:.0f}" height="{fs*1.75:.0f}" rx="{fs*.87:.0f}" fill="{CREAM}"/>{T(ag, ex, ey+fs*.25, fs, "#0a3f33", 700, "middle")}</g>'
        if small:
            b += T("PentAiGen", MID, 72, 48, CREAM, 800, "middle") + T("A team of AI agents for your money.", MID, 104, 20.5, "#ffe7a3", 700, "middle") + T("They share what they know.", MID, 131, 18, CREAM, 600, "middle") + T("Gemini, Google ADK, MCP", MID, 158, 18, "#ffc24a", 700, "middle")
        else:
            b += T("PentAiGen", 524, 150, 50, CREAM, 800) + T("A team of AI agents", 526, 190, 24, "#ffe7a3", 700) + T("for your money.", 526, 219, 24, "#ffe7a3", 700)
            b += "".join(T(s_, 526, 257 + q * 24, 18.5, CREAM, 600) for q, s_ in enumerate(["They share what they know,", "then advise you as one."])) + T("Gemini, Google ADK, MCP", 526, 320, 19, "#ffc24a", 700)
        emit("show-pentaigen", small, m, W, h, "PentAiGen. A team of AI agents for your money.", ".wh{animation:wh 9s cubic-bezier(.5,0,.3,1) infinite}@keyframes wh{0%{transform:none}30%,50%{transform:rotate(180deg)}80%,100%{transform:rotate(0)}}.ag{animation:ag 4.2s ease-in-out infinite}@keyframes ag{50%{transform:translateY(-7px)}}", b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- hall three: two smaller pieces side by side
        h = H("pair"); lift("pair", h, True, True, "pair"); cw = W * .44; fl = h - (30 if small else 52)
        for q, (slug, name, l1, l2, tc, art) in enumerate([("aletheia", "Aletheia", "Reasons four ways,", "votes on one answer.", "Gemma 2, LoRA, JAX", gem()), ("sleepguard", "SleepGuard AI", "Catches drowsiness", "live, from a webcam.", "Google ADK, MediaPipe", eye())]):
            cx = cw / 2 - (4 if q else 0); k = .6 if small else 1.02; py = 178 if small else 256
            b = f'<defs>{GOLD}</defs><rect x="-1" width="{cw+2:.1f}" height="{h}" fill="{WALL[m]["pair"]}"/>' + panels(4, cw - 8, 28 if small else 34, fl - 12, 1) + beam(int(cx), h, 84 if small else 150, ".15") + floor_(-2, cw + 2, fl, h, m)
            b += plinth(cx, py, 164 if small else 312, fl - py + 6, False)
            b += f'<g transform="translate({cx:.0f} {py-6}) scale({k})">{art}</g>'
            ts = lambda s_, size, w: min(size, fit(s_, 158 if small else 292, w))
            y_ = py + (30 if small else 44)
            b += T(name, cx, y_, ts(name, 25 if small else 35, 800), "#2a1a12", 800, "middle") + T(l1, cx, y_ + (21 if small else 29), ts(l1, 17 if small else 20, 600), "#4e3d33", 600, "middle") + T(l2, cx, y_ + (40 if small else 53), ts(l2, 17 if small else 20, 600), "#4e3d33", 600, "middle") + T(tc, cx, y_ + (62 if small else 82), ts(tc, 15.5 if small else 18, 700), "#96600f", 700, "middle")
            if q: b += f'<rect x="{cw-(5 if small else 10):.1f}" width="12" height="{h}" fill="{t["slab"]}"/>'
            emit(f"show-{slug}", small, m, round(cw, 1), h, f"{name}. {l1} {l2}", ".v{stroke-dasharray:120;animation:v 4s ease-in-out infinite}@keyframes v{0%{stroke-dashoffset:120}40%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-120}}.gm{animation:gm 4s ease-in-out infinite}@keyframes gm{50%{transform:translateY(-8px)}}.li{transform:translateY(-62px);animation:li 6s ease-in-out infinite}@keyframes li{0%,30%{transform:translateY(-62px)}60%,72%{transform:translateY(6px)}80%,100%{transform:translateY(-62px)}}.be{animation:be 6s infinite}@keyframes be{0%,66%,92%,100%{transform:none}69%,75%,81%,87%{transform:rotate(16deg)}72%,78%,84%,90%{transform:rotate(-16deg)}}.sc{animation:sc 3s ease-in-out infinite}@keyframes sc{0%,100%{transform:translateY(-44px)}50%{transform:translateY(44px)}}", b + slabs(cw, h, m))

        # -------------------------------------------------------- staircase: each step is a chapter, newest on top
        h = H("stairs"); sh = 76 if small else 70; y_ = h - 8
        b = room(W, h, Y("stairs"), m, "stairs", small, [IN - 200] if not small else [])
        tones = ["#3d7bff", "#2fa36b", "#ffc24a", "#ff5e3a", "#ff7a00"]; hop = []
        for i, (yr, role, place) in enumerate(STOPS):
            x = R + i * (17 if small else 82); top = y_ - (i + 1) * sh
            b += f'<rect x="{x}" y="{top}" width="{IN-x}" height="{sh+1}" fill="{tones[i]}"/><rect x="{x}" y="{top}" width="{IN-x}" height="9" fill="{CREAM}"/><rect x="{x}" y="{top+9}" width="{IN-x}" height="7" fill="#0f1b3d" fill-opacity=".18"/>'
            hop.append((x + (10 if small else 40), top))
            if small: b += T(yr, x + 14, top + 47, 22, NAVY, 800) + T(role, x + 82, top + 40, min(20, fit(role, IN - x - 90, 700)), NAVY, 700) + T(place, x + 82, top + 62, 17, NAVY, 600)
            else: b += T(yr, x + 20, top + 50, 29, NAVY, 800) + T(role, x + 108, top + 38, 22, NAVY, 700) + T(place, x + 108, top + 59, 17.5, NAVY, 600)
        fx, fy = IN - (40 if small else 90), hop[-1][1]
        b += f'<path d="M{fx} {fy}v-74" stroke="{t["ink"]}" stroke-width="5" stroke-linecap="round"/><path class="fl" style="transform-origin:{fx}px 0" d="M{fx} {fy-72}h-46l10 14-10 14h46z" fill="{BODY}"/>'
        x0, y0 = hop[-1]
        kf = "".join(f"{i*18}%,{i*18+12}%{{transform:translate({x-x0}px,{y-y0}px)}}{i*18+15}%{{transform:translate({x-x0+(8 if small else 40)}px,{y-y0-sh-24}px)}}" for i, (x, y) in enumerate(hop[:-1]))
        kk = .8 if small else 1.1
        b += f'<g class="hp"><g transform="translate({x0} {y0}) scale({kk})"><path d="M-5 0v-16M7 0v-16" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M-13 -14v-20a14 14 0 0 1 28 0v20z" fill="#8fc0ff"/><circle cx="1" cy="-59" r="14" fill="#c98a5e"/><path d="M-14 -58a15 15 0 0 1 30 -2c-8 0-13-4-16-8-3 5-8 9-14 10z" fill="#17110d"/><path d="M-3 -58h.1M9 -58h.1" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/></g></g>'
        b += plate("Five steps to here", R + 16, 24, 21 if small else 26, m)
        emit("stairs", small, m, W, h, "Five steps to here", f".hp{{animation:hp 11s cubic-bezier(.4,0,.3,1) infinite}}@keyframes hp{{{kf}72%,96%{{transform:none}}}}.fl{{animation:fl 1.6s ease-in-out infinite alternate}}@keyframes fl{{to{{transform:skewY(6deg)}}}}", b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- workshop: tools ride past on two belts
        h = H("workshop"); css = ""; b = f'<clipPath id="rm"><rect x="{R}" width="{IN-R}" height="{h}"/></clipPath>' + room(W, h, Y("workshop"), m, "workshop", small, [])
        b += f'<g clip-path="url(#rm)">'
        for j, belt in enumerate(BELTS):
            fs, bhh = (22, 48) if small else (25, 58); x, row = 0, ""; yb = (134 if small else 142) + j * (92 if small else 106)
            for i, name in enumerate(belt):
                w = round(text_width(name, fs, 700) + 36); up = 0 if (i + j) % 3 else 6
                col = ["#ffc24a", CREAM, "#7ba5ff"][(i + j) % 3]
                row += f'<g transform="translate({x} {-bhh-up})"><rect width="{w}" height="{bhh+up}" rx="4" fill="{col}"/><path d="M{w-12} 0h8a4 4 0 0 1 4 4v{bhh+up-8}a4 4 0 0 1-4 4h-8z" fill="#0f1b3d" fill-opacity=".18"/><path d="M0 9H{w}" stroke="#0f1b3d" stroke-opacity=".16" stroke-width="4"/>{T(name, 13, bhh*.72+up/2, fs, NAVY, 700)}</g>'
                x += w + 18
            css += f".b{j}{{animation:b{j} {x/36:.0f}s linear infinite{' reverse' if j else ''}}}@keyframes b{j}{{to{{transform:translateX(-{x}px)}}}}"
            b += f'<g transform="translate({R+14} {yb})"><g class="b{j}"><g id="r{j}">{row}</g><use href="#r{j}" x="{x}"/></g></g><rect x="{R}" y="{yb}" width="{IN-R}" height="20" fill="{NAVY}"/><path class="bl{j}" d="M{R-40} {yb+4}H{W+40}" stroke="{BODY}" stroke-width="4" stroke-dasharray="18 14"/>'
            b += "".join(f'<circle cx="{q}" cy="{yb+13}" r="5" fill="#7f93d6"/>' for q in range(R + 16, int(IN), 34))
            css += f".bl{j}{{animation:bl{j} .9s linear infinite{' reverse' if j else ''}}}@keyframes bl{j}{{to{{stroke-dashoffset:32}}}}"
        b += "</g>" + plate("Tools on my belt", R + 16, 24, 21 if small else 26, m)
        emit("workshop", small, m, W, h, "Tools on my belt", css, b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- cloakroom: event passes on hooks
        h = H("cloak"); cols = 3 if small else 6; b = room(W, h, Y("cloak"), m, "cloak", small, []); k = .9 if small else .9; step = (IN - R) / cols
        for i, (title, tag, who, when) in enumerate(PASSES):
            r_ = i // cols; cx, top = R + step * (i % cols + .5), 80 + r_ * (258 if small else 250)
            head = ["#ff7a00", "#ffc24a", "#7ba5ff"][(i + r_) % 3]
            g = f'<path d="M-15 0L-3 50M15 0L3 50" stroke="{head}" stroke-width="7"/><rect x="-7" y="44" width="14" height="18" rx="4" fill="#4a5578"/>'
            g += f'<rect x="-55" y="66" width="120" height="180" rx="12" fill="#0f1b3d" fill-opacity=".18"/><rect x="-60" y="60" width="120" height="180" rx="12" fill="{CREAM if night else "#ffffff"}"/><path d="M-60 108V72a12 12 0 0 1 12-12h96a12 12 0 0 1 12 12v36z" fill="{head}"/><rect x="-14" y="67" width="28" height="6" rx="3" fill="{NAVY}" fill-opacity=".5"/>'
            g += T(tag, 0, 97, 17, NAVY, 700, "middle") + T(title[0], 0, 137, 17.5, NAVY, 800, "middle") + T(title[1], 0, 158, 17.5, NAVY, 800, "middle") + T(who[0], 0, 185, 15.5, "#4a5578", 600, "middle") + T(who[1], 0, 203, 15.5, "#4a5578", 600, "middle") + (T(when, 0, 228, 16, "#b84a00", 700, "middle") if when else "")
            b += f'<g transform="translate({cx:.0f} {top}) scale({k})"><g class="s" style="animation-delay:-{i*.9:.1f}s;animation-duration:{4.2+i%3*.7:.1f}s">{g}</g></g>'
        for r_ in range(len(PASSES) // cols):
            b += f'<rect x="{R}" y="{72+r_*(258 if small else 250)}" width="{IN-R}" height="10" fill="{t["slab"]}"/>'
        b += plate("Events I've attended", R + 16, 20, 21 if small else 26, m)
        emit("cloak", small, m, W, h, "Events I have attended", ".s{animation:s 4.5s ease-in-out infinite alternate}@keyframes s{from{transform:rotate(-1.6deg)}to{transform:rotate(1.6deg)}}", b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- cinema: event photos on the big screen
        h = H("cinema"); b = room(W, h, Y("cinema"), m, "cinema", small, []); x0, x1 = R + (12 if small else 34), IN - (12 if small else 34); y0, y1 = (70, 270) if small else (80, 340)
        cur = "#a8330a" if not night else "#4d1d3f"
        b += "".join(f'<path d="M{x} 0h13V{h}h-13z" fill="{cur}" fill-opacity=".55"/>' for x in range(R, int(IN), 26))
        b += f'<rect x="{x0-9}" y="{y0-9}" width="{x1-x0+18}" height="{y1-y0+18}" rx="8" fill="{NAVY}"/><clipPath id="sc"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="3"/></clipPath><g clip-path="url(#sc)"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{CREAM}"/>'
        x, row, k = 0, "", (y1 - y0) / 260 * .87
        for i, (w, label, data) in enumerate(FILM):
            row += f'<image href="data:image/webp;base64,{data}" x="{x}" width="{w}" height="230" preserveAspectRatio="xMidYMid slice"/>' + T(label, x + 4, 258, 23, NAVY, 700)
            x += w + 14
        b += f'<g transform="translate({x0+8} {y0+8}) scale({k:.3f})"><g class="fm"><g id="fr">{row}</g><use href="#fr" x="{x}"/></g></g></g>'
        n = 6 if small else 11; seat = NAVY if not night else "#6a3a6e"
        for q in range(n):  # the audience
            cx = R + (q + .5) * (IN - R) / n; hr = (15, 17, 14)[q % 3] * (1 if small else 1.15); yy = h - (46 if small else 50)
            b += f'<g class="au" style="animation-delay:-{q*.8:.1f}s"><path d="M{cx-26} {h}v-14a26 24 0 0 1 52 0v14z" fill="{seat}"/><circle cx="{cx}" cy="{yy}" r="{hr:.0f}" fill="{seat}"/>' + (f'<circle cx="{cx+hr*.9:.0f}" cy="{yy-hr*.8:.0f}" r="7" fill="{seat}"/>' if q % 4 == 1 else "") + "</g>"
        b += plate("Now showing: me, out there", R + 16, 18, 21 if small else 26, m)
        emit("cinema", small, m, W, h, "Photos from developer events", f".fm{{animation:fm {x/32:.0f}s linear infinite}}@keyframes fm{{to{{transform:translateX(-{x}px)}}}}.au{{animation:au 4s ease-in-out infinite}}@keyframes au{{0%,80%,100%{{transform:none}}88%{{transform:translateY(-6px)}}}}", b + outer(W, h, m, small) + slabs(W, h, m))

        # -------------------------------------------------------- street: the front door
        h = H("street"); g = h - (54 if small else 62); wall = "#ff7a00" if not night else "#8a2f12"; low = "#d95f00" if not night else "#6b2210"
        b = f'<clipPath id="c"><path d="M0 0H{W}V{h-26}a26 26 0 0 1-26 26H26a26 26 0 0 1-26-26z"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{wall}"/>'
        b += "".join(f'<path d="M{x+(r_%2)*24} {24+r_*26}h30" stroke="{low}" stroke-width="5" stroke-linecap="round"/>' for r_ in range(5 if small else 0, (g - 20) // 26) for x in range(10, W, 96) if small or x > 500 or r_ in (0, 11))
        dx, dww, dh = (W / 2 - 62, 124, 168) if small else (W - 292, 160, 218)
        b += f'<rect x="{dx-12}" y="{g-dh-12}" width="{dww+24}" height="{dh+12}" fill="{NAVY}"/><rect x="{dx}" y="{g-dh}" width="{dww}" height="{dh}" fill="#ffe9a8"/>'
        fk = .9 if small else 1.2  # host waving in the doorway
        b += f'<g transform="translate({dx+dww*.52:.0f} {g}) scale({fk*1.35:.2f})"><path d="M-6 0v-22M8 0v-22" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><path d="M-15 -20v-26a16 16 0 0 1 32 0v26z" fill="#8fc0ff"/><g class="wv" style="transform-origin:15px -50px"><path d="M15 -50L30 -74" stroke="#c98a5e" stroke-width="8" stroke-linecap="round"/></g><path d="M-12 -50L-20 -28" stroke="#8fc0ff" stroke-width="9" stroke-linecap="round"/><circle cx="1" cy="-76" r="16" fill="#c98a5e"/><path d="M-16 -75a17 17 0 0 1 34 -2c-9 0-15-5-18-9-3 6-9 10-16 11z" fill="#17110d"/><g fill="none" stroke="{NAVY}" stroke-width="2"><circle cx="-5" cy="-74" r="5"/><circle cx="8" cy="-74" r="5"/><path d="M-3 -65q4 4 9 0" stroke-linecap="round"/></g></g>'
        b += f'<path d="M{dx} {g-dh}l-{dww*.32:.0f} 14v{dh+4}l{dww*.32:.0f}-18z" fill="#3d7bff"/><circle cx="{dx-dww*.24:.0f}" cy="{g-dh*.42:.0f}" r="6" fill="#ffc24a"/>'
        aw = dww + 64; ax = dx - 32; ay = g - dh - 40; n = 8
        b += "".join(f'<path d="M{ax+q*aw/n:.1f} {ay+36}a{aw/n/2:.1f} 12 0 0 0 {aw/n:.1f} 0V{ay}h-{aw/n:.1f}z" fill="{[CREAM, "#3d7bff"][q%2]}"/>' for q in range(n)) + f'<rect x="{ax}" y="{ay-8}" width="{aw}" height="12" rx="4" fill="{NAVY}"/>'
        if small:
            b += T("Let's build something", W / 2, 56, 37, CREAM, 800, "middle") + T("Projects, hackathons, wild ideas", W / 2, 87, 20, CREAM if night else NAVY, 700, "middle")
            bx, by, bw = W / 2 - 100, 104, 200
        else:
            b += T("Let's build", 44, 94, 62, CREAM, 800) + T("something", 44, 154, 62, CREAM, 800) + T("Projects, hackathons, wild ideas", 47, 196, 26, CREAM if night else NAVY, 700)
            bx, by, bw = 46, 218, 246
        bh_ = 46 if small else 62
        b += shade(bx + 5, by + 6, bw, bh_, 31, ".3") + f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh_}" rx="{bh_/2}" fill="#ffc24a"/>' + T("Knock, knock", bx + (20 if small else 27), by + bh_ * .66, 21 if small else 28, NAVY, 700) + f'<path class="a" d="M{bx+bw-42} {by+bh_/2}h18m-7-7l7 7-7 7" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        for px_, s_ in ([(44, .7), (376, .7)] if small else [(404, .95), (782, .95)]):
            b += f'<g transform="translate({px_} {g}) scale({s_})"><path d="M-22 -44h44l-7 44h-30z" fill="{CREAM}"/><path d="M8 -44h14l-7 44h-10z" fill="#0f1b3d" fill-opacity=".16"/><circle cx="0" cy="-86" r="36" fill="#2fa36b"/><circle cx="-24" cy="-64" r="23" fill="#2fa36b"/><circle cx="25" cy="-66" r="24" fill="#23855a"/></g>'
        b += f'<rect y="{g}" width="{W}" height="16" fill="{CREAM if not night else "#5b6cae"}"/><rect y="{g+16}" width="{W}" height="90" fill="{"#4a5578" if not night else "#0a1130"}"/><path d="M20 {g+40}H{W}" stroke="#ffc24a" stroke-width="5" stroke-dasharray="40 30"/>'
        b += slabs(W, h, m, True, False) + "</g>"
        emit("street", small, m, W, h, "Let's build something. Say hello.", ".wv{animation:wv 1.1s ease-in-out infinite alternate}@keyframes wv{from{transform:rotate(-16deg)}to{transform:rotate(22deg)}}.a{animation:a 1.6s ease-in-out infinite}@keyframes a{50%{transform:translateX(6px)}}", b)
