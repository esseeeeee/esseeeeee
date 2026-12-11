#!/usr/bin/env python3
"""Generate ashton-seg.svg: name + subtitle in a hand-built segmented font.

Letters are drawn from rounded bars on a small grid, with gaps at the
corners (a segment-display look). No font file is needed, so it renders the
same everywhere. The name types in with a cursor; both lines glitch.

Run: python .github/scripts/banner.py ashton-seg.svg
"""
import html
import sys

NAME = "ASHTON N. RUIZ"
SUBTITLE = "Information Technology Student"
OUT = sys.argv[1] if len(sys.argv) > 1 else "ashton-seg.svg"

W, H = 860, 158
GREEN, SUB_FILL, BG, BORDER = "#00ff41", "#c9d1d9", "#0d1117", "#1f3d24"

# Glyphs on a node grid: caps span rows 0-6, x-height rows 2-6, descenders to 8.
# ("h", x, y, len) = horizontal bar, ("v", x, y, len) = vertical bar, ("d", x, y) = dot.
GLYPHS = {
    "A": (4, [("h", 0, 0, 4), ("v", 0, 0, 6), ("v", 4, 0, 6), ("h", 0, 3, 4)]),
    "S": (4, [("h", 0, 0, 4), ("v", 0, 0, 3), ("h", 0, 3, 4), ("v", 4, 3, 3), ("h", 0, 6, 4)]),
    "H": (4, [("v", 0, 0, 6), ("v", 4, 0, 6), ("h", 0, 3, 4)]),
    "T": (4, [("h", 0, 0, 4), ("v", 2, 0, 6)]),
    "O": (4, [("h", 0, 0, 4), ("h", 0, 6, 4), ("v", 0, 0, 6), ("v", 4, 0, 6)]),
    "N": (4, [("v", 0, 0, 6), ("v", 4, 0, 6), ("d", 1.25, 1.6), ("d", 2, 3), ("d", 2.75, 4.4)]),
    "R": (4, [("v", 0, 0, 6), ("h", 0, 0, 4), ("v", 4, 0, 3), ("h", 0, 3, 4), ("d", 2.6, 4.4), ("d", 3.5, 5.7)]),
    "U": (4, [("v", 0, 0, 6), ("v", 4, 0, 6), ("h", 0, 6, 4)]),
    "I": (4, [("h", 0, 0, 4), ("v", 2, 0, 6), ("h", 0, 6, 4)]),
    "Z": (4, [("h", 0, 0, 4), ("d", 3, 1.6), ("d", 2, 3), ("d", 1, 4.4), ("h", 0, 6, 4)]),
    ".": (0, [("d", 0, 6)]),
    "n": (4, [("h", 0, 2, 4), ("v", 0, 2, 4), ("v", 4, 2, 4)]),
    "f": (3, [("h", 1, 0, 2), ("v", 1, 0, 6), ("h", 0, 2, 3)]),
    "o": (4, [("h", 0, 2, 4), ("h", 0, 6, 4), ("v", 0, 2, 4), ("v", 4, 2, 4)]),
    "r": (3, [("v", 0, 2, 4), ("h", 0, 2, 3)]),
    "m": (6, [("h", 0, 2, 6), ("v", 0, 2, 4), ("v", 3, 2, 4), ("v", 6, 2, 4)]),
    "a": (4, [("h", 0, 2, 4), ("v", 4, 2, 4), ("h", 0, 4, 4), ("v", 0, 4, 2), ("h", 0, 6, 4)]),
    "t": (3, [("v", 1, 0, 6), ("h", 0, 2, 3), ("h", 1, 6, 2)]),
    "i": (0, [("d", 0, 0), ("v", 0, 2, 4)]),
    "e": (4, [("h", 0, 2, 4), ("v", 0, 2, 4), ("v", 4, 2, 2), ("h", 0, 4, 4), ("h", 0, 6, 4)]),
    "c": (4, [("h", 0, 2, 4), ("v", 0, 2, 4), ("h", 0, 6, 4)]),
    "h": (4, [("v", 0, 0, 6), ("h", 0, 2, 4), ("v", 4, 2, 4)]),
    "l": (2, [("v", 0, 0, 6), ("h", 0, 6, 2)]),
    "g": (4, [("h", 0, 2, 4), ("v", 0, 2, 4), ("v", 4, 2, 6), ("h", 0, 6, 4), ("h", 0, 8, 4)]),
    "y": (4, [("v", 0, 2, 4), ("v", 4, 2, 6), ("h", 0, 6, 4), ("h", 0, 8, 4)]),
    "u": (4, [("v", 0, 2, 4), ("v", 4, 2, 4), ("h", 0, 6, 4)]),
    "d": (4, [("v", 4, 0, 6), ("h", 0, 2, 4), ("v", 0, 2, 4), ("h", 0, 6, 4)]),
}
SPACE, TRACK = 3, 2  # units for a space / between letters

