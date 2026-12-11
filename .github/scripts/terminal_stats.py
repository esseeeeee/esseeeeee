#!/usr/bin/env python3
"""Render a hacker-terminal style GitHub stats panel as an animated SVG.

Uses only public data (REST API + the public contributions calendar), so it
runs locally or in GitHub Actions. Set GITHUB_TOKEN to avoid rate limits.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("STATS_USER", "esseeeeee")
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/term-stats.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

GREEN = "#00ff41"
DIM = "#1f7a35"
TEXT = "#c9d1d9"
MUTED = "#6e7681"
BG = "#0a0e0a"
BORDER = "#1f3d24"
LEVELS = ["#112117", "#0a4d1c", "#0b8a2e", "#00c932", "#00ff41"]
FONT = "'Fira Code','JetBrains Mono',Consolas,'Courier New',monospace"


def get(url, api=True):
    req = urllib.request.Request(url, headers={"User-Agent": "terminal-stats"})
    if api:
        req.add_header("Accept", "application/vnd.github+json")
        if TOKEN:
            req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode("utf-8")
    return json.loads(body) if api else body


def fetch():
    user = get(f"https://api.github.com/users/{USER}")
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    own = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    langs = {}
    for r in own:
        for name, size in get(r["languages_url"]).items():
            langs[name] = langs.get(name, 0) + size

    page = get(f"https://github.com/users/{USER}/contributions", api=False)
    counts = {}
    for m in re.finditer(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)', page):
        n = re.match(r"(\d+) contribution", m.group(2).strip())
        counts[m.group(1)] = int(n.group(1)) if n else 0
    days = []
    for m in re.finditer(
        r'data-date="([\d-]+)" id="contribution-day-component-(\d+)-(\d+)" data-level="(\d)"', page
    ):
        date, row, col, level = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        cid = f"contribution-day-component-{row}-{col}"
        days.append((date, row, col, level, counts.get(cid, 0)))
    return user, own, stars, langs, days


def uptime(created):
    start = dt.datetime.strptime(created[:10], "%Y-%m-%d").date()
    today = dt.date.today()
    months = (today.year - start.year) * 12 + today.month - start.month
    return f"{months // 12}y {months % 12}m", start.isoformat()


def streaks(days):
    ordered = sorted(days)
    best = cur = 0
    for d in ordered:
        cur = cur + 1 if d[4] > 0 else 0
        best = max(best, cur)
    # current streak counts back from today (today may still be empty)
    current = 0
    for i, d in enumerate(reversed(ordered)):
        if d[4] > 0:
            current += 1
        elif i > 0:
            break
    return current, best


HOLD = 7.0          # seconds the finished screen stays up before the loop restarts
CHAR_W = 8.4       # approx monospace advance at 14px (Fira Code / Consolas)
TYPE_SPEED = 0.055  # seconds per typed character


def render(user, repos, stars, langs, days):
    """Build the SVG. Every animation loops: type, print, hold, clear, repeat.

    Animations are SMIL with calcMode=discrete over one shared cycle, so the
    whole screen restarts in sync. Timings are collected first and turned into
    keyTimes once the cycle length is known.
    """
    W, PAD, LH = 860, 26, 21
    esc = html.escape
    parts, anims = [], []
    t = [0.3]

    def at(attr, frames):
        """frames: [(time, value), ...]; first value holds from 0."""
        anims.append((attr, frames))
        return f"@@A{len(anims) - 1}@@"

    def show(when):
        return at("opacity", [(0, 0), (when, 1)])

    def text(x, y, content, when, cls="t", anchor=None, chars=None):
        extra = f' text-anchor="{anchor}"' if anchor else ""
        if chars:
            extra += f' textLength="{chars * CHAR_W:.1f}" lengthAdjust="spacing"'
        parts.append(f'<text x="{x}" y="{y}" xml:space="preserve" class="{cls}"{extra} opacity="0">'
                     f'{content}{show(when)}</text>')

    def prompt(y, cmd):
        """Prompt appears, then the command is typed character by character."""
        head = "ashton@cebu:~$ "
        x0 = PAD + len(head) * CHAR_W
        start = t[0]
        frames = [(0, x0)]
        for i in range(1, len(cmd) + 1):
            frames.append((start + 0.25 + i * TYPE_SPEED, x0 + i * CHAR_W))
        cid = f"clip{len(parts)}"
        parts.append(f'<clipPath id="{cid}"><rect x="{PAD - 2}" y="{y - 16}" height="22" width="{x0 - PAD + 2}">'
                     + at("width", [(f0, v - PAD + 2) for f0, v in frames]) + "</rect></clipPath>")
        parts.append(
            f'<g clip-path="url(#{cid})" opacity="0">{show(start)}'
            f'<text x="{PAD}" y="{y}" xml:space="preserve" class="t" textLength="{len(head + cmd) * CHAR_W:.1f}" lengthAdjust="spacing"><tspan class="pu">ashton@cebu</tspan>'
            f'<tspan class="pm">:</tspan><tspan class="pt">~</tspan><tspan class="pm">$ </tspan><tspan class="g">{esc(cmd)}</tspan></text></g>'
        )
        # typing cursor rides along while typing
        if cmd:
            parts.append(f'<rect y="{y - 13}" width="9" height="16" fill="{GREEN}" opacity="0">'
                         + at("x", [(f0, v) for f0, v in frames])
                         + at("opacity", [(0, 0), (start, 1), (frames[-1][0] + 0.15, 0)]) + "</rect>")
        t[0] = frames[-1][0] + 0.35

    up, since = uptime(user["created_at"])
    total = sum(d[4] for d in days)
    active = sum(1 for d in days if d[4] > 0)
    cur, best = streaks(days)
    last = max((d[0] for d in days if d[4] > 0), default="never")

    # ---- recon -------------------------------------------------------------
    y = 78
    prompt(y, f"top --user {USER}")
    y += LH
    label = f"[*] resolving github.com/{USER} "
    text(PAD, y, f'<tspan class="d">[*]</tspan> resolving github.com/{esc(USER)}', t[0], chars=len(label) - 1)
    dots_x = PAD + len(label) * CHAR_W
    n_dots = 13
    for i in range(n_dots):
        text(f"{dots_x + i * CHAR_W:.1f}", y, '<tspan class="d">.</tspan>', t[0] + 0.1 + i * 0.06)
    t[0] += 0.1 + n_dots * 0.06 + 0.15
    text(f"{dots_x + (n_dots + 1) * CHAR_W:.1f}", y, '<tspan class="g">[ OK ]</tspan>', t[0])
    t[0] += 0.25
    y += LH + 6

    info = [
        ("user", f"{user['login']}"),
        ("uptime", f"{up}  (since {since})"),
        ("repos", f"{len(repos)} owned / {user['public_repos']} public"),
        ("stars", f"{stars}"),
        ("followers", f"{user['followers']}"),
        ("commits/1y", f"{total} contributions"),
        ("active days", f"{active} / {len(days)}"),
        ("streak", f"{cur}d now · {best}d best"),
        ("last ping", last),
    ]
    info_top = y
    for k, v in info:
        text(PAD, y, f'<tspan class="g">[+]</tspan> <tspan class="m">{k:<12}:</tspan> {esc(v)}', t[0])
        t[0] += 0.09
        y += LH
    info_bottom = y

    # ---- languages (right column) -----------------------------------------
    lx, ly = 470, info_top
    text(lx, ly, '<tspan class="g">&gt;&gt;</tspan> <tspan class="m">lang --top 6 --by bytes</tspan>', t[0])
    t[0] += 0.2
    ly += LH + 4
    tot = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    segs, seg_w, seg_gap = 20, 8, 2
    bar_x = lx + 112
    for name, size in top:
        pct = size / tot * 100
        filled = max(1, round(pct / 100 * segs))
        row_t = t[0]
        text(lx, ly, esc(name[:12]), row_t)
        for i in range(segs):
            parts.append(f'<rect x="{bar_x + i * (seg_w + seg_gap)}" y="{ly - 11}" width="{seg_w}" height="12" '
                         f'fill="#173d22" opacity="0">{show(row_t)}</rect>')
        for i in range(filled):
            parts.append(f'<rect x="{bar_x + i * (seg_w + seg_gap)}" y="{ly - 11}" width="{seg_w}" height="12" '
                         f'fill="{GREEN}" opacity="0">{show(row_t + 0.05 + i * 0.035)}</rect>')
        text(W - PAD, ly, f"{pct:.1f}%", row_t + 0.05 + filled * 0.035, cls="t m", anchor="end")
        t[0] = row_t + 0.12
        ly += LH
    t[0] += 0.3

    # ---- activity grid -----------------------------------------------------
    y = max(info_bottom, ly) + 18
    prompt(y, "./activity --last 52w --render blocks")
    y += 14
    cols = max((d[2] for d in days), default=52) + 1
    cell, gap = 11, 3
    grid_w = cols * (cell + gap) - gap
    gx = PAD + (W - 2 * PAD - grid_w) / 2
    sweep = 1.6
    t0 = t[0]
    parts.append(f'<g opacity="0">{show(t0)}')
    for date, row, col, level, n in days:
        x = gx + col * (cell + gap)
        lit = t0 + 0.1 + col / cols * sweep
        fill = LEVELS[0]
        anim = ""
        if level:
            # flash bright as the scanner passes, then settle on the real level
            anim = at("fill", [(0, LEVELS[0]), (lit, "#b6ffc8"), (lit + 0.12, LEVELS[level])])
        parts.append(f'<rect x="{x:.1f}" y="{y + row * (cell + gap)}" width="{cell}" height="{cell}" rx="2" '
                     f'fill="{fill}"><title>{date}: {n}</title>{anim}</rect>')
    parts.append("</g>")
    grid_h = 7 * (cell + gap) - gap
    # scanner bar sweeping across the grid
    parts.append(f'<rect y="{y - 3}" width="3" height="{grid_h + 6}" fill="{GREEN}" opacity="0">'
                 + at("x", [(0, gx), (t0 + 0.1, gx)] + [
                     (t0 + 0.1 + c / cols * sweep, gx + c * (cell + gap) + cell + 1) for c in range(cols)])
                 + at("opacity", [(0, 0), (t0 + 0.1, 0.8), (t0 + 0.1 + sweep + 0.05, 0)]) + "</rect>")
    t[0] = t0 + 0.1 + sweep + 0.2
    y += 7 * (cell + gap) + 16
    legend = " ".join(f'<tspan fill="{c}">■</tspan>' for c in LEVELS)
    text(PAD, y, f'<tspan class="m">{total} hits in the last 52 weeks</tspan>', t[0], cls="t s")
    text(W - PAD, y, f'<tspan class="m">less </tspan>{legend}<tspan class="m"> more</tspan>', t[0], cls="t s", anchor="end")
    t[0] += 0.3
    y += LH + 10

    # ---- idle prompt with blinking cursor ---------------------------------
    text(PAD, y, f'<tspan class="pu">ashton@cebu</tspan><tspan class="pm">:</tspan>'
                 f'<tspan class="pt">~</tspan><tspan class="pm">$</tspan>', t[0], chars=len("ashton@cebu:~$"))
    cursor_x = PAD + len("ashton@cebu:~$ ") * CHAR_W
    parts.append(f'<g opacity="0">{show(t[0])}<rect x="{cursor_x:.1f}" y="{y - 13}" width="9" height="16" fill="{GREEN}">'
                 f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" calcMode="discrete" dur="1s" '
                 f'repeatCount="indefinite"/></rect></g>')
    H = y + 24
    cycle = t[0] + HOLD

    def fmt(v):
        return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

    body = "\n".join(parts)
    for i, (attr, frames) in enumerate(anims):
        keys = ";".join(f"{min(f0 / cycle, 1):.4f}" for f0, _ in frames)
        vals = ";".join(fmt(v) for _, v in frames)
        body = body.replace(
            f"@@A{i}@@",
            f'<animate attributeName="{attr}" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/>', 1)

    style = f"""
    .t {{ font: 14px {FONT}; fill: {TEXT}; white-space: pre; }}
    .s {{ font-size: 12px; }}
    .g {{ fill: {GREEN}; }} .b {{ fill: #3fb7ff; }} .m {{ fill: {MUTED}; }}
    .pu {{ fill: #5ac8fa; }} .pm {{ fill: #8e8e93; }} .pt {{ fill: #bf5af2; }}
    .d {{ fill: {DIM}; }}
    """
    head = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal-style GitHub stats for {esc(USER)}">
<title>{esc(USER)} — GitHub stats</title>
<defs>
  <pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".18"/></pattern>
  <linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00ff41" stop-opacity="0"/><stop offset=".5" stop-color="#00ff41" stop-opacity=".06"/><stop offset="1" stop-color="#00ff41" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow" cx="50%" cy="0%" r="80%"><stop offset="0" stop-color="#00ff41" stop-opacity=".07"/><stop offset="1" stop-color="#00ff41" stop-opacity="0"/></radialGradient>
</defs>
<style>{style}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="url(#glow)"/>
<path d="M1 13 a12 12 0 0 1 12 -12 H{W - 13} a12 12 0 0 1 12 12 V40 H1Z" fill="#161b16"/>
<circle cx="26" cy="21" r="6.5" fill="#ff5f57"/><circle cx="48" cy="21" r="6.5" fill="#febc2e"/><circle cx="70" cy="21" r="6.5" fill="#28c840"/>
<rect x="334.2" y="10" width="191.6" height="22" rx="6" fill="#262c26"/><text x="430.0" y="26" fill="#e6edf3" font-size="14" font-weight="700" text-anchor="middle" font-family="Consolas,Menlo,'DejaVu Sans Mono','Courier New',monospace" xml:space="preserve">&gt; top --user esseeeeee</text>
"""
    tail = (f'<rect x="1" y="35" width="{W - 2}" height="{H - 36}" fill="url(#lines)" pointer-events="none"/>\n'
            f'<rect x="1" y="35" width="{W - 2}" height="120" fill="url(#band)" pointer-events="none">'
            f'<animate attributeName="y" from="-80" to="{H}" dur="5s" repeatCount="indefinite"/></rect>\n</svg>\n')
    return head + body + "\n" + tail


def main():
    svg = render(*fetch())
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
