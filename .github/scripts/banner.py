#!/usr/bin/env python3
"""Generate header.svg: an animated hacker-style name banner.

Effects (all SMIL, so they play inside GitHub README <img> tags):
  * matrix-style hex rain falling behind everything
  * the name "decrypts": noise pixels flicker per letter, then lock in
  * looping glitch bursts: RGB split, jitter and a displaced slice
  * HUD frame, scanlines, sweeping scan band, typed status line + cursor

Run: python .github/scripts/banner.py header.svg
"""
import html
import random
import sys

NAME = "ASHTON RUIZ"
STATUS = "identity verified :: clearance granted :: welcome to the mainframe"
OUT = sys.argv[1] if len(sys.argv) > 1 else "header.svg"

W, H = 860, 300
GREEN, BG = "#00ff41", "#050805"
FONT = "Consolas,'Fira Code','DejaVu Sans Mono','Courier New',monospace"

# 5x7 pixel font for the letters we need
GLYPHS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}

rng = random.Random(1337)  # deterministic output: no diff churn on re-runs


def name_layout():
    """Return list of (letter_index, col, row) pixels and the cell size/origin."""
    cols = 0
    spans = []
    for ch in NAME:
        if ch == " ":
            cols += 3
            spans.append(None)
            continue
        spans.append(cols)
        cols += 6
    cols -= 1
    cell = 11.5
    ox = (W - cols * cell) / 2
    oy = 78
    return spans, cell, ox, oy


