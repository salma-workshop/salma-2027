#!/usr/bin/env python3
"""Generate the SALMA 2027 SVG artwork (hero background, logo mark, favicon).

Pure standard library. Run from the repository root:

    python3 scripts/make_art.py

Writes assets/img/hero-bridge.svg, assets/img/logo-mark.svg and
assets/img/favicon.svg.

The hero is the Golden Gate Bridge (NAACL 2027, San Francisco) at golden hour,
seen in perspective from the Marin Headlands: fog under the deck, the sun
behind the city skyline, and a sun reflection whose rows follow an audio
waveform. It uses a 1920x720 viewBox anchored bottom-right, so narrower
screens crop the left side and the artwork stays clear of the hero text.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"
W, H = 1920, 720
BRAND = [("0", "#FF7A3D"), ("0.38", "#F0436B"), ("0.7", "#7A5CFA"), ("1", "#1FC2E8")]


def stops(items):
    return "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in items)


def svg_open(label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'preserveAspectRatio="xMaxYMax slice" role="img" aria-label="{label}">')


def poly(points, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}"{extra}/>'


def hull(points):
    p = sorted(set((round(x, 2), round(y, 2)) for x, y in points))
    if len(p) < 3:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for q in p:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(p):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]


def ribbon(line, widths):
    left, right = [], []
    for i, (x, y) in enumerate(line):
        (x0, y0), (x1, y1) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy) or 1.0
        nx, ny, w = -dy / n, dx / n, widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def stars(rng, n, x0, x1, ymax, rmax=1.5, omax=0.6):
    return "".join(
        f'<circle cx="{rng.uniform(x0, x1):.1f}" cy="{rng.uniform(0, ymax):.1f}" r="{rng.uniform(0.4, rmax):.2f}" '
        f'fill="#fff" opacity="{rng.uniform(0.08, omax):.2f}"/>' for _ in range(n))


def wavy_band(rng, y, thick, amp, x0, x1, step=30, period=150, taper=False):
    top, bot = [], []
    phase = rng.uniform(0, 6.28)
    for x in range(x0, x1 + 1, step):
        k = math.sin(math.pi * (x - x0) / (x1 - x0)) ** 0.7 if taper else 1.0
        top.append((x, y - k * (thick / 2 + amp * (0.5 + 0.5 * math.sin(x / period + phase)) + rng.uniform(0, amp * 0.4))))
        bot.append((x, y + k * (thick / 2 + rng.uniform(0, amp * 0.3))))
    return "M" + " L".join(f"{x:.0f} {yy:.1f}" for x, yy in top + bot[::-1]) + " Z"


def blur(fid, sx, sy=None):
    sd = f"{sx}" if sy is None else f"{sx} {sy}"
    return (f'<filter id="{fid}" filterUnits="userSpaceOnUse" x="-100" y="-100" width="{W + 200}" height="{H + 200}">'
            f'<feGaussianBlur stdDeviation="{sd}"/></filter>')


# ---------------------------------------------------------------- perspective bridge
class Camera:
    """Pinhole camera at the origin looking along +z. Heights are metres above the water."""

    def __init__(self, f, cx, cy, eye):
        self.f, self.cx, self.cy, self.eye = f, cx, cy, eye

    def __call__(self, p):
        x, y, z = p
        return (self.cx + self.f * x / z, self.cy - self.f * (y - self.eye) / z)


class GoldenGate:
    """Golden Gate Bridge in metres: 1280 main span, 343 side spans, deck 67, towers 227."""
    L, SIDE, DECK, TOP, SADDLE, MID, HALF = 1280.0, 343.0, 67.0, 227.0, 221.0, 71.0, 13.7

    def __init__(self, x0, z0, angle):
        a = math.radians(angle)
        self.x0, self.z0 = x0, z0
        self.d = (-math.sin(a), math.cos(a))   # north tower -> south tower
        self.n = (math.cos(a), math.sin(a))    # across the deck, away from the camera

    def at(self, s, lat, y):
        return (self.x0 + s * self.d[0] + lat * self.n[0], y, self.z0 + s * self.d[1] + lat * self.n[1])

    def depth(self, s, lat=0.0):
        return self.z0 + s * self.d[1] + lat * self.n[1]

    def cable_y(self, s):
        if 0 <= s <= self.L:
            u = 2 * s / self.L - 1
            return self.MID + (self.SADDLE - self.MID) * u * u
        u = min(1.0, (-s if s < 0 else s - self.L) / self.SIDE)
        anchor = self.DECK + 3
        return self.SADDLE + (anchor - self.SADDLE) * u - 44 * u * (1 - u)


def golden_gate(cam, gg):
    """Silhouette polygons and suspender strokes (grouped by width) of the bridge."""
    shapes, hangers = [], {}
    for st in (gg.L, 0.0):
        shapes.append(hull([cam(gg.at(st + ds, lat, y)) for ds in (-13, 13) for lat in (-24, 24) for y in (-2, 10)]))
        for side in (-1, 1):
            c = side * gg.HALF
            corners = []
            for y, hw, hd in ((8, 4.4, 5.6), (gg.TOP, 3.0, 3.6)):
                corners += [cam(gg.at(st + ds, c + dl, y)) for ds in (-hd, hd) for dl in (-hw, hw)]
            shapes.append(hull(corners))
            shapes.append(hull([cam(gg.at(st + ds, c + dl, y)) for ds in (-4.4, 4.4) for dl in (-3.5, 3.5)
                                for y in (gg.TOP - 2, gg.TOP + 4)]))
        for y0, y1 in ((112, 120), (158, 165), (196, 202), (215, gg.TOP)):
            shapes.append(hull([cam(gg.at(st + ds, lat, y)) for ds in (-3, 3)
                                for lat in (-gg.HALF + 2, gg.HALF - 2) for y in (y0, y1)]))
    s_near, s_far = -300.0, gg.L + gg.SIDE + 110
    top = [cam(gg.at(s, gg.HALF + 1.2, gg.DECK + 1.6)) for s in (s_near, s_far)]
    bot = [cam(gg.at(s, -gg.HALF - 1.2, gg.DECK - 7.6)) for s in (s_far, s_near)]
    shapes.append(top + bot)
    for side in (1, -1):
        lat = side * gg.HALF
        for a, b in ((-gg.SIDE, 0.0), (0.0, gg.L), (gg.L, gg.L + gg.SIDE)):
            ss = [a + (b - a) * k / 160 for k in range(161)]
            line = [cam(gg.at(s, lat, gg.cable_y(s))) for s in ss]
            shapes.append(ribbon(line, [max(0.9, cam.f * 0.95 / gg.depth(s, lat)) for s in ss]))
        s = -gg.SIDE + 15.2
        while s < gg.L + gg.SIDE - 8:
            if abs(s) > 7 and abs(s - gg.L) > 7:
                x, y_top = cam(gg.at(s, lat, gg.cable_y(s)))
                _, y_bot = cam(gg.at(s, lat, gg.DECK + 1.6))
                w = round(max(0.5, cam.f * 0.3 / gg.depth(s, lat)), 1)
                hangers.setdefault(w, []).append(f"M{x:.1f} {y_top:.1f}V{y_bot:.1f}")
            s += 15.2
    return shapes, hangers


# Golden hour from the Marin Headlands: the sun rises behind the city, fog lies under the deck.
def hero():
    rng = random.Random(7)
    hz = 440
    cam = Camera(f=1370, cx=1532, cy=hz, eye=99.6)
    gg = GoldenGate(59.1, 634.7, 20)
    shapes, hangers = golden_gate(cam, gg)
    sx, sy, sr = 1382, 400, 40
    s = [svg_open("The Golden Gate Bridge at golden hour, seen from the Marin Headlands, with fog under the deck and the city skyline beyond")]
    s.append("<defs>")
    s.append(f'<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{hz}">'
             '<stop offset="0" stop-color="#110A28"/><stop offset="0.4" stop-color="#2B1546"/>'
             '<stop offset="0.68" stop-color="#5E2459"/><stop offset="0.87" stop-color="#A9446A"/>'
             '<stop offset="1" stop-color="#E9845E"/></linearGradient>')
    s.append(f'<radialGradient id="warm" gradientUnits="userSpaceOnUse" cx="{sx}" cy="{sy}" r="720">'
             '<stop offset="0" stop-color="#FFC27E" stop-opacity="0.8"/><stop offset="0.22" stop-color="#FF9068" stop-opacity="0.38"/>'
             '<stop offset="1" stop-color="#FF9068" stop-opacity="0"/></radialGradient>')
    s.append('<linearGradient id="dim" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1180" y2="0">'
             '<stop offset="0" stop-color="#110A28" stop-opacity="0.75"/><stop offset="1" stop-color="#110A28" stop-opacity="0"/></linearGradient>')
    s.append(f'<linearGradient id="water" gradientUnits="userSpaceOnUse" x1="0" y1="{hz}" x2="0" y2="{H}">'
             '<stop offset="0" stop-color="#D47458"/><stop offset="0.2" stop-color="#88385C"/>'
             '<stop offset="0.6" stop-color="#40183D"/><stop offset="1" stop-color="#150A1E"/></linearGradient>')
    s.append('<radialGradient id="sun"><stop offset="0" stop-color="#FFF8E2"/><stop offset="0.6" stop-color="#FFE2A4"/>'
             '<stop offset="1" stop-color="#FFB466"/></radialGradient>')
    s.append(f'<linearGradient id="hills" gradientUnits="userSpaceOnUse" x1="900" y1="0" x2="{W}" y2="0">'
             '<stop offset="0" stop-color="#5E2A52"/><stop offset="0.45" stop-color="#A65069"/>'
             '<stop offset="1" stop-color="#6A2F57"/></linearGradient>')
    s.append('<linearGradient id="shore" gradientUnits="userSpaceOnUse" x1="660" y1="0" x2="1060" y2="0">'
             '<stop offset="0" stop-color="#3E1739" stop-opacity="0"/><stop offset="1" stop-color="#3E1739" stop-opacity="0.92"/></linearGradient>')
    s.append('<linearGradient id="haze" gradientUnits="userSpaceOnUse" x1="1700" y1="0" x2="1190" y2="0">'
             '<stop offset="0" stop-color="#1D0A18"/><stop offset="1" stop-color="#6E2F57"/></linearGradient>')
    s.append('<filter id="rim" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    s.append(blur("streak", 16, 2.2) + blur("soft", 10) + blur("softer", 22) + blur("edge", 1.2))
    s.append('<g id="gg"><g stroke="none">' + "".join(poly(p) for p in shapes) + '</g><g fill="none">'
             + "".join(f'<path d="{" ".join(v)}" stroke-width="{w}"/>' for w, v in sorted(hangers.items())) + "</g></g>")
    s.append("</defs>")
    s.append(f'<rect width="{W}" height="{hz}" fill="url(#sky)"/>')
    s.append(f'<rect width="{W}" height="{hz}" fill="url(#warm)"/>')
    s.append(stars(rng, 50, 0, 1500, 210, 1.1, 0.4))
    for cx_, cy_, rx, ry, col, op in ((1520, 318, 280, 4.5, "#FFB88E", 0.55), (1210, 292, 220, 3.5, "#FF9E8A", 0.4),
                                      (1730, 268, 230, 5, "#E58090", 0.35), (1330, 352, 160, 3, "#FFD6A8", 0.55),
                                      (1010, 334, 260, 3.5, "#C9637F", 0.35), (1640, 228, 200, 4, "#B9587E", 0.3)):
        s.append(f'<ellipse cx="{cx_}" cy="{cy_}" rx="{rx}" ry="{ry}" fill="{col}" opacity="{op}" filter="url(#streak)"/>')
    s.append(f'<circle cx="{sx}" cy="{sy}" r="{sr * 3:.0f}" fill="#FFD9A0" opacity="0.3" filter="url(#softer)"/>')
    s.append(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="url(#sun)"/>')
    ridge = [(900, hz)]
    for x in range(900, W + 1, 16):
        h = 10 + 8 * math.sin(x / 95 + 1.3) + 5 * math.sin(x / 41 + 0.4) + 3 * math.sin(x / 17)
        ridge.append((x, hz - max(3.0, h)))
    ridge.append((W, hz))
    s.append(poly(ridge, ' fill="url(#hills)" opacity="0.9"'))
    base = hz + 9
    city, x = [], 1262
    while x < 1520:
        w = rng.choice([6, 7, 9, 10, 12, 14])
        d = math.exp(-((x - 1385) / 75) ** 2)
        h = 7 + 30 * d * rng.uniform(0.45, 1.0) + rng.uniform(0, 6)
        city.append(f"M{x} {base}V{base - h:.1f}H{x + w}V{base}Z")
        x += w + rng.choice([0, 0, 1, 2])
    tx, fx = 1356, 1414
    city.append(f"M{tx - 7} {base}L{tx - 6} {base - 62}Q{tx} {base - 72} {tx + 6} {base - 62}L{tx + 7} {base}Z")
    city.append(f"M{fx - 9} {base}L{fx - 4} {base - 40}V{base - 49}L{fx - 1.6} {base - 49}L{fx} {base - 58}"
                f"L{fx + 1.6} {base - 49}L{fx + 4} {base - 49}V{base - 40}L{fx + 9} {base}Z")
    city.append(f"M{fx - 0.6} {base - 58}h1.2v-10h-1.2Z")
    s.append(f'<path d="{"".join(city)}" fill="#55224C" opacity="0.94"/>')
    s.append(f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="url(#water)"/>')
    s.append(f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="url(#warm)" opacity="0.45"/>')
    shore = [(640, hz + 6)]
    for x in range(640, 1241, 20):
        shore.append((x, hz + 6 - 9 * math.sin((x - 640) / 600 * math.pi) - 3 * math.sin(x / 37) + max(0, x - 1150) * 0.22))
    shore += [(1240, hz + 68), (640, hz + 60)]
    s.append(poly(shore, ' fill="url(#shore)" filter="url(#edge)"'))
    refl, y = [], hz + 6.0
    while y < H:
        t = (y - hz) / (H - hz)
        v = abs(math.sin(y * 0.23) * math.sin(y * 0.051 + 1.1)) * 0.75 + 0.25 * rng.random()
        half = (8 + 125 * t) * (0.22 + 0.78 * v)
        xc = sx + rng.uniform(-3, 3)
        x, segs = xc - half, []
        while x < xc + half:
            run = rng.uniform(6, 40)
            segs.append(f"M{x:.1f} {y:.1f}H{min(x + run, xc + half):.1f}")
            x += run + (rng.uniform(3, 14) if rng.random() < 0.6 else 0)
        refl.append(f'<path d="{"".join(segs)}" stroke-width="{1.3 + 2.2 * t:.1f}" opacity="{(0.92 - 0.78 * t) * rng.uniform(0.7, 1):.2f}"/>')
        y += 3.6 + 7 * t
    s.append('<g stroke="#FFD9A0" stroke-linecap="round">' + "".join(refl) + "</g>")
    s.append(f'<rect width="{W}" height="{H}" fill="url(#dim)"/>')
    s.append(f'<path d="{wavy_band(rng, hz + 12, 8, 5, 1060, 1700, step=20, period=55, taper=True)}" fill="#FFD9CC" opacity="0.5" filter="url(#soft)"/>')
    s.append(f'<path d="{wavy_band(rng, 522, 30, 16, 960, 1820, step=24, taper=True)}" fill="#FFE3D8" opacity="0.42" filter="url(#soft)"/>')
    s.append('<use href="#gg" fill="#FF9A57" stroke="#FF9A57" opacity="0.6" filter="url(#rim)"/>')
    s.append('<use href="#gg" fill="url(#haze)" stroke="url(#haze)"/>')
    s.append(f'<path d="{wavy_band(rng, 508, 22, 12, 1080, 1500, step=20, period=70, taper=True)}" fill="#FFE6DC" opacity="0.4" filter="url(#soft)"/>')
    s.append(f'<path d="{wavy_band(rng, 600, 40, 20, 820, 1680, step=30, period=120, taper=True)}" fill="#F7C9C0" opacity="0.18" filter="url(#softer)"/>')
    birds = "".join(f"M{bx} {by}q{3 * k} -{3 * k} {6 * k} 0q{3 * k} -{3 * k} {6 * k} 0"
                    for bx, by, k in ((1296, 300, 1.0), (1318, 288, 0.8), (1280, 314, 0.7)))
    s.append(f'<path d="{birds}" fill="none" stroke="#2A1030" stroke-width="1.5" stroke-linecap="round" opacity="0.8"/>')
    s.append(f'<path d="M1600 {H} C1670 692 1740 652 1808 630 C1852 616 1890 610 {W} 604 L{W} {H} Z" fill="#14081A"/>')
    s.append(f'<path d="M1600 {H} C1670 692 1740 652 1808 630 C1852 616 1890 610 {W} 604" fill="none" stroke="#FF9A57" stroke-width="1.5" opacity="0.35"/>')
    s.append("</svg>")
    (OUT / "hero-bridge.svg").write_text("\n".join(s) + "\n", encoding="utf-8")


def bars(x0, gap, width, heights, cy, rx):
    out = []
    for i, h in enumerate(heights):
        x = x0 + i * (width + gap)
        out.append(f'<rect x="{x:.1f}" y="{cy - h / 2:.1f}" width="{width}" height="{h}" rx="{rx}"/>')
    return "".join(out)


def logo():
    # Waveform whose two tallest bars read as the bridge towers.
    heights = [8, 16, 40, 22, 12, 22, 40, 16, 8]
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="SALMA logo">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">{stops(BRAND)}</linearGradient></defs>'
        '<rect width="64" height="64" rx="16" fill="url(#g)"/>'
        f'<g fill="#fff">{bars(6.2, 2.4, 3.6, heights, 32, 1.8)}</g>'
        "</svg>\n"
    )
    (OUT / "logo-mark.svg").write_text(svg, encoding="utf-8")
    (OUT / "favicon.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    hero()
    logo()
    print("wrote", ", ".join(p.name for p in sorted(OUT.glob("*.svg"))))
