#!/usr/bin/env python3
"""Spider-Verse-inspired comic artwork for the profile README (original art).

    assets/v-hero.svg       night city, swinging web-slinger silhouette, name
    assets/v-about.svg      about-me comic panels
    assets/v-h-*.svg        comic caption headings
    assets/v-end.svg        "to be continued" footer

Run: python .github/scripts/verse.py
"""
import html
import os
import random

OUT = "assets"
RED, BLUE, INK, WHITE, YELLOW = "#e8132b", "#2ec5ff", "#0a0a0f", "#f5f5f5", "#ffe14d"
COMIC = "Bangers,Impact,'Arial Black','Helvetica Neue',sans-serif"
BODY = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
esc = html.escape


def defs_common(w, h):
    return f"""
  <pattern id="dotsR" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4" cy="4" r="1.8" fill="{RED}"/></pattern>
  <pattern id="dotsB" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4" cy="4" r="1.6" fill="{BLUE}"/></pattern>
  <pattern id="dotsW" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3" cy="3" r="1.1" fill="#fff"/></pattern>
  <radialGradient id="gTR" cx="100%" cy="0%" r="65%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <radialGradient id="gBL" cx="0%" cy="100%" r="60%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <mask id="mTR"><rect width="{w}" height="{h}" fill="url(#gTR)"/></mask>
  <mask id="mBL"><rect width="{w}" height="{h}" fill="url(#gBL)"/></mask>"""


def glitch_loop(cycle=4.2, bursts=((0.62, 0.66), (0.70, 0.72), (0.9, 0.93))):
    """values/keyTimes for an on-off glitch, for use with calcMode=discrete."""
    vals, keys = ["0"], ["0"]
    for a, b in bursts:
        vals += ["1", "0"]
        keys += [f"{a}", f"{b}"]
    return ";".join(vals), ";".join(keys), cycle


def comic_text(x, y, text, size, fill=RED, offset=True, anchor="start", skew=-8, glitch=True, width=None):
    """Bold comic text with black outline, permanent blue misprint and glitch."""
    tl = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if width else ""
    base = (f'font-family="{COMIC}" font-size="{size}" font-weight="900" text-anchor="{anchor}" '
            f'letter-spacing="2"{tl}')
    t = esc(text)
    out = [f'<g transform="translate({x} {y}) skewX({skew})">']
    if offset:
        out.append(f'<text x="-5" y="4" {base} fill="{BLUE}">{t}</text>')
    if glitch:
        v, k, c = glitch_loop()
        out.append(f'<text x="7" y="0" {base} fill="{RED}" opacity="0">{t}'
                   f'<animate attributeName="opacity" values="{v}" keyTimes="{k}" calcMode="discrete" dur="{c}s" repeatCount="indefinite"/></text>')
        out.append(f'<text x="-9" y="0" {base} fill="{BLUE}" opacity="0">{t}'
                   f'<animate attributeName="opacity" values="{v}" keyTimes="{k}" calcMode="discrete" dur="{c}s" repeatCount="indefinite"/></text>')
    out.append(f'<text x="0" y="0" {base} fill="{fill}" stroke="{INK}" stroke-width="{max(3, size / 12):.1f}" '
               f'stroke-linejoin="round" paint-order="stroke">{t}</text>')
    out.append(f'<text x="0" y="0" {base} fill="url(#dotsW)" opacity=".18">{t}</text>')
    out.append("</g>")
    return "".join(out)


