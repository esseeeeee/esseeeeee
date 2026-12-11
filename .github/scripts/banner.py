#!/usr/bin/env python3
"""Generate ashton.svg: the name, typed out in green with a blinking cursor.

Run: python .github/scripts/banner.py ashton.svg
"""
import base64
import html
import os
import sys

NAME = "ASHTON N. RUIZ"
OUT = sys.argv[1] if len(sys.argv) > 1 else "ashton.svg"

W, H = 860, 170
GREEN = "#00ff41"
# Share Tech Mono (SIL OFL 1.1), embedded unmodified so it renders inside <img>
FONT_FILE = os.path.join(os.path.dirname(__file__), "..", "fonts", "ShareTechMono-Regular.ttf")
FONT = "'Share Tech Mono',Consolas,monospace"
SIZE = 104
CHAR_W = 800 / 14.5          # name stretched to ~800px wide
START, PER_CHAR = 0.4, 0.08  # typing timing (seconds)


def build():
    n = len(NAME)
    tw = n * CHAR_W
    x0 = (W - tw - CHAR_W * 0.7) / 2
    base = H / 2 + SIZE * 0.35
    end = START + n * PER_CHAR

    widths = ";".join(f"{i * CHAR_W:.1f}" for i in range(n + 1))
    keys = ";".join(f"{i / n:.3f}" for i in range(n + 1))
    cursor_x = ";".join(f"{x0 + i * CHAR_W + 4:.1f}" for i in range(n + 1))

    font_b64 = base64.b64encode(open(FONT_FILE, "rb").read()).decode()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(NAME)}">
<title>{html.escape(NAME)}</title>
<!-- Font: Share Tech Mono. Copyright (c) 2012, Carrois Type Design, Ralph du Carrois,
     with Reserved Font Name 'Share'. Licensed under the SIL Open Font License 1.1
     (https://openfontlicense.org); full text in .github/fonts/OFL.txt. -->
<defs>
  <style>@font-face {{ font-family: 'Share Tech Mono'; src: url(data:font/ttf;base64,{font_b64}) format('truetype'); }}</style>
  <filter id="glow" x="-10%" y="-50%" width="120%" height="200%">
    <feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="type"><rect x="{x0 - 4:.1f}" y="0" height="{H}" width="0">
    <animate attributeName="width" values="{widths}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  </rect></clipPath>
</defs>
<text x="{x0:.1f}" y="{base:.1f}" clip-path="url(#type)" filter="url(#glow)" font-family="{FONT}" font-size="{SIZE}"
      fill="{GREEN}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{html.escape(NAME)}</text>
<rect y="{base - SIZE * 0.78:.1f}" width="{CHAR_W * 0.55:.1f}" height="{SIZE * 0.92:.1f}" fill="{GREEN}" filter="url(#glow)" x="{x0 + 4:.1f}">
  <animate attributeName="x" values="{cursor_x}" keyTimes="{keys}" calcMode="discrete" begin="{START}s" dur="{end - START:.2f}s" fill="freeze"/>
  <animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
</rect>
</svg>
"""


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print(f"wrote {OUT}")
