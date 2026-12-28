"""Adds visitors to the README's neural network and redraws it.

Usage: python tools/neurons.py [login ...]
       python tools/neurons.py --where login   (prints that visitor's neuron)
Handles come from GitHub issue authors. No packages needed.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "assets" / "neurons.json"
LAYERS = [5, 7, 9, 7, 4]          # 32 neurons per epoch
SIZE = sum(LAYERS)
THEMES = {
    "light": dict(bg="#fff4e6", ink="#0f1b3d", mut="#4a5578", off="#cdbba5", wire="#e6d5c0", hot="#ff7a00", core="#ffc24a"),
    "dark": dict(bg="#0b1430", ink="#fff6ea", mut="#aeb9d8", off="#445689", wire="#1d2b55", hot="#ff7a00", core="#ffc24a"),
}

def nodes():
    out = []
    for c, n in enumerate(LAYERS):
        for r in range(n):
            out.append((46 + c * 160, 232 + (r - (n - 1) / 2) * 42, c))
    # Fill from the middle out in each layer, one layer at a time, so signals connect early.
    cols = [sorted((p for p in out if p[2] == c), key=lambda p: abs(p[1] - 232)) for c in range(len(LAYERS))]
    order = []
    while any(cols):
        order += [col.pop(0) for col in cols if col]
    return order

def phone(now, epoch, t, fired):
    """Small screens: a compact network, with the newest handles listed large enough to read."""
    k = lambda p: (34 + (p[0] - 46) * .55, 176 + (p[1] - 232) * .62)
    pts = nodes(); lit = pts[:len(now)]
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 480" width="420" height="480" role="img">'
         f'<title>Neural network with {len(now)} of {SIZE} neurons lit by visitors, epoch {epoch}</title><style>'
         'text{font:600 18px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}'
         '.i{animation:i 3s ease-in-out infinite}@keyframes i{50%{opacity:.35}}'
         '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
         f'<rect width="420" height="480" rx="24" fill="{t["bg"]}"/>')
    for on in (False, True):
        d = "".join("M%.0f %.0fL%.0f %.0f" % (*k(a), *k(b)) for a in pts for b in pts
                    if b[2] == a[2] + 1 and (a in lit and b in lit) == on)
        s += f'<path d="{d}" stroke="{t["hot"] if on else t["wire"]}" stroke-width="{1.6 if on else 1}" stroke-opacity="{.5 if on else 1}"/>'
    for i, p in enumerate(pts):
        x, y = k(p)
        if i < len(now):
            s += (f'<circle class="i" style="animation-delay:-{i*.4:.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="13" fill="{t["hot"]}" fill-opacity=".28"/>'
                  f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="{t["hot"]}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="{t["core"]}"/>')
        else:
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6.5" fill="{t["bg"]}" stroke="{t["off"]}" stroke-width="2"/>'
    s += f'<text x="24" y="40" fill="{t["mut"]}">epoch {epoch}</text><text x="396" y="40" text-anchor="end" fill="{t["mut"]}">{len(now)}/{SIZE} lit</text>'
    s += f'<text x="24" y="336" fill="{t["mut"]}">newest</text>'
    for i, name in enumerate(now[::-1][:6]):
        name = label(name, fired[name], 14)
        x, y = 34 + i % 2 * 196, 372 + i // 2 * 36
        s += f'<circle cx="{x}" cy="{y-6}" r="6" fill="{t["hot"]}"/><text x="{x+14}" y="{y}" fill="{t["ink"]}">{name}</text>'
    if len(now) < 6:
        i = len(now); x, y = 34 + i % 2 * 196, 372 + i // 2 * 36
        s += f'<circle class="i" cx="{x}" cy="{y-6}" r="5" fill="{t["bg"]}" stroke="{t["hot"]}" stroke-width="2.5"/><text x="{x+14}" y="{y}" fill="{t["ink"]}">you?</text>'
    return s + "</svg>"

def label(name, times, room):
    tail = f" ×{times}" if times > 1 else ""
    room -= len(tail)
    return (name if len(name) <= room else name[:room - 1] + "…") + tail

def render(fired):
    people = list(fired)
    pts = nodes()
    epoch = max(0, len(people) - 1) // SIZE + 1
    now = people[(epoch - 1) * SIZE:]
    lit = pts[:len(now)]
    for mode, t in THEMES.items():
        wires, hot = [], []
        for a in pts:
            for b in pts:
                if b[2] == a[2] + 1:
                    on = a in lit and b in lit
                    d = f"M{a[0]} {a[1]:.0f}L{b[0]} {b[1]:.0f}"
                    (hot if on else wires).append(d)
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 450" width="840" height="450" role="img">'
             f'<title>Neural network with {len(now)} of {SIZE} neurons lit by visitors, epoch {epoch}</title><style>'
             'text{font:600 13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}'
             '.w{stroke-dasharray:6 160;animation:w 2.6s linear infinite}@keyframes w{from{stroke-dashoffset:166}to{stroke-dashoffset:0}}'
             '.i{animation:i 3s ease-in-out infinite}@keyframes i{50%{opacity:.35}}'
             '.g{stroke-dasharray:5 330;animation:g 5s linear infinite}@keyframes g{from{stroke-dashoffset:335}to{stroke-dashoffset:0}}'
             '.n{transform-box:fill-box;transform-origin:center;animation:n 1.8s ease-out infinite}@keyframes n{from{transform:scale(.5);opacity:1}to{transform:scale(1.5);opacity:0}}'
             '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
             f'<rect width="840" height="450" rx="24" fill="{t["bg"]}"/>'
             f'<path d="{"".join(wires)}" stroke="{t["wire"]}" stroke-width="1"/>')
        s += "".join(f'<path class="g" style="animation-delay:-{i*.7:.1f}s" d="{d}" stroke="{t["hot"]}" stroke-width="3" stroke-linecap="round"/>' for i, d in enumerate(wires[::9]))
        if hot:
            d = "".join(hot)
            s += f'<path d="{d}" stroke="{t["hot"]}" stroke-opacity=".45" stroke-width="1.6"/><path class="w" d="{d}" stroke="{t["core"]}" stroke-width="3.5" stroke-linecap="round"/>'
        for i, (x, y, c) in enumerate(pts):
            if i < len(now):
                name = label(now[i], fired[now[i]], 15)
                s += (f'<circle class="i" style="animation-delay:-{i*.4:.1f}s" cx="{x}" cy="{y:.0f}" r="17" fill="{t["hot"]}" fill-opacity=".28"/>'
                      f'<circle cx="{x}" cy="{y:.0f}" r="10" fill="{t["hot"]}"/><circle cx="{x}" cy="{y:.0f}" r="4" fill="{t["core"]}"/>'
                      f'<text x="{x+17}" y="{y+4.5:.0f}" fill="{t["ink"]}" stroke="{t["bg"]}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{name}</text>')
            else:
                s += f'<circle cx="{x}" cy="{y:.0f}" r="8" fill="{t["bg"]}" stroke="{t["off"]}" stroke-width="2"/>'
                if i == len(now):
                    s += (f'<circle class="n" cx="{x}" cy="{y:.0f}" r="18" fill="none" stroke="{t["hot"]}" stroke-width="3"/><circle cx="{x}" cy="{y:.0f}" r="9" fill="{t["bg"]}" stroke="{t["hot"]}" stroke-width="3"/>'
                          f'<text x="{x+17}" y="{y+6:.0f}" fill="{t["ink"]}" stroke="{t["bg"]}" stroke-width="6" stroke-linejoin="round" paint-order="stroke" style="font-size:18px">you?</text>')
        s += f'<text x="28" y="36" fill="{t["mut"]}" style="font-size:16px">epoch {epoch}</text><text x="812" y="36" text-anchor="end" fill="{t["mut"]}" style="font-size:16px">{len(now)}/{SIZE} lit</text></svg>'
        (ROOT / "assets" / f"network-phone-{mode}.svg").write_text(phone(now, epoch, t, fired), encoding="utf-8", newline="\n")
        (ROOT / "assets" / f"network-{mode}.svg").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    # {handle: number of times they pressed the button}, in order of arrival
    fired = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    handle = {p.lower(): p for p in fired}
    if sys.argv[1:2] == ["--where"]:
        me = handle[sys.argv[2].lower()]
        i = list(fired).index(me)
        again = f" and it has now fired {fired[me]} times" if fired[me] > 1 else ""
        print(f"neuron {i % SIZE + 1} of {SIZE} in epoch {i // SIZE + 1}{again}")
        sys.exit()
    for login in sys.argv[1:]:
        # GitHub handles are letters, digits and hyphens; anything else (bots, junk) is ignored.
        if re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
            me = handle.setdefault(login.lower(), login)
            fired[me] = fired.get(me, 0) + 1
    DATA.write_text(json.dumps(fired, indent=1) + "\n", encoding="utf-8", newline="\n")
    render(fired)