def web_corner(x, y, sx, sy, r=90, color="#ffffff", op=0.22):
    """Simple radial web in a corner. sx/sy = +1/-1 direction."""
    spokes = [0, 22, 45, 68, 90]
    import math
    lines = []
    for a in spokes:
        rad = math.radians(a)
        lines.append(f'<line x1="{x}" y1="{y}" x2="{x + sx * r * math.cos(rad):.1f}" y2="{y + sy * r * math.sin(rad):.1f}"/>')
    for k in (0.3, 0.55, 0.8, 1.0):
        pts = []
        for a in spokes:
            rad = math.radians(a)
            pts.append(f"{x + sx * r * k * math.cos(rad):.1f},{y + sy * r * k * math.sin(rad):.1f}")
        d = "M" + " Q".join(
            f"{x + sx * r * k * 0.8 * math.cos(math.radians((spokes[i] + spokes[i - 1]) / 2)):.1f},"
            f"{y + sy * r * k * 0.8 * math.sin(math.radians((spokes[i] + spokes[i - 1]) / 2)):.1f} {p}"
            if i else p for i, p in enumerate(pts))
        lines.append(f'<path d="{d}" fill="none"/>')
    return f'<g stroke="{color}" stroke-width="1.2" opacity="{op}">{"".join(lines)}</g>'


def burst(cx, cy, r, text, size=22, fill=YELLOW):
    import math
    pts = []
    for i in range(24):
        rr = r if i % 2 == 0 else r * 0.62
        a = math.pi * 2 * i / 24
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * 0.72 * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<text x="{cx}" y="{cy + size * 0.36:.1f}" text-anchor="middle" font-family="{COMIC}" font-size="{size}" '
            f'font-weight="900" fill="{INK}" transform="rotate(-8 {cx} {cy})">{esc(text)}</text>')


# ---------------------------------------------------------------------------
TAGFONT = "'Segoe Script','Brush Script MT','Marker Felt','Comic Sans MS',cursive"


def brick_defs():
    return f"""
  <pattern id="brick" width="48" height="24" patternUnits="userSpaceOnUse">
    <rect width="48" height="24" fill="#3a1416"/>
    <rect x="1" y="1" width="46" height="10" fill="#5a1d1f"/><rect x="-23" y="13" width="46" height="10" fill="#4e1a1c"/><rect x="25" y="13" width="46" height="10" fill="#561c1e"/>
    <rect x="3" y="2" width="12" height="3" fill="#6b2526" opacity=".5"/><rect x="30" y="16" width="9" height="3" fill="#6b2526" opacity=".5"/>
  </pattern>
  <linearGradient id="paint" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{RED}"/><stop offset=".45" stop-color="#ff3fa4"/><stop offset=".75" stop-color="#9b5cff"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
  <linearGradient id="paint2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="#ff8a1f"/></linearGradient>
  <filter id="spray" x="-10%" y="-30%" width="120%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="3"/></filter>
  <filter id="mist" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>"""


def splatter(rng, cx, cy, r, color, n=40):
    out = []
    for _ in range(n):
        import math
        a = rng.uniform(0, math.tau)
        d = abs(rng.gauss(0, r))
        out.append(f'<circle cx="{cx + d * math.cos(a):.1f}" cy="{cy + d * math.sin(a) * .7:.1f}" r="{rng.uniform(.6, 2.2):.1f}"/>')
    return f'<g fill="{color}" opacity=".75">{"".join(out)}</g>'


def drips_under(rng, x0, x1, y, color, n=9, maxlen=30, t0=0.0):
    out = []
    for i in range(n):
        x = rng.uniform(x0, x1)
        L = rng.uniform(8, maxlen)
        w = rng.uniform(2.5, 5)
        b = t0 + rng.uniform(0, 1.2)
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="0" rx="{w / 2:.1f}" fill="{color}">'
                   f'<animate attributeName="height" from="0" to="{L:.1f}" begin="{b:.2f}s" dur="1.6s" fill="freeze"/></rect>'
                   f'<circle cx="{x + w / 2:.1f}" cy="{y}" r="0" fill="{color}">'
                   f'<animate attributeName="cy" from="{y}" to="{y + L:.1f}" begin="{b:.2f}s" dur="1.6s" fill="freeze"/>'
                   f'<animate attributeName="r" from="0" to="{w * .75:.1f}" begin="{b:.2f}s" dur=".5s" fill="freeze"/></circle>')
    return "".join(out)


