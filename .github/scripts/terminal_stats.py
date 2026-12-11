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
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/terminal-stats.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

GREEN = "#00ff41"
DIM = "#1f7a35"
TEXT = "#c9d1d9"
MUTED = "#6e7681"
BG = "#0d1117"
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


def render(user, repos, stars, langs, days):
    W, PAD, LH = 860, 26, 21
    esc = html.escape
    parts = []
    delay = [0.0]

    def line(x, y, content, cls="t", step=0.12):
        parts.append(
            f'<text x="{x}" y="{y}" xml:space="preserve" class="{cls} r" style="animation-delay:{delay[0]:.2f}s">{content}</text>'
        )
        delay[0] += step

    def prompt(y, cmd):
        line(
            PAD, y,
            f'<tspan class="g">root@{esc(USER)}</tspan><tspan class="m">:</tspan>'
            f'<tspan class="b">~</tspan><tspan class="m">$ </tspan>{esc(cmd)}',
            step=0.25,
        )

    up, since = uptime(user["created_at"])
    total = sum(d[4] for d in days)
    active = sum(1 for d in days if d[4] > 0)
    cur, best = streaks(days)
    last = max((d[0] for d in days if d[4] > 0), default="never")

    y = 70
    prompt(y, f"./recon --target {USER}")
    y += LH
    line(PAD, y, '<tspan class="d">[*]</tspan> resolving github.com/' + esc(USER)
         + ' <tspan class="d">.............</tspan> <tspan class="g">[ OK ]</tspan>')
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
        line(PAD, y, f'<tspan class="g">[+]</tspan> <tspan class="m">{k:<12}</tspan>'
             f'<tspan class="m">:</tspan> {esc(v)}')
        y += LH
    info_bottom = y

    # languages, right column, aligned with the info block
    lx, ly = 470, info_top
    delay_save = delay[0]
    delay[0] = 0.8
    line(lx, ly, '<tspan class="g">&gt;&gt;</tspan> <tspan class="m">lang --top 6 --by bytes</tspan>')
    ly += LH + 4
    tot = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    segs, seg_w, seg_gap = 20, 8, 2
    bar_x = lx + 112
    for name, size in top:
        pct = size / tot * 100
        filled = max(1, round(pct / 100 * segs))
        line(lx, ly, esc(name[:12]))
        blocks = [f'<g class="r" style="animation-delay:{delay[0] - 0.12:.2f}s">']
        for i in range(segs):
            fill = GREEN if i < filled else "#173d22"
            blocks.append(f'<rect x="{bar_x + i * (seg_w + seg_gap)}" y="{ly - 11}" width="{seg_w}" height="12" fill="{fill}"/>')
        blocks.append("</g>")
        parts.extend(blocks)
        parts.append(f'<text x="{W - PAD}" y="{ly}" text-anchor="end" class="t m r" '
                     f'style="animation-delay:{delay[0] - 0.12:.2f}s">{pct:.1f}%</text>')
        ly += LH
    delay[0] = max(delay_save, delay[0])

    # contribution grid
    y = max(info_bottom, ly) + 18
    prompt(y, "./activity --last 52w --render blocks")
    y += 14
    cols = max((d[2] for d in days), default=52) + 1
    cell, gap = 11, 3
    grid_w = cols * (cell + gap) - gap
    gx = PAD + (W - 2 * PAD - grid_w) / 2
    grid = [f'<g class="r" style="animation-delay:{delay[0]:.2f}s">']
    for date, row, col, level, n in days:
        grid.append(
            f'<rect x="{gx + col * (cell + gap):.1f}" y="{y + row * (cell + gap)}" width="{cell}" '
            f'height="{cell}" rx="2" fill="{LEVELS[level]}"><title>{date}: {n}</title></rect>'
        )
    grid.append("</g>")
    parts.extend(grid)
    delay[0] += 0.4
    y += 7 * (cell + gap) + 16
    legend = " ".join(f'<tspan fill="{c}">■</tspan>' for c in LEVELS)
    line(PAD, y, f'<tspan class="m">{total} hits in the last 52 weeks</tspan>', cls="t s")
    parts.append(
        f'<text x="{W - PAD}" y="{y}" text-anchor="end" class="t s r" '
        f'style="animation-delay:{delay[0]:.2f}s"><tspan class="m">less </tspan>{legend}'
        f'<tspan class="m"> more</tspan></text>'
    )
    y += LH + 10
    prompt(y, "")
    cursor_x = PAD + len(f"root@{USER}:~$ ") * 8.43
    parts.append(
        f'<rect class="cur r" x="{cursor_x:.1f}" y="{y - 13}" width="9" height="16" fill="{GREEN}" '
        f'style="animation-delay:{delay[0]:.2f}s"/>'
    )
    H = y + 24

    style = f"""
    .t {{ font: 14px {FONT}; fill: {TEXT}; white-space: pre; }}
    .s {{ font-size: 12px; }}
    .g {{ fill: {GREEN}; }} .b {{ fill: #3fb7ff; }} .m {{ fill: {MUTED}; }}
    .d {{ fill: {DIM}; }} .dd {{ fill: #173d22; }}
    .r {{ opacity: 0; animation: in .25s steps(2) forwards; }}
    .cur {{ animation: in .1s forwards, blink 1s steps(1) infinite; }}
    @keyframes in {{ to {{ opacity: 1; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    """
    head = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal-style GitHub stats for {esc(USER)}">
<title>{esc(USER)} — GitHub stats</title>
<defs>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#00ff41" opacity=".035"/></pattern>
  <radialGradient id="glow" cx="50%" cy="0%" r="80%"><stop offset="0" stop-color="#00ff41" stop-opacity=".07"/><stop offset="1" stop-color="#00ff41" stop-opacity="0"/></radialGradient>
</defs>
<style>{style}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="url(#glow)"/>
<path d="M.5 34.5H{W - .5}" stroke="{BORDER}"/>
<circle cx="22" cy="18" r="5.5" fill="#ff5f56" opacity=".85"/><circle cx="40" cy="18" r="5.5" fill="#ffbd2e" opacity=".85"/><circle cx="58" cy="18" r="5.5" fill="#27c93f" opacity=".85"/>
<text x="{W / 2}" y="22" text-anchor="middle" class="t s"><tspan class="m">root@{esc(USER)}: ~ — zsh — {W}x{H}</tspan></text>
"""
    tail = f'<rect x="1" y="35" width="{W - 2}" height="{H - 36}" rx="9" fill="url(#scan)" pointer-events="none"/>\n</svg>\n'
    return head + "\n".join(parts) + "\n" + tail


def main():
    svg = render(*fetch())
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
