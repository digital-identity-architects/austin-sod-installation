#!/usr/bin/env python3
"""Generates the site's SVG illustrations into src/static/assets/img.

Run: python3 tools/make_art.py
Replace any of these with real job photos later (same file name, or update
the <img src> in the page).
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "static" / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)


def save(name, svg):
    (OUT / name).write_text(svg.strip() + "\n")


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{defs}</defs>{body}</svg>')


# ---------- shared scene parts ----------
SKY = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
       '<stop offset="0" stop-color="#8fd0f5"/><stop offset=".7" stop-color="#d9f0fb"/><stop offset="1" stop-color="#fff4dc"/></linearGradient>')
GRASS = ('<linearGradient id="lawn" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#4caf50"/><stop offset="1" stop-color="#1e7a34"/></linearGradient>')
DIRT = ('<linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#c9a46c"/><stop offset="1" stop-color="#9c7444"/></linearGradient>')
LIME = ('<pattern id="stone" width="40" height="22" patternUnits="userSpaceOnUse">'
        '<rect width="40" height="22" fill="#e9dcc2"/>'
        '<path d="M0 11h40M20 0v11M0 11v11M40 11v11M10 11v11M30 11v11" stroke="#cdbb98" stroke-width="1.5" fill="none"/>'
        '<rect x="1" y="1" width="18" height="9" fill="#efe4cd"/><rect x="11" y="12" width="18" height="9" fill="#e4d5b8"/></pattern>')


def cloud(x, y, s=1.0):
    return (f'<g fill="#fff" opacity=".9" transform="translate({x} {y}) scale({s})">'
            '<ellipse cx="0" cy="0" rx="38" ry="16"/><ellipse cx="28" cy="-10" rx="26" ry="18"/>'
            '<ellipse cx="-24" cy="-6" rx="22" ry="14"/><ellipse cx="54" cy="2" rx="22" ry="12"/></g>')


def oak(x, y, s=1.0, rnd=None):
    rnd = rnd or random.Random(int(x * 7 + y))
    blobs = []
    for _ in range(14):
        bx = rnd.uniform(-70, 70)
        by = rnd.uniform(-110, -40)
        r = rnd.uniform(28, 46)
        shade = rnd.choice(["#2f7d3a", "#3a8f45", "#276b31", "#459c4c"])
        blobs.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{r:.0f}" fill="{shade}"/>')
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<ellipse cx="0" cy="4" rx="70" ry="12" fill="#000" opacity=".12"/>'
            '<path d="M-9 4 L-6 -60 Q-30 -80 -44 -90 M6 -60 Q30 -82 46 -92 M-6 -60 L9 4 Z" stroke="#6b4a2b" stroke-width="10" fill="#6b4a2b" stroke-linecap="round"/>'
            + "".join(blobs) + '</g>')


def house(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<rect x="0" y="60" width="300" height="150" fill="url(#stone)"/>'
            '<polygon points="-18,64 150,-10 318,64" fill="#5b4636"/>'
            '<polygon points="-18,64 150,-10 318,64" fill="none" stroke="#3f3024" stroke-width="4"/>'
            '<rect x="215" y="30" width="26" height="40" fill="#7a5c45"/>'
            '<rect x="125" y="120" width="50" height="90" fill="#7a4f2e" rx="3"/>'
            '<circle cx="165" cy="168" r="3" fill="#e8c26b"/>'
            '<rect x="30" y="100" width="62" height="56" fill="#cfe9f7" stroke="#fff" stroke-width="6"/>'
            '<path d="M61 100v56M30 128h62" stroke="#fff" stroke-width="4"/>'
            '<rect x="208" y="100" width="62" height="56" fill="#cfe9f7" stroke="#fff" stroke-width="6"/>'
            '<path d="M239 100v56M208 128h62" stroke="#fff" stroke-width="4"/>'
            '<rect x="110" y="206" width="80" height="8" fill="#bfb29a"/>'
            '<path d="M0 60h300" stroke="#cdbb98" stroke-width="3"/></g>')


def shrubs(x, y, n, rnd, w=120):
    out = []
    for i in range(n):
        cx = x + i * (w / max(n - 1, 1))
        r = rnd.uniform(14, 22)
        out.append(f'<circle cx="{cx:.0f}" cy="{y - r * .6:.0f}" r="{r:.0f}" fill="{rnd.choice(["#2e7d32", "#38853d", "#25692b"])}"/>')
        if rnd.random() < .6:
            out.append(f'<circle cx="{cx + rnd.uniform(-8, 8):.0f}" cy="{y - r * 1.1:.0f}" r="4" fill="{rnd.choice(["#f2b632", "#e86a92", "#f5f0e6", "#b06bd6"])}"/>')
    return "".join(out)


def lawn(y0, w, h, stripes=True, patchy=False, rnd=None):
    rnd = rnd or random.Random(1)
    parts = [f'<rect x="0" y="{y0}" width="{w}" height="{h - y0}" fill="url(#{"dirt" if patchy else "lawn"})"/>']
    if stripes and not patchy:
        n = 9
        for i in range(n):
            # perspective stripes converging toward the house
            x1 = -w * .3 + i * (w * 1.6 / n)
            x2 = x1 + (w * 1.6 / n) / 2
            t1 = w * .25 + i * (w * .5 / n)
            t2 = t1 + (w * .5 / n) / 2
            parts.append(f'<polygon points="{t1:.0f},{y0} {t2:.0f},{y0} {x2:.0f},{h} {x1:.0f},{h}" fill="#fff" opacity=".07"/>')
        for _ in range(260):
            gx, gy = rnd.uniform(0, w), rnd.uniform(y0 + 6, h)
            ln = 3 + (gy - y0) / (h - y0) * 9
            parts.append(f'<path d="M{gx:.0f} {gy:.0f}l{rnd.uniform(-2, 2):.1f} {-ln:.1f}" stroke="{rnd.choice(["#2f8f3e", "#5cbf60", "#237a33"])}" stroke-width="1.6" stroke-linecap="round"/>')
    if patchy:
        for _ in range(26):
            px, py = rnd.uniform(0, w), rnd.uniform(y0 + 10, h)
            rx = rnd.uniform(20, 80) * (0.5 + (py - y0) / (h - y0))
            col = rnd.choice(["#a7a24f", "#8c9a46", "#b9a65c", "#7f8f3d"])
            parts.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rx:.0f}" ry="{rx * .35:.0f}" fill="{col}" opacity=".85"/>')
        for _ in range(140):
            gx, gy = rnd.uniform(0, w), rnd.uniform(y0 + 6, h)
            parts.append(f'<path d="M{gx:.0f} {gy:.0f}l{rnd.uniform(-3, 3):.1f} {-rnd.uniform(3, 8):.1f}" stroke="{rnd.choice(["#8a7a3c", "#6f7d34", "#b49a55"])}" stroke-width="1.5"/>')
        for _ in range(18):
            cx, cy = rnd.uniform(0, w), rnd.uniform(y0 + 20, h)
            parts.append(f'<path d="M{cx:.0f} {cy:.0f}l{rnd.uniform(10, 30):.0f} {rnd.uniform(-4, 4):.0f}" stroke="#7a5532" stroke-width="1.2" opacity=".6"/>')
    return "".join(parts)


def scene(w, h, patchy=False, seed=3, with_house=True, extras=""):
    rnd = random.Random(seed)
    y0 = int(h * .62)
    body = [f'<rect width="{w}" height="{h}" fill="url(#sky)"/>',
            f'<circle cx="{w * .86:.0f}" cy="{h * .16:.0f}" r="34" fill="#ffe08a"/>',
            f'<circle cx="{w * .86:.0f}" cy="{h * .16:.0f}" r="52" fill="#ffe08a" opacity=".25"/>',
            cloud(w * .18, h * .14, 1), cloud(w * .55, h * .1, .8),
            f'<path d="M0 {y0 - 40} Q{w * .25} {y0 - 80} {w * .5} {y0 - 46} T{w} {y0 - 56} V{y0} H0Z" fill="#9cc79a" opacity=".7"/>']
    if with_house:
        body.append(house(w * .5 - 150, y0 - 214, 1))
        body.append(oak(w * .14, y0 + 8, 1.15, rnd))
    body.append(lawn(y0, w, h, patchy=patchy, rnd=rnd))
    if with_house:
        # walkway
        body.append(f'<polygon points="{w * .5 - 30},{y0} {w * .5 + 30},{y0} {w * .5 + 90},{h} {w * .5 - 90},{h}" fill="#e4d6bb"/>')
        body.append(f'<polygon points="{w * .5 - 30},{y0} {w * .5 + 30},{y0} {w * .5 + 90},{h} {w * .5 - 90},{h}" fill="none" stroke="#cdbb98" stroke-width="2"/>')
        # beds
        bed = "#5a3e26" if not patchy else "#7a5a3a"
        body.append(f'<path d="M{w * .5 - 160} {y0} h120 q-20 24 -150 26 z" fill="{bed}"/>')
        body.append(f'<path d="M{w * .5 + 40} {y0} h120 q10 24 -100 26 z" fill="{bed}"/>')
        if not patchy:
            body.append(shrubs(w * .5 - 150, y0 + 8, 5, rnd, 100))
            body.append(shrubs(w * .5 + 60, y0 + 8, 5, rnd, 90))
        else:
            body.append(shrubs(w * .5 - 150, y0 + 8, 2, rnd, 100).replace("#2e7d32", "#6f7d3a").replace("#38853d", "#7d8a44").replace("#25692b", "#66733a"))
    body.append(extras)
    return svg(w, h, "".join(body), SKY + GRASS + DIRT + LIME)


# ---------- hero + before/after ----------
save("hero-lawn.svg", scene(720, 520, seed=5))
save("after-yard.svg", scene(800, 500, seed=9))
save("before-yard.svg", scene(800, 500, patchy=True, seed=9))


# ---------- grass close-ups ----------
def grass_closeup(name, base, cols, blade_w, blade_h, n, curve, seed, runners=False, soft=False):
    rnd = random.Random(seed)
    w, h = 640, 400
    parts = [f'<rect width="{w}" height="{h}" fill="{base}"/>']
    if runners:
        for _ in range(6):
            y = rnd.uniform(80, 380)
            parts.append(f'<path d="M-20 {y:.0f} Q{w / 2} {y + rnd.uniform(-60, 60):.0f} {w + 20} {y + rnd.uniform(-40, 40):.0f}" stroke="#5f7d3a" stroke-width="6" fill="none" opacity=".55"/>')
    for i in range(n):
        x = rnd.uniform(-10, w + 10)
        y = rnd.uniform(40, h + 60)
        bh = blade_h * rnd.uniform(.6, 1.2)
        bend = rnd.uniform(-curve, curve)
        bw = blade_w * rnd.uniform(.7, 1.3)
        c = rnd.choice(cols)
        parts.append(
            f'<path d="M{x - bw:.1f} {y:.1f} Q{x + bend * .4:.1f} {y - bh * .55:.1f} {x + bend:.1f} {y - bh:.1f} '
            f'Q{x + bend * .4 + bw * .3:.1f} {y - bh * .5:.1f} {x + bw:.1f} {y:.1f}Z" fill="{c}"/>')
        if blade_w > 5 and rnd.random() < .5:
            parts.append(f'<path d="M{x:.1f} {y:.1f} Q{x + bend * .4:.1f} {y - bh * .55:.1f} {x + bend:.1f} {y - bh:.1f}" stroke="#fff" stroke-opacity=".18" stroke-width="1" fill="none"/>')
    defs = ('<linearGradient id="light" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>')
    parts.append(f'<rect width="{w}" height="{h}" fill="url(#light)"/>')
    if soft:
        parts.append(f'<rect width="{w}" height="{h}" fill="#bcd6c0" opacity=".12"/>')
    save(name, svg(w, h, "".join(parts), defs))


grass_closeup("grass-st-augustine.svg", "#1f5e2a", ["#2e8b3a", "#3c9e45", "#27793a", "#4aae50", "#358f3f"], 9, 110, 520, 40, 11, runners=True)
grass_closeup("grass-bermuda.svg", "#2a6a2c", ["#4aa548", "#5bb956", "#3c943d", "#6cc461"], 2.2, 70, 1900, 22, 12)
grass_closeup("grass-zoysia.svg", "#1c5a2a", ["#3a9a48", "#2f8a3e", "#47a853", "#2a7d38"], 3.6, 60, 1600, 18, 13)
grass_closeup("grass-buffalo.svg", "#4b6b48", ["#7fa37a", "#8db488", "#6f9a6b", "#9cbf95"], 2.6, 90, 1100, 60, 14, soft=True)


# ---------- gallery ----------
W, H = 800, 600
save("gallery-1.svg", scene(W, H, seed=21))


def backyard(seed):
    rnd = random.Random(seed)
    y0 = int(H * .5)
    fence = "".join(f'<rect x="{x}" y="{y0 - 120}" width="38" height="124" fill="{rnd.choice(["#b78a5c", "#a97d50", "#c09366"])}"/>' for x in range(0, W, 40))
    body = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + cloud(150, 70) + cloud(520, 50, .7) + fence +
            f'<rect x="0" y="{y0 - 80}" width="{W}" height="6" fill="#8a6440"/>' +
            lawn(y0, W, H, rnd=rnd) + oak(620, y0 + 40, 1.4, rnd) +
            f'<path d="M0 {y0} h260 q-40 40 -260 50z" fill="#5a3e26"/>' + shrubs(20, y0 + 20, 6, rnd, 200))
    return svg(W, H, body, SKY + GRASS)


save("gallery-2.svg", backyard(22))


def pallets(seed):
    rnd = random.Random(seed)
    y0 = int(H * .55)
    parts = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', cloud(160, 80), cloud(600, 60, .8),
             f'<rect x="0" y="{y0}" width="{W}" height="{H - y0}" fill="#c7b08a"/>',
             f'<rect x="0" y="{y0}" width="{W}" height="{H - y0}" fill="url(#lawn)" opacity=".0"/>']
    for px in (90, 430):
        base_y = y0 + 150
        parts.append(f'<rect x="{px - 10}" y="{base_y}" width="300" height="24" fill="#a9825a"/>')
        parts.append(f'<rect x="{px}" y="{base_y + 24}" width="30" height="14" fill="#8a6440"/><rect x="{px + 125}" y="{base_y + 24}" width="30" height="14" fill="#8a6440"/><rect x="{px + 250}" y="{base_y + 24}" width="30" height="14" fill="#8a6440"/>')
        for row in range(5):
            for col in range(5):
                cx = px + 28 + col * 56
                cy = base_y - 26 - row * 46
                parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="30" ry="24" fill="#6b4a2b"/>')
                parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="30" ry="24" fill="none" stroke="#3f8f3e" stroke-width="9"/>')
                parts.append(f'<path d="M{cx - 18} {cy} a18 14 0 1 0 36 0 a12 9 0 1 0 -24 0" fill="none" stroke="#3f8f3e" stroke-width="5"/>')
    return svg(W, H, "".join(parts), SKY + GRASS)


save("gallery-3.svg", pallets(23))


def stone_path(seed):
    rnd = random.Random(seed)
    parts = [f'<rect width="{W}" height="{H}" fill="#2a7a36"/>']
    for _ in range(1500):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        parts.append(f'<path d="M{x:.0f} {y:.0f}l{rnd.uniform(-2, 2):.1f} -{rnd.uniform(4, 9):.1f}" stroke="{rnd.choice(["#3a9a48", "#47a853", "#2f8a3e"])}" stroke-width="2.2" stroke-linecap="round"/>')
    for i in range(7):
        cx = 140 + i * 95 + rnd.uniform(-15, 15)
        cy = 520 - i * 70 + rnd.uniform(-10, 10)
        s = 1 - i * .07
        parts.append(f'<ellipse cx="{cx + 4:.0f}" cy="{cy + 6:.0f}" rx="{62 * s:.0f}" ry="{32 * s:.0f}" fill="#000" opacity=".2"/>')
        parts.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{62 * s:.0f}" ry="{32 * s:.0f}" fill="{rnd.choice(["#e9dcc2", "#ddd0b4", "#efe4cd"])}"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    vig = '<radialGradient id="vig"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></radialGradient>'
    return svg(W, H, "".join(parts), vig)


save("gallery-4.svg", stone_path(24))


def commercial(seed):
    rnd = random.Random(seed)
    y0 = 300
    parts = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', cloud(200, 70), cloud(640, 90, .7),
             f'<rect x="120" y="110" width="560" height="{y0 - 110}" fill="#d9d4c8"/>',
             f'<rect x="120" y="100" width="560" height="16" fill="#6b6459"/>']
    for x in range(150, 660, 70):
        parts.append(f'<rect x="{x}" y="140" width="50" height="110" fill="#8fb8cc" stroke="#fff" stroke-width="3"/>')
    parts.append(f'<rect x="370" y="200" width="60" height="{y0 - 200}" fill="#5c7f8f"/>')
    parts.append(lawn(y0, W, 380, rnd=rnd))
    parts.append(f'<rect x="0" y="380" width="{W}" height="{H - 380}" fill="#4a4d52"/>')
    parts.append(f'<rect x="0" y="376" width="{W}" height="8" fill="#c9c4b8"/>')
    for x in range(30, W, 120):
        parts.append(f'<rect x="{x}" y="440" width="6" height="120" fill="#fff" opacity=".8"/>')
    for x in (60, 300, 540):
        parts.append(oak(x, y0 + 60, .55, rnd))
    return svg(W, H, "".join(parts), SKY + GRASS)


save("gallery-5.svg", commercial(25))


def soil(seed):
    rnd = random.Random(seed)
    parts = [f'<rect width="{W}" height="{H}" fill="#8a6440"/>']
    for i in range(0, H + 40, 26):
        parts.append(f'<path d="M-20 {i} Q{W / 2} {i + rnd.uniform(-14, 14):.0f} {W + 20} {i}" stroke="#6e4e30" stroke-width="10" fill="none" opacity=".6"/>')
        parts.append(f'<path d="M-20 {i + 9} Q{W / 2} {i + 9 + rnd.uniform(-10, 10):.0f} {W + 20} {i + 9}" stroke="#a57c50" stroke-width="5" fill="none" opacity=".5"/>')
    for _ in range(400):
        parts.append(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, H):.0f}" r="{rnd.uniform(1, 3.5):.1f}" fill="{rnd.choice(["#5a3e26", "#b08a5c", "#73512f"])}"/>')
    # edge of fresh sod
    parts.append(f'<path d="M520 0 L{W} 0 L{W} {H} L620 {H} Q560 300 520 0Z" fill="#2f8a3e"/>')
    for _ in range(500):
        x = rnd.uniform(560, W)
        y = rnd.uniform(0, H)
        parts.append(f'<path d="M{x:.0f} {y:.0f}l{rnd.uniform(-2, 2):.1f} -{rnd.uniform(4, 9):.1f}" stroke="{rnd.choice(["#3a9a48", "#4fae55", "#2a7d38"])}" stroke-width="2" stroke-linecap="round"/>')
    # rake
    parts.append('<path d="M120 560 L420 140" stroke="#c99a5c" stroke-width="12" stroke-linecap="round"/>')
    parts.append('<path d="M370 120 l110 78" stroke="#555" stroke-width="12" stroke-linecap="round"/>')
    for k in range(7):
        parts.append(f'<path d="M{378 + k * 15} {126 + k * 11} l-12 16" stroke="#555" stroke-width="5" stroke-linecap="round"/>')
    return svg(W, H, "".join(parts))


save("gallery-6.svg", soil(26))


# ---------- map ----------
TOWNS = {  # approx relative positions (x, y) in a 600x520 frame
    "Liberty Hill": (150, 95), "Georgetown": (330, 80), "Leander": (200, 150), "Hutto": (430, 145),
    "Cedar Park": (220, 200), "Round Rock": (340, 175), "Pflugerville": (380, 230), "Manor": (450, 285),
    "Lakeway": (120, 285), "Bee Cave": (130, 335), "Westlake": (225, 320), "Austin": (300, 320),
    "Dripping Springs": (80, 420), "Buda": (270, 440), "Kyle": (250, 485), "Bastrop": (530, 380),
}


def map_svg():
    w, h = 600, 520
    p = [f'<rect width="{w}" height="{h}" rx="22" fill="#eef6ef"/>',
         '<path d="M40 470 C140 380 160 300 260 280 S420 230 560 110" stroke="#cfe3d3" stroke-width="40" fill="none" stroke-linecap="round"/>',
         # Colorado River / Lake Travis
         '<path d="M30 250 Q90 270 140 300 T230 300 Q300 320 330 330 T470 360 Q520 370 590 420" stroke="#8cc6e6" stroke-width="7" fill="none" stroke-linecap="round"/>',
         # I-35 and 183 / 71
         '<path d="M360 20 L340 170 L310 300 L265 500" stroke="#f2b632" stroke-width="5" fill="none" stroke-dasharray="14 8"/>',
         '<path d="M180 30 L230 210 L300 320 L560 370" stroke="#d7c9ae" stroke-width="4" fill="none"/>',
         f'<circle cx="300" cy="320" r="190" fill="#22a052" opacity=".08"/>',
         f'<circle cx="300" cy="320" r="120" fill="#22a052" opacity=".08"/>']
    for name, (x, y) in TOWNS.items():
        big = name == "Austin"
        r = 11 if big else 6
        p.append(f'<circle cx="{x}" cy="{y}" r="{r + 4}" fill="#fff"/><circle cx="{x}" cy="{y}" r="{r}" fill="{"#14532d" if big else "#22a052"}"/>')
        anchor = "end" if x > 460 else "start"
        dx = -14 if anchor == "end" else 14
        p.append(f'<text x="{x + dx}" y="{y + 5}" text-anchor="{anchor}" font-family="system-ui,Segoe UI,Arial" font-size="{18 if big else 14}" font-weight="{800 if big else 600}" fill="#0f3d22">{name}</text>')
    p.append('<text x="24" y="40" font-family="system-ui,Segoe UI,Arial" font-size="13" font-weight="800" letter-spacing="2" fill="#56645b">CENTRAL TEXAS SERVICE AREA</text>')
    save("map.svg", svg(w, h, "".join(p)))


map_svg()


# ---------- icons (48x48, two-tone) ----------
G, D, A = "#22a052", "#14532d", "#f2b632"
ICONS = {
    "leaf": f'<path d="M10 38 C10 18 22 8 40 8 C40 28 30 40 12 40Z" fill="{G}"/><path d="M10 40 L30 20" stroke="{D}" stroke-width="3" stroke-linecap="round"/>',
    "shovel": f'<path d="M30 6 l12 12" stroke="{D}" stroke-width="4" stroke-linecap="round"/><path d="M36 12 L18 30" stroke="#8a6440" stroke-width="4" stroke-linecap="round"/><path d="M20 24 L24 28 L14 40 C10 44 4 38 8 34Z" fill="{G}"/>',
    "calendar": f'<rect x="6" y="10" width="36" height="32" rx="5" fill="#fff" stroke="{D}" stroke-width="3"/><rect x="6" y="10" width="36" height="9" rx="4" fill="{G}"/><path d="M15 6v8M33 6v8" stroke="{D}" stroke-width="3" stroke-linecap="round"/><path d="M16 30l5 5 10-10" stroke="{G}" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
    "shield": f'<path d="M24 4 L40 10 V22 C40 33 33 40 24 44 C15 40 8 33 8 22 V10Z" fill="{G}"/><path d="M16 24l6 6 11-12" stroke="#fff" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
    "roll": f'<ellipse cx="14" cy="26" rx="10" ry="12" fill="#6b4a2b"/><ellipse cx="14" cy="26" rx="10" ry="12" fill="none" stroke="{G}" stroke-width="4"/><path d="M14 14 H40 V38 H14" fill="{G}"/><path d="M14 14 H40 M14 38 H40" stroke="{D}" stroke-width="2"/><circle cx="14" cy="26" r="4" fill="none" stroke="{G}" stroke-width="2.5"/>',
    "soil": f'<path d="M4 30 H44 V42 H4Z" fill="#8a6440"/><path d="M4 30 Q14 26 24 30 T44 30" fill="#a57c50"/><path d="M12 30 V18 M12 22 l-5 -4 M12 20 l5 -5 M30 30 V16 M30 20 l-6 -5 M30 18 l6 -6" stroke="{G}" stroke-width="3" stroke-linecap="round"/>',
    "house": f'<path d="M6 22 L24 8 L42 22" stroke="{D}" stroke-width="3.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M11 20 V38 H37 V20" fill="#fff" stroke="{D}" stroke-width="3"/><rect x="20" y="27" width="8" height="11" fill="{A}"/><path d="M2 42 H46" stroke="{G}" stroke-width="5" stroke-linecap="round"/>',
    "building": f'<rect x="8" y="8" width="22" height="32" fill="#fff" stroke="{D}" stroke-width="3"/><rect x="30" y="18" width="12" height="22" fill="#fff" stroke="{D}" stroke-width="3"/><path d="M14 15h4M22 15h4M14 23h4M22 23h4M14 31h4M22 31h4" stroke="{G}" stroke-width="3"/><path d="M2 42 H46" stroke="{G}" stroke-width="5" stroke-linecap="round"/>',
    "truck": f'<rect x="4" y="14" width="24" height="18" rx="2" fill="{G}"/><path d="M28 20 H37 L43 27 V32 H28Z" fill="#fff" stroke="{D}" stroke-width="3" stroke-linejoin="round"/><circle cx="13" cy="35" r="5" fill="{D}"/><circle cx="35" cy="35" r="5" fill="{D}"/><path d="M8 20h16M8 26h16" stroke="#fff" stroke-width="2" opacity=".6"/>',
    "drop": f'<path d="M24 5 C24 5 38 22 38 31 A14 14 0 0 1 10 31 C10 22 24 5 24 5Z" fill="#4aa8d8"/><path d="M17 31 a7 7 0 0 0 7 7" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>',
}
for k, v in ICONS.items():
    save(f"icon-{k}.svg", svg(48, 48, v))

# ---------- logo / favicon / decorative blades ----------
LOGO_BODY = (f'<rect width="64" height="64" rx="16" fill="{D}"/>'
             f'<path d="M14 50 C16 34 18 24 22 14 C24 26 25 36 26 50Z" fill="{G}"/>'
             f'<path d="M24 50 C27 30 31 20 38 10 C38 26 36 38 35 50Z" fill="#4cc46a"/>'
             f'<path d="M34 50 C38 36 42 28 50 22 C47 34 46 42 46 50Z" fill="{G}"/>'
             f'<rect x="10" y="48" width="44" height="6" rx="3" fill="{A}"/>')
save("logo.svg", svg(64, 64, LOGO_BODY))
save("favicon.svg", svg(64, 64, LOGO_BODY))

rnd = random.Random(99)
blades = []
for i in range(60):
    x = i * 7 + rnd.uniform(-3, 3)
    hgt = rnd.uniform(80, 200)
    bend = rnd.uniform(-30, 30)
    blades.append(f'<path d="M{x - 3:.0f} 220 Q{x + bend * .4:.0f} {220 - hgt * .55:.0f} {x + bend:.0f} {220 - hgt:.0f} Q{x + bend * .3 + 1:.0f} {220 - hgt * .5:.0f} {x + 3:.0f} 220Z" fill="#fff"/>')
save("blades.svg", svg(420, 220, "".join(blades)))

print("art written to", OUT)
