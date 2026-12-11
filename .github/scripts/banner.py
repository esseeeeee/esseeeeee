#!/usr/bin/env python3
"""Generate ashton-verse.svg: name + subtitle in a hand-built segmented font.

Letters are drawn from rounded bars on a small grid, with gaps at the
corners (a segment-display look). No font file is needed, so it renders the
same everywhere. The name types in with a cursor; both lines glitch.

Run: python .github/scripts/banner.py ashton-verse.svg
"""
import html
import sys

NAME = "ASHTON N. RUIZ"
SUBTITLE = "Information Technology Student"
OUT = sys.argv[1] if len(sys.argv) > 1 else "ashton-verse.svg"

W, H = 860, 178
GREEN, SUB_FILL, BG, BORDER = "#ff1f3d", "#c9d1d9", "#0b090b", "#4a1019"

# Thin pixel glyphs: (first_row, rows). Caps sit on rows 0-6, lowercase
# x-height on rows 2-6, descenders on rows 7-8. '#' = filled pixel.
GLYPHS = {
    "A": (0, [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"]),
    "S": (0, [".####", "#....", "#....", ".###.", "....#", "....#", "####."]),
    "H": (0, ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"]),
    "T": (0, ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."]),
    "O": (0, [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."]),
    "N": (0, ["#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#...#", "#...#"]),
    "R": (0, ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"]),
    "U": (0, ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."]),
    "I": (0, ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"]),
    "Z": (0, ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"]),
    ".": (6, ["#"]),
    "n": (2, ["####.", "#...#", "#...#", "#...#", "#...#"]),
    "f": (0, ["..##", ".#..", "####", ".#..", ".#..", ".#..", ".#.."]),
    "o": (2, [".###.", "#...#", "#...#", "#...#", ".###."]),
    "r": (2, ["#.##", "##..", "#...", "#...", "#..."]),
    "m": (2, ["####.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"]),
    "a": (2, [".###.", "....#", ".####", "#...#", ".####"]),
    "t": (0, [".#..", ".#..", "####", ".#..", ".#..", ".#..", "..##"]),
    "i": (0, ["#", ".", "#", "#", "#", "#", "#"]),
    "e": (2, [".###.", "#...#", "#####", "#....", ".####"]),
    "c": (2, [".####", "#....", "#....", "#....", ".####"]),
    "h": (0, ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"]),
    "l": (0, ["#.", "#.", "#.", "#.", "#.", "#.", ".#"]),
    "g": (2, [".####", "#...#", "#...#", ".####", "....#", "....#", "####."]),
    "y": (2, ["#...#", "#...#", "#...#", ".####", "....#", "....#", "####."]),
    "u": (2, ["#...#", "#...#", "#...#", "#...#", ".####"]),
    "d": (0, ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"]),
}
SPACE, TRACK = 3, 1  # pixels for a space / between letters

START, PER_CHAR = 0.5, 0.085
GLITCH_CYCLE = 4.0
BURSTS = [(0.70, 0.725), (0.745, 0.76), (0.92, 0.94)]
SUB_BURSTS = [(0.30, 0.32), (0.335, 0.345), (0.56, 0.58)]


def layout(text):
    """Return [(char, x_px)] and total width in pixels."""
    x, out = 0, []
    for ch in text:
        if ch == " ":
            x += SPACE
            continue
        out.append((ch, x))
        x += len(GLYPHS[ch][1][0]) + TRACK
    return out, x - TRACK


def bars(text, u, ox, oy):
    """SVG rects (no fill) for a line; one rect per horizontal run of pixels."""
    parts, edges = [], []
    placed, _ = layout(text)
    for ch, xp in placed:
        top, rows = GLYPHS[ch]
        for r, row in enumerate(rows):
            c = 0
            while c < len(row):
                if row[c] == "#":
                    start = c
                    while c < len(row) and row[c] == "#":
                        c += 1
                    parts.append(f'<rect x="{ox + (xp + start) * u:.2f}" y="{oy + (top + r) * u:.2f}" '
                                 f'width="{(c - start) * u + 0.3:.2f}" height="{u + 0.3:.2f}"/>')
                else:
                    c += 1
        edges.append(ox + (xp + len(rows[0])) * u)
    return "".join(parts), edges


def burst(on, off, bursts):
    vals, keys = [off], ["0"]
    for a, b in bursts:
        vals += [on, off]
        keys += [f"{a:.3f}", f"{b:.3f}"]
    return ";".join(vals), ";".join(keys)


def loop(attr, on, off, bursts, transform=False):
    v, k = burst(on, off, bursts)
    if transform:
        return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
                f'calcMode="discrete" dur="{GLITCH_CYCLE}s" repeatCount="indefinite"/>')
    return (f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" calcMode="discrete" '
            f'dur="{GLITCH_CYCLE}s" repeatCount="indefinite"/>')


def glitchy(ref, fill, bursts, shift, slice_y, slice_h, rgb=3, offset=False):
    """A line drawn with RGB ghosts and a displaced slice during bursts.

    offset=True adds a permanent blue copy behind it (comic misprint look)."""
    base = f'<use href="#{ref}" fill="#2ec5ff" opacity=".9" transform="translate(-4 3)"/>' if offset else ""
    return f"""
  <g opacity="0" style="mix-blend-mode:screen"><use href="#{ref}" fill="#ff1f3d"/>{loop("opacity", ".8", "0", bursts)}{loop("", f"-{rgb} 0", "0 0", bursts, True)}</g>
  <g opacity="0" style="mix-blend-mode:screen"><use href="#{ref}" fill="#2ec5ff"/>{loop("opacity", ".8", "0", bursts)}{loop("", f"{rgb} 0", "0 0", bursts, True)}</g>
  {base}<use href="#{ref}" fill="{fill}" filter="url(#glow)"/>
  <g clip-path="url(#{ref}-slice)" opacity="0">
    <rect x="0" y="{slice_y:.1f}" width="{W}" height="{slice_h:.1f}" fill="{BG}"/>
    <use href="#{ref}" fill="#ffe1e6"/>{loop("opacity", "1", "0", bursts)}{loop("", f"{shift} 0", "0 0", bursts, True)}
  </g>"""


def drips(name_x, bottom, u, edges, start):
    """Spray-paint drips running down from a few letters after the name is typed."""
    picks = [(0, 18), (2, 11), (4, 24), (7, 14), (9, 20), (12, 9)]  # (letter index, length px)
    out = []
    for k, (i, length) in enumerate(picks):
        if i >= len(edges):
            continue
        x = edges[i] - u * 1.5
        w = u * 0.7
        t0 = start + 0.3 + k * 0.15
        out.append(
            f'<g fill="#ff1f3d"><rect x="{x - w / 2:.1f}" y="{bottom - 1:.1f}" width="{w:.1f}" height="0" rx="{w / 2:.1f}">'
            f'<animate attributeName="height" from="0" to="{length}" begin="{t0:.2f}s" dur="1.4s" fill="freeze"/></rect>'
            f'<circle cx="{x:.1f}" cy="{bottom:.1f}" r="0">'
            f'<animate attributeName="cy" from="{bottom:.1f}" to="{bottom + length - w * 0.2:.1f}" begin="{t0:.2f}s" dur="1.4s" fill="freeze"/>'
            f'<animate attributeName="r" from="0" to="{w * 0.62:.1f}" begin="{t0:.2f}s" dur="0.4s" fill="freeze"/></circle></g>'
        )
    return "".join(out)


def build():
    # name: ~70% of the width
    _, name_units = layout(NAME)
    u = 700 / name_units
    cursor_w = u * 2
    name_x = (W - (name_units * u + u * 1.2 + cursor_w)) / 2
    name_top = 30
    name_svg, edges = bars(NAME, u, name_x, name_top)
    name_h = 7 * u

    # subtitle: small
    _, sub_units = layout(SUBTITLE)
    su = 2.1
    sub_x = (W - sub_units * su) / 2
    sub_top = name_top + name_h + 34
    sub_svg, _ = bars(SUBTITLE, su, sub_x, sub_top)

    n = len(edges)
    end = START + n * PER_CHAR
    clip_w = [0.0] + [e - name_x + 4 for e in edges]
    keys = ";".join(f"{i / n:.3f}" for i in range(n + 1))
    widths = ";".join(f"{w:.1f}" for w in clip_w)
    cursor_x = ";".join(f"{name_x + w + u:.1f}" for w in clip_w)

    label = f"{NAME}, {SUBTITLE}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}">
<title>{html.escape(label)}</title>
<defs>
  <filter id="glow" x="-5%" y="-50%" width="110%" height="200%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <g id="name">{name_svg}</g>
  <g id="sub">{sub_svg}</g>
  <clipPath id="type"><rect x="{name_x - 4:.1f}" y="0" height="{H}" width="0">
    <animate attributeName="width" values="{widths}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  </rect></clipPath>
  <clipPath id="name-slice"><rect x="0" y="{name_top + name_h * 0.3:.1f}" width="{W}" height="{name_h * 0.22:.1f}"/></clipPath>
  <pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <circle cx="4.5" cy="4.5" r="2" fill="#ff1f3d"/></pattern>
  <radialGradient id="fadeTR" cx="100%" cy="0%" r="60%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <radialGradient id="fadeBL" cx="0%" cy="100%" r="55%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <mask id="mTR"><rect width="{W}" height="{H}" fill="url(#fadeTR)"/></mask>
  <mask id="mBL"><rect width="{W}" height="{H}" fill="url(#fadeBL)"/></mask>
  <filter id="mist" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="10"/></clipPath>
  <clipPath id="sub-slice"><rect x="0" y="{sub_top + 7 * su * 0.35:.1f}" width="{W}" height="{7 * su * 0.3:.1f}"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}"/>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#dots)" opacity=".35" mask="url(#mTR)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)" opacity=".25" mask="url(#mBL)"/>
  <ellipse cx="{W / 2}" cy="{name_top + name_h / 2:.0f}" rx="{W * 0.36:.0f}" ry="{name_h * 0.7:.0f}" fill="#ff1f3d" opacity=".16" filter="url(#mist)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{BORDER}"/>
<g clip-path="url(#type)">{glitchy("name", GREEN, BURSTS, 9, name_top + name_h * 0.3, name_h * 0.22, rgb=6, offset=True)}
</g>
{drips(name_x, name_top + name_h, u, edges, end)}
<rect y="{name_top:.1f}" width="{cursor_w:.1f}" height="{name_h:.1f}" rx="2" fill="{GREEN}" x="{name_x + u:.1f}">
  <animate attributeName="x" values="{cursor_x}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  <animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
</rect>
<g opacity="0">
  <animate attributeName="opacity" from="0" to="1" begin="{end + 0.2:.2f}s" dur="0.4s" fill="freeze"/>{glitchy("sub", SUB_FILL, SUB_BURSTS, -5, sub_top + 7 * su * 0.35, 7 * su * 0.3, rgb=2)}
</g>
</svg>
"""


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print(f"wrote {OUT}")
