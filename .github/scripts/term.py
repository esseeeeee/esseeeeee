"""Render looping terminal-window SVGs in the same style as terminal.svg.

A script is a list of steps:
    ("cmd", "cat whoami.json")            typed after the prompt
    ("out", [("text", "#color"), ...])    one output line, coloured spans
    ("gap",)                              empty line
The window types each command, prints its output, sits with a blinking
cursor, then clears and replays (all SMIL, so it animates inside <img>).
"""
import html

W = 860
FONT = "Consolas,Menlo,'DejaVu Sans Mono','Courier New',monospace"
SIZE, LH, CHAR_W = 15, 24, 8.25
X0, Y0 = 26, 78

C = {
    "user": "#5ac8fa", "punct": "#8e8e93", "tilde": "#bf5af2", "cmd": "#00ff41",
    "out": "#d1ffd9", "green": "#00ff41", "dim": "#7d8a7f", "muted": "#8e8e93",
}

TYPE_DELAY, PER_CHAR, LINE_GAP, HOLD = 0.25, 0.05, 0.11, 7.0


def _nb(text):
    """Escape and keep every space (browsers collapse runs of spaces in SVG)."""
    return html.escape(text).replace(" ", "\u00a0")


def _prompt_spans(cmd):
    return (f'<tspan fill="{C["user"]}">ashton@cebu</tspan><tspan fill="{C["punct"]}">:</tspan>'
            f'<tspan fill="{C["tilde"]}">~</tspan><tspan fill="{C["punct"]}">$\u00a0</tspan>'
            f'<tspan fill="{C["cmd"]}">{_nb(cmd)}</tspan>')


def title_bar(cmd):
    """Title bar label styled like a README heading: bold '> command' on a pill."""
    text = "> " + cmd
    w = len(text) * 7.8 + 20
    x = W / 2 - w / 2
    return (f'<rect x="{x:.1f}" y="10" width="{w:.1f}" height="22" rx="6" fill="#262c26"/>'
            f'<text x="{W / 2}" y="26" fill="#e6edf3" font-size="14" font-weight="700" text-anchor="middle" '
            f'font-family="{FONT}" xml:space="preserve">{html.escape(text)}</text>')


def render(steps, label, title):
    anims = []  # (attr, frames[(t, value)], mode)

    def at(attr, frames, mode="discrete"):
        anims.append((attr, frames, mode))
        return f"@@A{len(anims) - 1}@@"

    body, defs = [], []
    t, y = 0.35, Y0
    prompt_w = len("ashton@cebu:~$ ") * CHAR_W
    for i, step in enumerate(steps):
        if step[0] == "cmd":
            cmd = step[1]
            start, dur = t + TYPE_DELAY, max(len(cmd) * PER_CHAR, 0.2)
            cid = f"c{i}"
            defs.append(f'<clipPath id="{cid}"><rect x="{X0 - 2}" y="{y - 17}" height="24" width="{prompt_w:.1f}">'
                        + at("width", [(0, prompt_w), (start, prompt_w), (start + dur, prompt_w + len(cmd) * CHAR_W + 4)], "linear")
                        + "</rect></clipPath>")
            body.append(f'<g clip-path="url(#{cid})" opacity="0">{at("opacity", [(0, 0), (t, 1)])}'
                        f'<text x="{X0}" y="{y}">{_prompt_spans(cmd)}</text></g>')
            t = start + dur + 0.3
        elif step[0] == "out":
            spans = "".join(f'<tspan fill="{c}">{_nb(s)}</tspan>' for s, c in step[1])
            body.append(f'<text x="{X0}" y="{y}" opacity="0">{spans}{at("opacity", [(0, 0), (t, 1)])}</text>')
            t += LINE_GAP
        y += LH
    # idle prompt + blinking cursor
    t += 0.2
    body.append(f'<g opacity="0">{at("opacity", [(0, 0), (t, 1)])}<text x="{X0}" y="{y}">{_prompt_spans("")}</text>'
                f'<rect x="{X0 + prompt_w:.1f}" y="{y - 15}" width="9" height="18" fill="{C["green"]}">'
                f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect></g>')
    H = y + 30
    cycle = t + HOLD

    def fmt(v):
        return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

    defs_s, body_s = "\n".join(defs), "".join(body)
    for k, (attr, frames, mode) in enumerate(anims):
        if mode == "linear":
            frames = frames + [(cycle, frames[-1][1])]
        keys = ";".join(f"{min(f / cycle, 1):.4f}" for f, _ in frames)
        vals = ";".join(fmt(v) for _, v in frames)
        tag = (f'<animate attributeName="{attr}" values="{vals}" keyTimes="{keys}" '
               f'calcMode="{mode}" dur="{cycle:.2f}s" repeatCount="indefinite"/>')
        defs_s = defs_s.replace(f"@@A{k}@@", tag, 1)
        body_s = body_s.replace(f"@@A{k}@@", tag, 1)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}">
