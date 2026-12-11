#!/usr/bin/env python3
"""Generate ashton-title.svg: the name typed out with a cursor and a small glitch.

    ASHTON N. RUIZ█

Colours match the stats panel (assets/terminal-stats.svg). Every few seconds
the name glitches briefly: RGB split, a jitter and a shifted slice.

Run: python .github/scripts/banner.py ashton-title.svg
"""
import base64
import html
import os
import sys

USER = "esseeeeee"
NAME = "ASHTON N. RUIZ"
SUBTITLE = "Information Technology Student"
OUT = sys.argv[1] if len(sys.argv) > 1 else "ashton-title.svg"

W, H = 860, 190
PAD = 26
GREEN, MUTED, BLUE, TEXT = "#00ff41", "#6e7681", "#3fb7ff", "#e6edf3"
# Share Tech Mono (SIL OFL 1.1), embedded unmodified so it renders inside <img>
FONT_FILE = os.path.join(os.path.dirname(__file__), "..", "fonts", "ShareTechMono-Regular.ttf")
FONT = "'Share Tech Mono',Consolas,monospace"

PROMPT = ""
LINE = PROMPT + NAME
CHAR_W = (W - 2 * PAD - 30) / len(LINE) * 0.85   # a bit under full width
SIZE = CHAR_W / 0.54
START, PER_CHAR = 0.5, 0.085              # typing timing (seconds)
GLITCH_CYCLE = 4.0
BURSTS = [(0.70, 0.725), (0.745, 0.76), (0.92, 0.94)]  # fractions of the cycle


SUB_BURSTS = [(0.30, 0.32), (0.335, 0.345), (0.56, 0.58)]  # subtitle glitches at other moments


def burst(on, off, bursts=None):
    vals, keys = [off], ["0"]
    for a, b in bursts or BURSTS:
        vals += [on, off]
        keys += [f"{a:.3f}", f"{b:.3f}"]
    return ";".join(vals), ";".join(keys)


def loop(attr, on, off, transform=False, bursts=None):
    v, k = burst(on, off, bursts)
    if transform:
        return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
                f'calcMode="discrete" dur="{GLITCH_CYCLE}s" repeatCount="indefinite"/>')
    return (f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" calcMode="discrete" '
            f'dur="{GLITCH_CYCLE}s" repeatCount="indefinite"/>')


def line(x, y, name_fill, prompt_visible=True, extra=""):
    """The full prompt line; glitch copies hide the prompt but keep its spacing."""
    pv = "1" if prompt_visible else "0"
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{SIZE:.1f}" '
        f'textLength="{len(LINE) * CHAR_W:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve"{extra}>'
        f'<tspan fill="{name_fill}">{html.escape(NAME)}</tspan></text>'
    )


def build():
    x0 = (W - len(NAME) * CHAR_W - CHAR_W * 0.62 - 2) / 2
    base = 34 + SIZE * 0.74
    sub_y = base + 62
    sub_size = 32
    p_w = len(PROMPT) * CHAR_W
    n = len(NAME)
    end = START + n * PER_CHAR

    widths = ";".join(f"{p_w + i * CHAR_W:.1f}" for i in range(n + 1))
    keys = ";".join(f"{i / n:.3f}" for i in range(n + 1))
    cursor_x = ";".join(f"{x0 + p_w + i * CHAR_W + 2:.1f}" for i in range(n + 1))
    name_x = x0 + p_w
    name_w = n * CHAR_W

    def sub(fill):
        return (f'<text x="{W / 2:.1f}" y="{sub_y:.1f}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="{sub_size}" letter-spacing="2" fill="{fill}">{html.escape(SUBTITLE)}</text>')

    font_b64 = base64.b64encode(open(FONT_FILE, "rb").read()).decode()
    slice_y, slice_h = base - SIZE * 0.42, SIZE * 0.2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(NAME + ", " + SUBTITLE)}">
