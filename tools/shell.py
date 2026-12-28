"""The building's structure, used by build_art.py. No packages needed."""
PITCH, LOOP = 280, 840  # distance between lift cabins, and the length of one full loop
C = {
    "light": dict(slab="#0f1b3d", shaft="#ffcf94", rail="#e8a95c", ink="#0f1b3d", mut="#4a5578", paper="#fff9f0", glow="#ffffff", glow_o=".5"),
    "dark": dict(slab="#3a4d8c", shaft="#080f26", rail="#24346b", ink="#fff6ea", mut="#b4bfdd", paper="#1a2a5e", glow="#ffc24a", glow_o=".13"),
}
WALL = {
    "light": dict(corridor="#ffc24a", audioflow="#f7ecdb", pentaigen="#0f5c47", pair="#7a1f33", stairs="#ffe9cf", workshop="#ffb68a", cloak="#fff0d9", cinema="#d9480f", street="#9ccbff"),
    "dark": dict(corridor="#2a2354", audioflow="#21163a", pentaigen="#0a3f33", pair="#451021", stairs="#1d2458", workshop="#33204f", cloak="#14264f", cinema="#1c1236", street="#0b1430"),
}
SHELL_CSS = f".lift{{animation:lift 24s linear infinite}}@keyframes lift{{to{{transform:translateY({LOOP}px)}}}}"

def shaft(H, y0, m, small):
    """The lift: cabins that never stop. y0 is this slice's height in the building, so the floors line up."""
    t = C[m]; R = 44 if small else 88; w = R - 24; k = w / 64
    out = f'<clipPath id="sh"><rect width="{R}" height="{H}"/></clipPath><g clip-path="url(#sh)"><rect width="{R}" height="{H}" fill="{t["shaft"]}"/><path d="M{R*.36:.0f} 0V{H}M{R*.68:.0f} 0V{H}" stroke="{t["rail"]}" stroke-width="3"/><g class="lift">'
    n = -LOOP
    while n < H + PITCH:
        for i, (shirt, hair) in enumerate([("#3d7bff", "#2b1a12"), ("#2fa36b", "#0f1b3d"), ("#ff5e3a", "#7a4526")]):
            y = n + i * PITCH - y0 % LOOP + (LOOP if y0 % LOOP else 0)
            if -LOOP - 120 < y < H + 20:
                out += (f'<g transform="translate({14 if not small else 11} {y:.0f}) scale({k:.3f})"><rect width="64" height="96" rx="8" fill="#ff7a00"/><rect x="8" y="10" width="48" height="62" rx="4" fill="#fff1dc"/>'
                        f'<path d="M14 72V62a18 14 0 0 1 36 0V72z" fill="{shirt}"/><circle cx="32" cy="37" r="12" fill="#c98a5e"/><path d="M19 36a13 13 0 0 1 26 0c-6-1-10-4-13-7-3 4-8 6-13 7z" fill="{hair}"/><path d="M44 10h12v62H44z" fill="#d95f00" fill-opacity=".18"/></g>')
        n += LOOP
    return out + f'</g></g><rect x="{R}" width="{8 if small else 10}" height="{H}" fill="{t["slab"]}"/><rect width="{4 if small else 8}" height="{H}" fill="{t["slab"]}"/>'

def room(W, H, y0, m, key, small, lamp=None):
    """A whole floor: wall, lamp light, lift, outer wall and slabs. Draw the furniture on top, then add slabs()."""
    t = C[m]
    s = f'<rect width="{W}" height="{H}" fill="{WALL[m][key]}"/>'
    for x in lamp or []:
        s += f'<path d="M{x-26} 62L{x-150} {H}H{x+150}L{x+26} 62z" fill="{t["glow"]}" fill-opacity="{t["glow_o"]}"/><path d="M{x} 0V40" stroke="{t["slab"]}" stroke-width="4"/><path d="M{x-32} 64a32 28 0 0 1 64 0z" fill="#ff7a00"/><circle cx="{x}" cy="64" r="9" fill="#ffe9a8"/>'
    return s + shaft(H, y0, m, small)

def slabs(W, H, m, top=True, bottom=True, x=0):
    c = C[m]["slab"]
    return (f'<rect x="{x-1}" y="-1" width="{W+2}" height="9" fill="{c}"/>' if top else "") + (f'<rect x="{x-1}" y="{H-8}" width="{W+2}" height="9" fill="{c}"/>' if bottom else "")

def outer(W, H, m, small):
    k = 5 if small else 10
    return f'<rect x="{W-k}" width="{k+1}" height="{H}" fill="{C[m]["slab"]}"/>'

# Heights of every slice, top to bottom: (desktop, phone). Keeps the lift in step from floor to floor.
SLICES = [("roof", 520, 620), ("corridor", 310, 190), ("audioflow", 460, 520), ("pentaigen", 460, 540), ("pair", 440, 330),
          ("stairs", 470, 520), ("workshop", 300, 280), ("cloak", 590, 1130), ("cinema", 430, 370), ("street", 380, 420)]
def above(name, small):
    y = 0
    for n, d, p in SLICES:
        if n == name: return y
        y += p if small else d
def height(name, small):
    return next(p if small else d for n, d, p in SLICES if n == name)
