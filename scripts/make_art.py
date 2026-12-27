#!/usr/bin/env python3
"""Generate the SALMA 2027 SVG artwork (hero bridge, logo mark, favicon).

Pure standard library. Run from the repository root:

    python3 scripts/make_art.py

Writes assets/img/hero-bridge.svg, assets/img/logo-mark.svg and
assets/img/favicon.svg. The bridge is a line drawing of the Golden Gate
Bridge (NAACL 2027, San Francisco); the waveform ribbon carries over the
SALMA audio motif.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"
BRAND = [("0", "#FF7A3D"), ("0.38", "#F0436B"), ("0.7", "#7A5CFA"), ("1", "#1FC2E8")]


def stops(items):
    return "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in items)


def quad(p0, p1, p2, t):
    a = (1 - t) ** 2
    b = 2 * t * (1 - t)
    c = t ** 2
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def cable_y_at(p0, p1, p2, x):
    """y of a quadratic Bezier at a given x (x(t) is monotonic here)."""
    lo, hi = 0.0, 1.0
    increasing = p2[0] > p0[0]
    for _ in range(40):
        mid = (lo + hi) / 2
        mx = quad(p0, p1, p2, mid)[0]
        if (mx < x) == increasing:
            lo = mid
        else:
            hi = mid
    return quad(p0, p1, p2, (lo + hi) / 2)[1]


def hero():
    W, H = 1440, 560
    deck = 432
    rng = random.Random(2027)
    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'preserveAspectRatio="xMaxYMax slice" role="img" '
        f'aria-label="Line drawing of the Golden Gate Bridge at night with an audio waveform">'
    )
    parts.append("<defs>")
    parts.append(f'<linearGradient id="brand" gradientUnits="userSpaceOnUse" x1="420" y1="0" x2="1440" y2="0">{stops(BRAND)}</linearGradient>')
    parts.append(f'<linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1440" y2="0">'
                 '<stop offset="0" stop-color="#1FC2E8" stop-opacity="0"/>'
                 '<stop offset="0.25" stop-color="#1FC2E8"/>'
                 '<stop offset="0.6" stop-color="#7A5CFA"/>'
                 '<stop offset="1" stop-color="#F0436B" stop-opacity="0.2"/></linearGradient>')
    parts.append('<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1">'
                 '<stop offset="0" stop-color="#C9DDF2" stop-opacity="0"/>'
                 '<stop offset="0.5" stop-color="#C9DDF2" stop-opacity="0.16"/>'
                 '<stop offset="1" stop-color="#C9DDF2" stop-opacity="0"/></linearGradient>')
    parts.append('<linearGradient id="water" x1="0" y1="0" x2="0" y2="1">'
                 '<stop offset="0" stop-color="#0E2A47" stop-opacity="0"/>'
                 '<stop offset="1" stop-color="#040B14" stop-opacity="0.9"/></linearGradient>')
    parts.append('<filter id="glow" x="-20%" y="-20%" width="140%" height="140%">'
                 '<feGaussianBlur stdDeviation="3" result="b"/>'
                 '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    parts.append('<filter id="soft"><feGaussianBlur stdDeviation="14"/></filter>')
    parts.append("</defs>")

    # Stars
    star = []
    for _ in range(90):
        x = rng.uniform(0, W)
        y = rng.uniform(0, 300)
        r = rng.uniform(0.5, 1.5)
        o = rng.uniform(0.15, 0.6)
        star.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#fff" opacity="{o:.2f}"/>')
    parts.append('<g class="stars">' + "".join(star) + "</g>")

    # Waveform ribbon (SALMA audio motif)
    waves = []
    for i in range(7):
        phase = i * 0.55
        amp_scale = 1 - i * 0.09
        pts = []
        for x in range(0, W + 1, 8):
            env = 70 * math.exp(-((x - 430) / 360) ** 2) + 18 * math.exp(-((x - 1000) / 260) ** 2) + 6
            y = 300 + amp_scale * env * math.sin(2 * math.pi * x / 170 + phase) * math.cos(2 * math.pi * x / 900 + i * 0.2)
            pts.append(f"{x},{y:.1f}")
        waves.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="url(#wave)" stroke-width="1.3" opacity="{0.55 - i * 0.05:.2f}"/>')
    parts.append('<g class="wave">' + "".join(waves) + "</g>")

    # Fog bank along the deck
    parts.append(f'<rect x="0" y="{deck - 70}" width="{W}" height="140" fill="url(#fog)" filter="url(#soft)"/>')

    # Bridge geometry
    ta, tb = 760, 1240             # tower x positions
    top = 150                      # tower top y
    cable_top = top + 8
    main = ((ta, cable_top), ((ta + tb) / 2, 2 * (deck - 16) - cable_top), (tb, cable_top))
    left = ((ta, cable_top), (652, 366), (520, deck - 4))
    right = ((tb, cable_top), (1348, 366), (1480, deck - 4))

    g = ['<g class="bridge" fill="none" stroke="url(#brand)" stroke-linecap="round" filter="url(#glow)">']
    # Suspender cables
    sus = []
    for x in range(ta + 16, tb - 8, 16):
        sus.append(f"M{x} {cable_y_at(*main, x):.1f}V{deck}")
    for x in range(536, ta - 8, 16):
        sus.append(f"M{x} {cable_y_at(*left, x):.1f}V{deck}")
    for x in range(tb + 16, W + 1, 16):
        sus.append(f"M{x} {cable_y_at(*right, x):.1f}V{deck}")
    g.append(f'<path d="{" ".join(sus)}" stroke-width="1" opacity="0.55"/>')
    # Main and side cables
    for p0, p1, p2 in (main, left, right):
        g.append(f'<path d="M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}" stroke-width="3"/>')
    # Towers: two legs plus portal struts (front view, simplified)
    for tx in (ta, tb):
        legs = f"M{tx - 17} {deck + 34}L{tx - 12} {top}M{tx + 17} {deck + 34}L{tx + 12} {top}"
        g.append(f'<path d="{legs}" stroke-width="6"/>')
        struts = []
        for y in (top + 6, top + 58, top + 122, top + 196, deck - 6):
            half = 12 + (y - top) / (deck + 34 - top) * 5
            struts.append(f"M{tx - half:.1f} {y}H{tx + half:.1f}")
        g.append(f'<path d="{" ".join(struts)}" stroke-width="4"/>')
    # Deck and truss
    g.append(f'<path d="M0 {deck}H{W}" stroke-width="5"/>')
    g.append(f'<path d="M0 {deck + 9}H{W}" stroke-width="1.5" opacity="0.6"/>')
    g.append("</g>")
    parts.extend(g)

    # Deck lights
    lights = []
    for x in range(12, W, 24):
        lights.append(f'<circle cx="{x}" cy="{deck - 7}" r="1.6"/>')
    parts.append('<g fill="#FFE2B8" opacity="0.85">' + "".join(lights) + "</g>")

    # Water with tower reflections and shimmer
    parts.append(f'<rect x="0" y="{deck + 12}" width="{W}" height="{H - deck - 12}" fill="url(#water)"/>')
    refl = []
    for tx in (ta, tb):
        for k in range(10):
            y = deck + 22 + k * 10
            w = 18 - k * 1.2
            refl.append(f'<path d="M{tx - w:.1f} {y}H{tx + w:.1f}" stroke="url(#brand)" stroke-width="2" opacity="{0.4 - k * 0.035:.2f}"/>')
    shimmer = []
    for _ in range(140):
        x = rng.uniform(0, W)
        y = rng.uniform(deck + 20, H - 6)
        w = rng.uniform(6, 28)
        o = rng.uniform(0.08, 0.35)
        shimmer.append(f'<path d="M{x:.1f} {y:.1f}h{w:.1f}" stroke="#9FD8F0" stroke-width="1" opacity="{o:.2f}"/>')
    parts.append("<g>" + "".join(refl) + "".join(shimmer) + "</g>")
    parts.append("</svg>")
    (OUT / "hero-bridge.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")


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