def rect(x, y, s, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{fill}"{extra}/>'


def build():
    out = []
    spans, cell, ox, oy = name_layout()
    px = cell - 1.5

    # ---------------- matrix rain -----------------------------------------
    chars = "0123456789ABCDEF<>/*#$%&"
    rain = ['<g font-family="' + FONT + '" font-size="13" opacity=".55">']
    for i in range(0, W, 19):
        n = rng.randint(8, 16)
        dur = rng.uniform(4.5, 9)
        delay = -rng.uniform(0, dur)
        col = []
        for k in range(n):
            c = rng.choice(chars)
            fade = (k + 1) / n
            fill = "#d6ffe0" if k == n - 1 else GREEN
            col.append(f'<tspan x="{i + 4}" dy="15" fill="{fill}" fill-opacity="{0.08 + 0.5 * fade:.2f}">{html.escape(c)}</tspan>')
        span = n * 15
        rain.append(
            f'<text y="0">{"".join(col)}'
            f'<animateTransform attributeName="transform" type="translate" from="0 {-span}" to="0 {H + 10}" '
            f'dur="{dur:.2f}s" begin="{delay:.2f}s" repeatCount="indefinite"/></text>'
        )
    rain.append("</g>")
    out += rain

    # darken centre so the name pops over the rain
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#vignette)"/>')
    out.append(f'<rect x="{ox - 30:.0f}" y="{oy - 24}" width="{W - 2 * ox + 60:.0f}" height="{7 * cell + 48:.0f}" '
               f'rx="6" fill="{BG}" opacity=".78"/>')

    # ---------------- name pixels -----------------------------------------
    def letter_pixels(li):
        ch = NAME[li]
        base = spans[li]
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    yield ox + (base + c) * cell, oy + r * cell

    letters = [i for i, ch in enumerate(NAME) if ch != " "]

    def name_group(fill, shadow=False):
        g = []
        for li in letters:
            for x, y in letter_pixels(li):
                if shadow:
                    g.append(rect(x + 3, y + 3, px, fill))
                else:
                    g.append(rect(x, y, px, fill))
        return "".join(g)

    # decrypt: each letter flickers 4 noise frames then locks
    decrypt = []
    for order, li in enumerate(letters):
        start = 0.35 + order * 0.13
        base = spans[li]
        for f in range(4):
            t0 = start + f * 0.07
            noise = []
            for r in range(7):
                for c in range(5):
                    if rng.random() < 0.42:
                        noise.append(rect(ox + (base + c) * cell, oy + r * cell, px,
                                          "#d6ffe0" if f == 3 else GREEN))
            decrypt.append(
                f'<g opacity="0">{"".join(noise)}'
                f'<set attributeName="opacity" to="1" begin="{t0:.2f}s" dur="0.07s"/></g>'
            )
    out += decrypt
    reveal_at = 0.35 + len(letters) * 0.13 + 0.3

    # final name: shadow + RGB ghosts + main, appear after decrypt
    cycle = 4.2  # glitch loop
    # glitch frames as fractions of the loop: (start, end)
    bursts = [(0.62, 0.66), (0.70, 0.72), (0.90, 0.935)]

    def burst_values(on, off):
        vals, keys = [off], [0]
        for a, b in bursts:
            vals += [on, off]
            keys += [a, b]
        return ";".join(vals), ";".join(f"{k:.3f}" for k in keys)

    out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{reveal_at:.2f}s" fill="freeze"/>')
    out.append(f'<g>{name_group("#0a3d18", shadow=True)}</g>')
    for color, dx in (("#ff2a6d", -5), ("#05d9e8", 5)):
        v, k = burst_values(f"{dx} 0", "0 0")
        o, _ = burst_values(".75", "0")
        out.append(
            f'<g opacity="0" style="mix-blend-mode:screen">{name_group(color)}'
            f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
            f'calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{o}" keyTimes="{k}" calcMode="discrete" '
            f'dur="{cycle}s" repeatCount="indefinite"/></g>'
        )
    v, k = burst_values("2 -1", "0 0")
    out.append(
        f'<g filter="url(#glow)">{name_group(GREEN)}'
        f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
        f'calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/></g>'
    )
    # displaced slice: a band of the name shifted sideways during bursts
    band_y = oy + 2 * cell
    v, k = burst_values("14 0", "0 0")
    o, _ = burst_values("1", "0")
    out.append(
        f'<clipPath id="slice"><rect x="0" y="{band_y:.1f}" width="{W}" height="{cell * 1.6:.1f}"/></clipPath>'
        f'<g clip-path="url(#slice)" opacity="0"><rect x="0" y="{band_y:.1f}" width="{W}" height="{cell * 1.6:.1f}" fill="{BG}"/>'
        f'{name_group("#b6ffc8")}'
        f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
        f'calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="{o}" keyTimes="{k}" calcMode="discrete" '
        f'dur="{cycle}s" repeatCount="indefinite"/></g>'
    )
    out.append("</g>")

    # ---------------- HUD ---------------------------------------------------
    hud = []
    L = 26
    for x, y, dx, dy in ((14, 14, 1, 1), (W - 14, 14, -1, 1), (14, H - 14, 1, -1), (W - 14, H - 14, -1, -1)):
        hud.append(f'<path d="M{x} {y + dy * L}V{y}H{x + dx * L}" stroke="{GREEN}" stroke-width="2" fill="none"/>')
    t = f'font-family="{FONT}" font-size="12" fill="{GREEN}"'
    hud.append(f'<text x="30" y="34" {t} fill-opacity=".8">[ SYS.ONLINE ]</text>')
    hud.append(f'<circle cx="138" cy="30" r="3.5" fill="{GREEN}"><animate attributeName="opacity" '
               f'values="1;.15;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    hud.append(f'<text x="{W - 30}" y="34" {t} text-anchor="end" fill-opacity=".8">NODE: CEBU-PH // 10.0.13.37</text>')
    # flickering hex readout
    hex_frames = ["0x7F3A::9C21", "0x1B8E::44F0", "0xE402::A17D", "0x55C9::0B3E"]
    for i, hx in enumerate(hex_frames):
        keys = ";".join(f"{v:.2f}" for v in (0, i / 4, (i + 1) / 4)) if i else "0;0.25"
        vals = "0;1;0" if i else "1;0"
        hud.append(f'<text x="30" y="{H - 26}" {t} fill-opacity=".6" opacity="{1 if i == 0 else 0}">MEM {hx}'
                   f'<animate attributeName="opacity" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
                   f'dur="1.6s" repeatCount="indefinite"/></text>')
    # progress bar
    bx, by, bw = W - 230, H - 36, 200
    hud.append(f'<text x="{bx - 8}" y="{by + 10}" {t} text-anchor="end" fill-opacity=".6">UPLINK</text>')
    hud.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="12" fill="none" stroke="{GREEN}" stroke-opacity=".6"/>')
    hud.append(f'<rect x="{bx + 2}" y="{by + 2}" height="8" width="0" fill="{GREEN}">'
               f'<animate attributeName="width" values="0;{bw - 4};{bw - 4}" keyTimes="0;.8;1" dur="3.5s" '
               f'repeatCount="indefinite"/></rect>')
    out += hud

    # ---------------- status line (typed) ----------------------------------
    sy = oy + 7 * cell + 54
    prefix = "> "
    full = prefix + STATUS
    cw = 8.4
    tw = len(full) * cw
    sx = (W - tw) / 2
    type_start = reveal_at + 0.2
    steps = len(full)
    per = 0.03
    vals = ";".join(f"{i * cw:.1f}" for i in range(steps + 1))
    keys = ";".join(f"{i / steps:.3f}" for i in range(steps + 1))
    out.append(
        f'<clipPath id="type"><rect x="{sx - 2:.1f}" y="{sy - 16}" height="22" width="0">'
        f'<animate attributeName="width" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
        f'begin="{type_start:.2f}s" dur="{steps * per:.2f}s" fill="freeze"/></rect></clipPath>'
    )
    out.append(
        f'<text x="{sx:.1f}" y="{sy}" clip-path="url(#type)" font-family="{FONT}" font-size="14" '
        f'textLength="{tw:.1f}" lengthAdjust="spacing" fill="#c9ffd5" xml:space="preserve">'
        f'<tspan fill="{GREEN}">{prefix}</tspan>{STATUS}</text>'
    )
    out.append(
        f'<rect x="{sx + tw + 4:.1f}" y="{sy - 13}" width="9" height="16" fill="{GREEN}" opacity="0">'
        f'<set attributeName="opacity" to="1" begin="{type_start + steps * per:.2f}s" fill="freeze"/>'
        f'<animate attributeName="fill-opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" '
        f'repeatCount="indefinite"/></rect>'
    )

    # ---------------- CRT overlays -----------------------------------------
    out.append(f'<rect width="{W}" height="{H}" fill="url(#lines)" pointer-events="none"/>')
    out.append(f'<rect x="0" width="{W}" height="90" fill="url(#band)" pointer-events="none">'
               f'<animate attributeName="y" from="-90" to="{H}" dur="4s" repeatCount="indefinite"/></rect>')
    # whole-screen flicker
    out.append(f'<rect width="{W}" height="{H}" fill="{GREEN}" opacity="0" pointer-events="none">'
               f'<animate attributeName="opacity" values="0;0;.05;0;0;.03;0" keyTimes="0;.61;.62;.63;.89;.9;1" '
               f'dur="{cycle}s" repeatCount="indefinite"/></rect>')

    head = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME}">
<title>{NAME}</title>
<defs>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <radialGradient id="vignette" cx="50%" cy="50%" r="70%">
    <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/>
  </radialGradient>
  <pattern id="lines" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".35"/></pattern>
  <linearGradient id="band" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".5" stop-color="{GREEN}" stop-opacity=".07"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{BG}"/>
"""
    tail = f'</g>\n<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="#1f3d24" stroke-width="2"/>\n</svg>\n'
    return head + "\n".join(out) + "\n" + tail


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print(f"wrote {OUT}")