def graffiti(x, y, text, size, fill="url(#paint)", rot=-4, width=None, reveal=0.2):
    """Spray-painted graffiti piece: white outer line, black outline, gradient fill, 3D shadow."""
    tl = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if width else ""
    base = f'font-family="{COMIC}" font-size="{size}" font-weight="900" letter-spacing="3"{tl}'
    t = esc(text)
    W_ = width or len(text) * size * .6
    cid = f"rv{abs(hash(text)) % 9999}"
    return (f'<clipPath id="{cid}"><rect x="-30" y="{-size * 1.2}" height="{size * 2.2}" width="0">'
            f'<animate attributeName="width" from="0" to="{W_ + 80:.0f}" begin="{reveal}s" dur="1.3s" fill="freeze"/></rect></clipPath>'
            f'<g transform="translate({x} {y}) rotate({rot}) skewX(-10)"><g clip-path="url(#{cid})">'
            f'<text x="0" y="0" {base} fill="#ffffff" stroke="#ffffff" stroke-width="{size / 4:.0f}" stroke-linejoin="round" filter="url(#spray)">{t}</text>'
            f'<text x="7" y="7" {base} fill="{INK}" stroke="{INK}" stroke-width="{size / 7:.0f}" stroke-linejoin="round">{t}</text>'
            f'<text x="0" y="0" {base} fill="{INK}" stroke="{INK}" stroke-width="{size / 7:.0f}" stroke-linejoin="round">{t}</text>'
            f'<text x="0" y="0" {base} fill="{fill}">{t}</text>'
            f'<text x="0" y="0" {base} fill="url(#dotsW)" opacity=".22">{t}</text>'
            f'</g></g>')


def tag(x, y, text, size, color, rot, op=.85):
    return (f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" font-family="{TAGFONT}" font-size="{size}" '
            f'font-weight="700" font-style="italic" fill="{color}" stroke="{INK}" stroke-width="1.2" paint-order="stroke" '
            f'opacity="{op}" filter="url(#spray)">{esc(text)}</text>')


def crown(x, y, s, color):
    return (f'<path d="M{x} {y} l{s * .25} {-s * .7} l{s * .25} {s * .45} l{s * .25} {-s * .7} l{s * .25} {s * .45} '
            f'l{s * .25} {-s * .7} l{s * .2} {s * 1.2}z" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" opacity=".85"/>')


def train(y):
    """Graffiti-bombed subway train (3 cars) rolling along the elevated track."""
    cars = []
    pieces = [("WILD", RED, BLUE), ("BKLYN", "#9b5cff", YELLOW), ("ESSE", BLUE, RED)]
    for i, (word, c1, c2) in enumerate(pieces):
        cx = i * 236
        win = "".join(f'<rect x="{cx + 14 + k * 30}" y="{y + 6}" width="18" height="10" rx="2" fill="#1b2a36"/>' for k in range(7))
        cars.append(
            f'<rect x="{cx}" y="{y}" width="228" height="40" rx="5" fill="#8d96a0"/>'
            f'<rect x="{cx}" y="{y + 32}" width="228" height="4" fill="#5d646c"/>{win}'
            f'<path d="M{cx + 10} {y + 34} q30 -22 60 -6 q30 -18 70 -2 q40 -16 80 4 v6 h-210z" fill="{c1}" opacity=".9"/>'
            f'<text x="{cx + 114}" y="{y + 33}" text-anchor="middle" font-family="{COMIC}" font-size="17" font-weight="900" '
            f'fill="{c2}" stroke="{INK}" stroke-width="1.6" paint-order="stroke" transform="rotate(-3 {cx + 114} {y + 30})">{word}</text>'
            f'<circle cx="{cx + 30}" cy="{y + 42}" r="5" fill="#222"/><circle cx="{cx + 198}" cy="{y + 42}" r="5" fill="#222"/>')
    return (f'<g><g>{"".join(cars)}</g>'
            f'<animateTransform attributeName="transform" type="translate" from="900 0" to="-760 0" dur="9s" repeatCount="indefinite"/></g>')