START, PER_CHAR = 0.5, 0.085
GLITCH_CYCLE = 4.0
BURSTS = [(0.70, 0.725), (0.745, 0.76), (0.92, 0.94)]
SUB_BURSTS = [(0.30, 0.32), (0.335, 0.345), (0.56, 0.58)]


def layout(text):
    """Return [(char, x_units)] and total width in units."""
    x, out = 0.0, []
    for ch in text:
        if ch == " ":
            x += SPACE
            continue
        w, _ = GLYPHS[ch]
        out.append((ch, x))
        x += w + TRACK
    return out, x - TRACK


def bars(text, u, ox, oy):
    """SVG rects (no fill) for a line of text; returns (svg, per-char right edges)."""
    t = u * 0.92      # bar thickness
    trim = t / 2 + u * 0.1   # shorten bars so corners stay open
    parts, edges = [], []
    placed, _ = layout(text)
    for ch, xu in placed:
        w, segs = GLYPHS[ch]
        for s in segs:
            if s[0] == "d":
                cx, cy = ox + (xu + s[1]) * u, oy + s[2] * u
                parts.append(f'<rect x="{cx - t / 2:.1f}" y="{cy - t / 2:.1f}" width="{t:.1f}" height="{t:.1f}" rx="{t * .25:.1f}"/>')
                continue
            kind, x, y, n = s
            x0, y0 = ox + (xu + x) * u, oy + y * u
            if kind == "h":
                parts.append(f'<rect x="{x0 + trim:.1f}" y="{y0 - t / 2:.1f}" width="{n * u - 2 * trim:.1f}" '
                             f'height="{t:.1f}" rx="{t * .25:.1f}"/>')
            else:
                parts.append(f'<rect x="{x0 - t / 2:.1f}" y="{y0 + trim:.1f}" width="{t:.1f}" '
                             f'height="{n * u - 2 * trim:.1f}" rx="{t * .25:.1f}"/>')
        edges.append(ox + (xu + w) * u + t / 2)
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


def glitchy(ref, fill, bursts, shift, slice_y, slice_h, rgb=3):
    """A line drawn with RGB ghosts and a displaced slice during bursts."""
    return f"""
  <g opacity="0" style="mix-blend-mode:screen"><use href="#{ref}" fill="#ff2a6d"/>{loop("opacity", ".8", "0", bursts)}{loop("", f"-{rgb} 0", "0 0", bursts, True)}</g>
  <g opacity="0" style="mix-blend-mode:screen"><use href="#{ref}" fill="#05d9e8"/>{loop("opacity", ".8", "0", bursts)}{loop("", f"{rgb} 0", "0 0", bursts, True)}</g>
  <use href="#{ref}" fill="{fill}" filter="url(#glow)"/>
  <g clip-path="url(#{ref}-slice)" opacity="0">
    <rect x="0" y="{slice_y:.1f}" width="{W}" height="{slice_h:.1f}" fill="{BG}"/>
    <use href="#{ref}" fill="#d6ffe0"/>{loop("opacity", "1", "0", bursts)}{loop("", f"{shift} 0", "0 0", bursts, True)}
  </g>"""


def build():
    # name: ~70% of the width
    _, name_units = layout(NAME)
    u = 600 / name_units
    cursor_w = u * 2.4
    name_x = (W - (name_units * u + u * 1.2 + cursor_w)) / 2
    name_top = 30
    name_svg, edges = bars(NAME, u, name_x, name_top)
    name_h = 6 * u

    # subtitle: small
    _, sub_units = layout(SUBTITLE)
    su = 2.0
    sub_x = (W - sub_units * su) / 2
    sub_top = name_top + name_h + 34
    sub_svg, _ = bars(SUBTITLE, su, sub_x, sub_top)

    n = len(edges)
    end = START + n * PER_CHAR
    clip_w = [0.0] + [e - name_x + 4 for e in edges]
    keys = ";".join(f"{i / n:.3f}" for i in range(n + 1))
    widths = ";".join(f"{w:.1f}" for w in clip_w)
    cursor_x = ";".join(f"{name_x + w + u * 0.6:.1f}" for w in clip_w)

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
  <clipPath id="sub-slice"><rect x="0" y="{sub_top + 6 * su * 0.35:.1f}" width="{W}" height="{6 * su * 0.3:.1f}"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<g clip-path="url(#type)">{glitchy("name", GREEN, BURSTS, 9, name_top + name_h * 0.3, name_h * 0.22)}
</g>
<rect y="{name_top - u * 0.3:.1f}" width="{cursor_w:.1f}" height="{name_h + u * 0.6:.1f}" rx="2" fill="{GREEN}" x="{name_x + u * 0.6:.1f}">
  <animate attributeName="x" values="{cursor_x}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  <animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
</rect>
<g opacity="0">
  <animate attributeName="opacity" from="0" to="1" begin="{end + 0.2:.2f}s" dur="0.4s" fill="freeze"/>{glitchy("sub", SUB_FILL, SUB_BURSTS, -5, sub_top + 6 * su * 0.35, 6 * su * 0.3, rgb=2)}
</g>
</svg>
"""


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print(f"wrote {OUT}")