<title>{html.escape(NAME)}</title>
<!-- Font: Share Tech Mono. Copyright (c) 2012, Carrois Type Design, Ralph du Carrois,
     with Reserved Font Name 'Share'. Licensed under the SIL Open Font License 1.1
     (https://openfontlicense.org); full text in .github/fonts/OFL.txt. -->
<defs>
  <style>@font-face {{ font-family: 'Share Tech Mono'; src: url(data:font/ttf;base64,{font_b64}) format('truetype'); }}</style>
  <filter id="glow" x="-5%" y="-50%" width="110%" height="200%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="type"><rect x="{x0 - 4:.1f}" y="0" height="{H}" width="{p_w + 4:.1f}">
    <animate attributeName="width" values="{widths}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  </rect></clipPath>
  <clipPath id="subslice"><rect x="0" y="{sub_y - sub_size * 0.45:.1f}" width="{W}" height="{sub_size * 0.25:.1f}"/></clipPath>
  <clipPath id="slice"><rect x="{name_x - 10:.1f}" y="{slice_y:.1f}" width="{name_w + 40:.1f}" height="{slice_h:.1f}"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0d1117" stroke="#1f3d24"/>
<g clip-path="url(#type)">
  <!-- RGB ghosts, only visible during glitch bursts -->
  <g opacity="0" style="mix-blend-mode:screen">{line(x0, base, "#ff2a6d", prompt_visible=False)}{loop("opacity", ".8", "0")}{loop("", "-3 0", "0 0", transform=True)}</g>
  <g opacity="0" style="mix-blend-mode:screen">{line(x0, base, "#05d9e8", prompt_visible=False)}{loop("opacity", ".8", "0")}{loop("", "3 0", "0 0", transform=True)}</g>
  <!-- main line -->
  {line(x0, base, GREEN, extra=' filter="url(#glow)"')}
  <!-- displaced slice of the name -->
  <g clip-path="url(#slice)" opacity="0">
    <rect x="{name_x - 10:.1f}" y="{slice_y:.1f}" width="{name_w + 40:.1f}" height="{slice_h:.1f}" fill="#0d1117"/>
    {line(x0, base, "#d6ffe0", prompt_visible=False)}
    {loop("opacity", "1", "0")}{loop("", "9 0", "0 0", transform=True)}
  </g>
</g>
<rect y="{base - SIZE * 0.74:.1f}" width="{CHAR_W * 0.62:.1f}" height="{SIZE * 0.86:.1f}" fill="{GREEN}" x="{x0 + p_w + 2:.1f}">
  <animate attributeName="x" values="{cursor_x}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  <animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
</rect>
<g opacity="0">
  <animate attributeName="opacity" from="0" to="1" begin="{end + 0.2:.2f}s" dur="0.4s" fill="freeze"/>
  <g opacity="0" style="mix-blend-mode:screen">{sub("#ff2a6d")}{loop("opacity", ".8", "0", bursts=SUB_BURSTS)}{loop("", "-2 0", "0 0", transform=True, bursts=SUB_BURSTS)}</g>
  <g opacity="0" style="mix-blend-mode:screen">{sub("#05d9e8")}{loop("opacity", ".8", "0", bursts=SUB_BURSTS)}{loop("", "2 0", "0 0", transform=True, bursts=SUB_BURSTS)}</g>
  {sub("#c9d1d9")}
  <g clip-path="url(#subslice)" opacity="0">
    <rect x="0" y="{sub_y - sub_size * 0.45:.1f}" width="{W}" height="{sub_size * 0.25:.1f}" fill="#0d1117"/>
    {sub(GREEN)}
    {loop("opacity", "1", "0", bursts=SUB_BURSTS)}{loop("", "-6 0", "0 0", transform=True, bursts=SUB_BURSTS)}
  </g>
</g>
</svg>
"""


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print(f"wrote {OUT}")