def hero():
    W, H = 860, 430
    rng = random.Random(7)
    SKY_B = 262          # skyline base
    TRACK = 262          # elevated track top
    WALL = 300           # brick wall top
    bld, win = [], []
    x = -10
    while x < W:
        bw = rng.randint(34, 78)
        bh = rng.randint(70, 175)
        top = SKY_B - bh
        bld.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh}"/>')
        if rng.random() < 0.25:
            bld.append(f'<rect x="{x + bw / 2 - 9}" y="{top - 22}" width="18" height="16" rx="3"/>'
                       f'<path d="M{x + bw / 2 - 9} {top - 22} l9 -9 l9 9z"/>'
                       f'<rect x="{x + bw / 2 - 7}" y="{top - 6}" width="2" height="6"/><rect x="{x + bw / 2 + 5}" y="{top - 6}" width="2" height="6"/>')
        for wy in range(top + 10, SKY_B - 8, 14):
            for wx in range(x + 6, x + bw - 8, 11):
                if rng.random() < 0.28:
                    c = rng.choice(["#ffd36b", "#ffd36b", "#ff6b7d", "#7fd8ff"])
                    fl = ""
                    if rng.random() < 0.12:
                        d = rng.uniform(2, 6)
                        fl = (f'<animate attributeName="opacity" values=".85;.15;.85" dur="{d:.1f}s" '
                              f'begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>')
                    win.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="{c}" opacity=".85">{fl}</rect>')
        x += bw + rng.randint(-4, 6)

    # swinging silhouette
    ax, ay, L = 772, -40, 140
    hx, hy = ax, ay + L
    figure = f"""
      <line x1="{ax}" y1="{ay}" x2="{hx}" y2="{hy}" stroke="#fff" stroke-width="1.6" opacity=".9"/>
      <g stroke-linecap="round" stroke-linejoin="round" fill="none">
        <g stroke="{RED}" stroke-width="11">
          <path d="M{hx} {hy} L{hx - 4} {hy + 22}"/><path d="M{hx - 4} {hy + 22} L{hx + 6} {hy + 52}"/>
          <path d="M{hx + 6} {hy + 52} L{hx + 26} {hy + 62} L{hx + 20} {hy + 84}"/>
          <path d="M{hx + 6} {hy + 52} L{hx - 10} {hy + 70} L{hx + 2} {hy + 86}"/>
          <path d="M{hx - 2} {hy + 28} L{hx - 24} {hy + 38} L{hx - 34} {hy + 28}"/>
        </g>
        <g stroke="{INK}" stroke-width="6.5">
          <path d="M{hx} {hy} L{hx - 4} {hy + 22}"/><path d="M{hx - 4} {hy + 22} L{hx + 6} {hy + 52}"/>
          <path d="M{hx + 6} {hy + 52} L{hx + 26} {hy + 62} L{hx + 20} {hy + 84}"/>
          <path d="M{hx + 6} {hy + 52} L{hx - 10} {hy + 70} L{hx + 2} {hy + 86}"/>
          <path d="M{hx - 2} {hy + 28} L{hx - 24} {hy + 38} L{hx - 34} {hy + 28}"/>
        </g>
      </g>
      <circle cx="{hx - 12}" cy="{hy + 14}" r="9" fill="{INK}" stroke="{RED}" stroke-width="2.5"/>
      <path d="M{hx - 17} {hy + 12} l4 2 M{hx - 10} {hy + 14} l4 -2" stroke="#fff" stroke-width="2" stroke-linecap="round"/>"""
    figure = f'<g transform="translate({hx} {hy}) scale(1.45) translate({-hx} {-hy})">{figure}</g>'
    swing = (f'<g>{figure}<animateTransform attributeName="transform" type="rotate" '
             f'values="-34 {ax} {ay};16 {ax} {ay};-34 {ax} {ay}" keyTimes="0;.5;1" calcMode="spline" '
             f'keySplines=".45 0 .55 1;.45 0 .55 1" dur="2.8s" repeatCount="indefinite"/></g>')
    thwip = (f'<g opacity="0">{burst(650, 250, 44, "THWIP!", 21)}'
             f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.42;.56;.62;1" calcMode="discrete" dur="5.6s" repeatCount="indefinite"/></g>')

    # elevated subway track
    supports = "".join(f'<rect x="{sx}" y="{TRACK + 8}" width="8" height="{WALL - TRACK - 8}" fill="#15151c"/>' for sx in range(20, W, 110))
    track = (f'<rect x="0" y="{TRACK + 44}" width="{W}" height="6" fill="#1d1d26"/>{supports}'
             f'{train(TRACK)}'
             f'<rect x="0" y="{TRACK + 46}" width="{W}" height="5" fill="#2a2a35"/>'
             f'<g stroke="#2a2a35" stroke-width="2">' + "".join(
                 f'<line x1="{sx}" y1="{TRACK + 51}" x2="{sx + 18}" y2="{WALL}"/>' for sx in range(0, W, 36)) + '</g>')

    # brick wall + tags
    wall_tags = "".join([
        tag(30, WALL + 112, "esse", 30, BLUE, -8),
        tag(700, WALL + 40, "BK ♛", 24, YELLOW, 6),
        tag(612, WALL + 118, "NYC 4 life", 22, "#ff3fa4", -5),
        tag(150, WALL + 34, "thwip", 18, "#9b5cff", 4, .7),
        tag(770, WALL + 108, "2026", 20, WHITE, -10, .6),
        crown(546, WALL + 44, 34, YELLOW),
        splatter(rng, 90, WALL + 60, 22, RED),
        splatter(rng, 780, WALL + 75, 18, BLUE),
        splatter(rng, 470, WALL + 120, 14, YELLOW, 25),
    ])
    sub = (f'<g transform="translate(250 {WALL + 92}) rotate(-2) skewX(-8)">'
           f'<text x="0" y="0" font-family="{COMIC}" font-size="25" letter-spacing="3" fill="{WHITE}" stroke="{INK}" '
           f'stroke-width="5" stroke-linejoin="round" paint-order="stroke">INFORMATION TECHNOLOGY STUDENT</text></g>'
           + drips_under(rng, 262, 600, WALL + 96, WHITE, 6, 18, 1.8))

    name = (graffiti(46, 172, "ASHTON N. RUIZ", 84, width=590)
            + drips_under(rng, 70, 600, 186, "#ff3fa4", 11, 34, 1.3)
            + f'<ellipse cx="330" cy="150" rx="300" ry="50" fill="{RED}" opacity=".12" filter="url(#mist)"/>')
    tagline = (f'<g transform="translate(46 36) rotate(-3) skewX(-8)"><rect width="335" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>'
               f'<text x="12" y="21" font-family="{COMIC}" font-size="17" letter-spacing="1.5" fill="{INK}">FRIENDLY NEIGHBORHOOD IT STUDENT</text></g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ashton N. Ruiz, Information Technology Student, spray-painted as graffiti on a New York brick wall while a web-slinger swings over the city and a graffiti subway train rolls by.">
<title>ASHTON N. RUIZ: Information Technology Student</title>
<defs>{defs_common(W, H)}{brick_defs()}
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07070f"/><stop offset=".6" stop-color="#160812"/><stop offset="1" stop-color="#2a0a14"/></linearGradient>
  <linearGradient id="wallshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".3" stop-color="#000" stop-opacity=".1"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{WALL}" fill="url(#dotsR)" opacity=".3" mask="url(#mTR)"/>
  <circle cx="570" cy="86" r="56" fill="#f3e6e8" opacity=".14"/><circle cx="570" cy="86" r="56" fill="url(#dotsW)" opacity=".12"/>
  {web_corner(0, 0, 1, 1, 120)}
  <g fill="#050508">{"".join(bld)}</g>
  <g>{"".join(win)}</g>
  {track}
  <rect y="{WALL}" width="{W}" height="{H - WALL}" fill="url(#brick)"/>
  <rect y="{WALL}" width="{W}" height="{H - WALL}" fill="url(#wallshade)"/>
  <rect y="{WALL}" width="{W}" height="{H - WALL}" fill="url(#dotsB)" opacity=".18" mask="url(#mBL)"/>
  {wall_tags}
  {sub}
  {swing}
  {thwip}
  {tagline}
  {name}
</g>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="12" fill="none" stroke="{WHITE}" stroke-width="3"/>
</svg>
"""


# ---------------------------------------------------------------------------
def panel(x, y, w, h, bg, dots, delay, inner):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{delay}s" dur=".25s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 14" to="0 0" begin="{delay}s" dur=".25s" fill="freeze"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{dots})" opacity=".35"/>'
            f'{inner}<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{WHITE}" stroke-width="3"/></g>')


def caption(x, y, text, w=None, size=15, fill=YELLOW, color=INK):
    w = w or len(text) * size * 0.62 + 20
    return (f'<g transform="translate({x} {y}) skewX(-6)"><rect width="{w:.0f}" height="{size + 13}" fill="{fill}" stroke="{INK}" stroke-width="2.5"/>'
            f'<text x="10" y="{size + 5}" font-family="{COMIC}" font-size="{size}" letter-spacing="1.5" fill="{color}">{esc(text)}</text></g>')


def lines(x, y, rows, size=15, gap=21, color=WHITE, weight=700):
    out = []
    for i, r in enumerate(rows):
        out.append(f'<text x="{x}" y="{y + i * gap}" font-family="{BODY}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(r)}</text>')
    return "".join(out)


def about():
    W, H = 860, 372
    bubble = (f'<path d="M60 70 h420 a16 16 0 0 1 16 16 v86 a16 16 0 0 1 -16 16 h-300 l-34 30 l6 -30 h-92 '
              f'a16 16 0 0 1 -16 -16 v-86 a16 16 0 0 1 16 -16z" fill="#fff" stroke="{INK}" stroke-width="3"/>'
              + lines(70, 104, ["Yo! I'm Ashton N. Ruiz.", "BS Information Technology @ Cebu", "Institute of Technology – University."], 17, 24, INK, 800))
    p1 = panel(12, 12, 524, 220, "#2a0a12", "dotsR", 0.2, caption(26, 24, "MEET ASHTON") + bubble)
    p2 = panel(548, 12, 300, 220, "#061824", "dotsB", 0.45,
               caption(562, 24, "CASE FILE", fill=RED, color=WHITE)
               + lines(566, 82, ["LOCATION"], 12, 0, YELLOW, 800) + lines(566, 102, ["Cebu City, Philippines"], 16)
               + lines(566, 136, ["HANDLE"], 12, 0, YELLOW, 800) + lines(566, 156, ["@esseeeeee"], 16)
               + lines(566, 190, ["STATUS"], 12, 0, YELLOW, 800) + lines(566, 210, ["open to work ✔"], 16))
    p3 = panel(12, 244, 836, 116, "#120a10", "dotsR", 0.7,
               lines(30, 278, ["FOCUS"], 12, 0, YELLOW, 800)
               + lines(30, 298, ["IT support · networking · web development"], 15)
               + lines(30, 326, ["HARDWARE"], 12, 0, YELLOW, 800)
               + lines(30, 346, ["PC assembly · troubleshooting · electrical wiring"], 15)
               + f'<path d="M530 262 h290 a14 14 0 0 1 14 14 v32 a14 14 0 0 1 -14 14 h-200 l-26 22 l4 -22 h-68 a14 14 0 0 1 -14 -14 v-32 a14 14 0 0 1 14 -14z" fill="#fff" stroke="{INK}" stroke-width="3"/>'
               + f'<text x="676" y="298" text-anchor="middle" font-family="{COMIC}" font-size="22" letter-spacing="1.5" fill="{INK}">"IT IS WHAT IT IS"</text>'
               + caption(600, 332, "BIG FAN OF MILES MORALES ♥", size=13, fill=RED, color=WHITE))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About Ashton: BSIT student at Cebu Institute of Technology - University, Cebu City, open to work. Focus: IT support, networking, web development. Hardware: PC assembly, troubleshooting, electrical wiring. Motto: it is what it is. Big fan of Miles Morales.">
<title>About Ashton</title>
<defs>{defs_common(W, H)}{brick_defs()}</defs>
<rect width="{W}" height="{H}" rx="10" fill="url(#brick)"/>
<rect width="{W}" height="{H}" rx="10" fill="#0a0a0f" opacity=".3"/>
{p1}{p2}{p3}
</svg>
"""


def heading(title, sub):
    W, H = 860, 66
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)} — {esc(sub)}">
<title>{esc(title)}</title>
<defs>{defs_common(W, H)}{brick_defs()}</defs>
<rect x="0" y="4" width="{W}" height="{H - 8}" rx="6" fill="url(#brick)" opacity=".55"/>
<rect x="0" y="4" width="{W}" height="{H - 8}" rx="6" fill="#0a0a0f" opacity=".35"/>
<g transform="skewX(-10)">
  <rect x="22" y="8" width="{len(title) * 22 + 40}" height="48" fill="{RED}" stroke="{INK}" stroke-width="3"/>
  <rect x="22" y="8" width="{len(title) * 22 + 40}" height="48" fill="url(#dotsW)" opacity=".15"/>