<title>{html.escape(label)}</title>
<defs>{defs_s}
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00ff41" stop-opacity="0"/><stop offset=".5" stop-color="#00ff41" stop-opacity=".06"/><stop offset="1" stop-color="#00ff41" stop-opacity="0"/></linearGradient>
<pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".18"/></pattern></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="#0a0e0a" stroke="#1f3d24" stroke-width="2"/>
<path d="M1 13 a12 12 0 0 1 12 -12 H{W - 13} a12 12 0 0 1 12 12 V40 H1Z" fill="#161b16"/>
<circle cx="26" cy="21" r="6.5" fill="#ff5f57"/><circle cx="48" cy="21" r="6.5" fill="#febc2e"/><circle cx="70" cy="21" r="6.5" fill="#28c840"/>
{title_bar(title)}
<g style="white-space:pre" xml:space="preserve" font-family="{FONT}" font-size="{SIZE}">{body_s}</g>
<rect x="2" y="41" width="{W - 4}" height="{H - 43}" fill="url(#lines)" pointer-events="none"/>
<rect x="2" y="41" width="{W - 4}" height="120" fill="url(#scan)"><animate attributeName="y" from="-80" to="{H}" dur="5s" repeatCount="indefinite"/></rect>
</svg>
"""


def heading(cmd, start=0.3, per_char=0.06, hold=5.0):
    """A README-style heading ('> command' on a dark pill) in green that types
    itself out with a cursor, holds, then retypes (loops)."""
    text = "> " + cmd
    cw, size, h = 11.0, 20, 40
    n = len(text)
    w = n * cw + 36
    x0 = 12
    end = start + n * per_char
    cycle = end + hold
    # discrete steps: nothing until start, then one more char each per_char
    times = [0.0] + [start + i * per_char for i in range(n + 1)]
    widths = [0.0] + [i * cw for i in range(n + 1)]
    keys = ";".join(f"{t / cycle:.4f}" for t in times)
    vals = ";".join(f"{v:.1f}" for v in widths)
    cur = ";".join(f"{x0 + v + 1:.1f}" for v in widths)
    anim = f'calcMode="discrete" keyTimes="{keys}" dur="{cycle:.2f}s" repeatCount="indefinite"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h}" viewBox="0 0 {w:.0f} {h}" '
            f'role="img" aria-label="{html.escape(text)}"><title>{html.escape(text)}</title>'
            f'<defs><clipPath id="type"><rect x="{x0 - 2}" y="0" height="{h}" width="0">'
            f'<animate attributeName="width" values="{vals}" {anim}/></rect></clipPath></defs>'
            f'<rect x="0" y="2" width="{w:.0f}" height="{h - 4}" rx="7" fill="#1b211b" stroke="#1f3d24"/>'
            f'<text x="{x0}" y="{h / 2 + 7}" clip-path="url(#type)" fill="#00ff41" font-size="{size}" font-weight="700" '
            f'font-family="{FONT}" textLength="{n * cw:.0f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">'
            f'{_nb(text)}</text>'
            f'<rect y="{h / 2 - 9}" width="10" height="20" fill="#00ff41" x="{x0 + 1}">'
            f'<animate attributeName="x" values="{cur}" {anim}/>'
            f'<animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1s" repeatCount="indefinite"/>'
            f'</rect></svg>\n')
