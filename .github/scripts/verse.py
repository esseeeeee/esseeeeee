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
def hero():
    W, H = 860, 340
    rng = random.Random(7)
    # skyline
    bld, win = [], []
    x = -10
    while x < W:
        bw = rng.randint(34, 78)
        bh = rng.randint(60, 150)
        top = H - bh
        bld.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh}"/>')
        if rng.random() < 0.25:  # water tower
            bld.append(f'<rect x="{x + bw / 2 - 9}" y="{top - 22}" width="18" height="16" rx="3"/>'
                       f'<path d="M{x + bw / 2 - 9} {top - 22} l9 -9 l9 9z"/>'
                       f'<rect x="{x + bw / 2 - 7}" y="{top - 6}" width="2" height="6"/><rect x="{x + bw / 2 + 5}" y="{top - 6}" width="2" height="6"/>')
        for wy in range(top + 10, H - 8, 14):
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

    # swinging silhouette (original figure, no costume details)
    ax, ay, L = 690, -40, 150
    hx, hy = ax, ay + L
    figure = f"""
      <line x1="{ax}" y1="{ay}" x2="{hx}" y2="{hy}" stroke="#fff" stroke-width="1.6" opacity=".9"/>
      <g stroke-linecap="round" stroke-linejoin="round" fill="none">
        <g stroke="{RED}" stroke-width="11">
          <path d="M{hx} {hy} L{hx - 4} {hy + 22}"/>
          <path d="M{hx - 4} {hy + 22} L{hx + 6} {hy + 52}"/>
          <path d="M{hx + 6} {hy + 52} L{hx + 26} {hy + 62} L{hx + 20} {hy + 84}"/>
          <path d="M{hx + 6} {hy + 52} L{hx - 10} {hy + 70} L{hx + 2} {hy + 86}"/>
          <path d="M{hx - 2} {hy + 28} L{hx - 24} {hy + 38} L{hx - 34} {hy + 28}"/>
        </g>
        <g stroke="{INK}" stroke-width="6.5">
          <path d="M{hx} {hy} L{hx - 4} {hy + 22}"/>
          <path d="M{hx - 4} {hy + 22} L{hx + 6} {hy + 52}"/>
          <path d="M{hx + 6} {hy + 52} L{hx + 26} {hy + 62} L{hx + 20} {hy + 84}"/>
          <path d="M{hx + 6} {hy + 52} L{hx - 10} {hy + 70} L{hx + 2} {hy + 86}"/>
          <path d="M{hx - 2} {hy + 28} L{hx - 24} {hy + 38} L{hx - 34} {hy + 28}"/>
        </g>
      </g>
      <circle cx="{hx - 12}" cy="{hy + 14}" r="9" fill="{INK}" stroke="{RED}" stroke-width="2.5"/>
      <path d="M{hx - 17} {hy + 12} l4 2 M{hx - 10} {hy + 14} l4 -2" stroke="#fff" stroke-width="2" stroke-linecap="round"/>"""
    figure = f'<g transform="translate({hx} {hy}) scale(1.45) translate({-hx} {-hy})">{figure}</g>'
    swing = (f'<g>{figure}<animateTransform attributeName="transform" type="rotate" '
             f'values="-32 {ax} {ay};26 {ax} {ay};-32 {ax} {ay}" keyTimes="0;.5;1" calcMode="spline" '
             f'keySplines=".45 0 .55 1;.45 0 .55 1" dur="2.8s" repeatCount="indefinite"/></g>')
    # motion streaks behind the swinger
    streaks = (f'<g stroke="{BLUE}" stroke-width="2" opacity=".0" stroke-linecap="round">'
               f'<line x1="560" y1="150" x2="610" y2="150"/><line x1="550" y1="166" x2="600" y2="166"/><line x1="566" y1="182" x2="606" y2="182"/>'
               f'<animate attributeName="opacity" values="0;.6;0;0;0" keyTimes="0;.15;.3;.6;1" dur="2.8s" repeatCount="indefinite"/></g>')
    thwip = (f'<g opacity="0">{burst(760, 70, 52, "THWIP!", 24)}'
             f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.42;.56;.62;1" calcMode="discrete" dur="5.6s" repeatCount="indefinite"/></g>')

    name = comic_text(40, 150, "ASHTON N. RUIZ", 78, width=560)
    sub = (f'<g transform="translate(44 178) skewX(-8)"><rect width="430" height="36" fill="{INK}" stroke="{RED}" stroke-width="3"/>'
           f'<text x="16" y="25" font-family="{COMIC}" font-size="21" letter-spacing="3" fill="{WHITE}">INFORMATION TECHNOLOGY STUDENT</text></g>')
    tag = (f'<g transform="translate(40 30) skewX(-8)"><rect width="335" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>'
           f'<text x="12" y="21" font-family="{COMIC}" font-size="17" letter-spacing="1.5" fill="{INK}">FRIENDLY NEIGHBORHOOD IT STUDENT</text></g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ashton N. Ruiz, Information Technology Student. A web-slinger swings across a night city.">
<title>ASHTON N. RUIZ: Information Technology Student</title>
<defs>{defs_common(W, H)}
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07070f"/><stop offset=".6" stop-color="#160812"/><stop offset="1" stop-color="#2a0a14"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{H}" fill="url(#dotsR)" opacity=".35" mask="url(#mTR)"/>
  <rect width="{W}" height="{H}" fill="url(#dotsB)" opacity=".3" mask="url(#mBL)"/>
  <circle cx="560" cy="92" r="58" fill="#f3e6e8" opacity=".14"/><circle cx="560" cy="92" r="58" fill="url(#dotsW)" opacity=".12"/>
  {web_corner(0, 0, 1, 1, 120)}
  <g fill="#050508">{"".join(bld)}</g>
  <g>{"".join(win)}</g>
  {streaks}
  {swing}
  {thwip}
  {tag}
  {name}
  {sub}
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
<defs>{defs_common(W, H)}</defs>
<rect width="{W}" height="{H}" rx="10" fill="{INK}"/>
{p1}{p2}{p3}
</svg>
"""


def heading(title, sub):
    W, H = 860, 66
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)} — {esc(sub)}">
<title>{esc(title)}</title>
<defs>{defs_common(W, H)}</defs>
<g transform="skewX(-10)">
  <rect x="22" y="8" width="{len(title) * 22 + 40}" height="48" fill="{RED}" stroke="{INK}" stroke-width="3"/>
  <rect x="22" y="8" width="{len(title) * 22 + 40}" height="48" fill="url(#dotsW)" opacity=".15"/>
</g>
{comic_text(40, 46, title, 34, fill=WHITE, skew=-10)}
<text x="{len(title) * 22 + 84}" y="42" font-family="{COMIC}" font-size="18" letter-spacing="2" fill="{BLUE}">// {esc(sub)}</text>
{web_corner(W, 0, -1, 1, 60, op=.18)}
</svg>
"""


def ending():
    W, H = 860, 110
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="To be continued... thanks for swinging by!">
<title>To be continued...</title>
<defs>{defs_common(W, H)}</defs>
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
        "v-hero.svg": hero(),
        "v-about.svg": about(),
        "v-h-powers.svg": heading("MY POWERS", "languages & tools"),
        "v-h-missions.svg": heading("MISSIONS", "featured projects"),
        "v-h-stats.svg": heading("WEB STATS", "github activity"),
        "v-end.svg": ending(),
    }
    for name, svg in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote", os.path.join(OUT, name))