</g>
{comic_text(40, 46, title, 34, fill=WHITE, skew=-10)}
{tag(len(title) * 22 + 84, 44, sub, 21, BLUE, -3, .95)}
{web_corner(W, 0, -1, 1, 60, op=.18)}
</svg>
"""


def ending():
    W, H = 860, 110
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="To be continued... thanks for swinging by!">
<title>To be continued...</title>
<defs>{defs_common(W, H)}{brick_defs()}</defs>
<rect width="{W}" height="{H}" rx="10" fill="url(#brick)"/><rect width="{W}" height="{H}" rx="10" fill="#0a0a0f" opacity=".45"/>
{tag(40, 70, "esse was here", 22, BLUE, -6)}{tag(690, 60, "BK ♛", 22, YELLOW, 5)}
{web_corner(0, H, 1, -1, 90, op=.2)}{web_corner(W, H, -1, -1, 90, op=.2)}
<g transform="translate({W / 2 - 200} 18) skewX(-8)"><rect width="400" height="48" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>
<text x="200" y="35" text-anchor="middle" font-family="{COMIC}" font-size="30" letter-spacing="3" fill="{INK}">TO BE CONTINUED...</text></g>
<text x="{W / 2}" y="94" text-anchor="middle" font-family="{COMIC}" font-size="18" letter-spacing="2" fill="{WHITE}">thanks for swinging by!
<animate attributeName="fill" values="{WHITE};{RED};{BLUE};{WHITE}" dur="3s" repeatCount="indefinite"/></text>
</svg>
"""


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {
        "nyc-hero.svg": hero(),
        "nyc-about.svg": about(),
        "nyc-h-powers.svg": heading("MY POWERS", "languages & tools"),
        "nyc-h-missions.svg": heading("MISSIONS", "featured projects"),
        "nyc-h-stats.svg": heading("WEB STATS", "github activity"),
        "nyc-end.svg": ending(),
    }
    for name, svg in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote", os.path.join(OUT, name))
