#!/usr/bin/env python3
"""Generate the README's terminal-window sections into assets/.

    assets/term-json.svg       $ cat whoami.json
    assets/term-stack.svg      $ ls ~/languages-and-tools --learned-in=university
    assets/term-projects.svg   $ ./projects --featured

Edit the data below and run:  python .github/scripts/sections.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from term import C, heading, render  # noqa: E402

OUT = "assets"

P = C["punct"]          # punctuation
KEY = "#00ff41"         # JSON keys
STR = C["out"]          # JSON strings

WHOAMI = [
    ("name", "Ashton N. Ruiz"),
    ("handle", "esseeeeee"),
    ("location", "Cebu City, Philippines"),
    ("education", "BS Information Technology @ Cebu Institute of Technology - University"),
    ("focus", ["IT support", "networking", "web development"]),
    ("hardware", ["PC assembly", "troubleshooting", "electrical wiring"]),
    ("status", "open_to_work"),
    ("motto", "it is what it is"),
]

STACK = [
    ("languages/", [("html", "#e34c26"), ("css", "#6ea8fe"), ("javascript", "#f1e05a"), ("c", "#a8b9cc"),
                    ("php", "#8892bf"), ("java", "#f89820"), ("kotlin", "#a97bff"), ("python", "#ffd43b")]),
    ("frameworks/", [("react", "#61dafb"), ("tailwind", "#38bdf8")]),
    ("tools/", [("git", "#f05032"), ("mysql", "#5c9dd5"), ("supabase", "#3ecf8e"), ("figma", "#f24e1e")]),
]

PROJECTS = [
    ("001", "Jack-n-Poy", "rock-paper-scissors desktop game vs the CPU", "java swing"),
    ("002", "JAVA-CALCULATOR", "GUI calculator: interface + subclass design", "java swing"),
    ("003", "MELODIFY", "music library: search, genres, playlists", "react vite tailwind"),
    ("004", "PrintQueue", "student printing & pickup portal", "django python supabase"),
    ("005", "SHROME", "clothing store site: filters, quick view, bag", "react css"),
    ("006", "OOP2D-Game", "2D tile-based team game for OOP class", "java"),
]


def whoami():
    steps = [("cmd", "cat whoami.json"), ("out", [("{", P)])]
    for i, (k, v) in enumerate(WHOAMI):
        comma = "," if i < len(WHOAMI) - 1 else ""
        line = [("  ", P), (f'"{k}"', KEY), (": ", P)]
        if isinstance(v, list):
            line.append(("[", P))
            for j, item in enumerate(v):
                line.append((f'"{item}"', STR))
                if j < len(v) - 1:
                    line.append((", ", P))
            line.append(("]", P))
        else:
            line.append((f'"{v}"', STR))
        line.append((comma, P))
        steps.append(("out", line))
    steps.append(("out", [("}", P)]))
    return render(steps, "cat whoami.json: Ashton N. Ruiz, BSIT @ CIT-U, Cebu City, open to work", "cat whoami.json")


def stack():
    steps = [("cmd", "ls ~/languages-and-tools --learned-in=university")]
    for folder, items in STACK:
        line = [(f"{folder:<13}", "#3fb7ff")]
        for name, color in items:
            line += [("■ ", color), (f"{name}  ", C["out"])]
        steps.append(("out", line))
    names = ", ".join(n for _, items in STACK for n, _ in items)
    return render(steps, f"Languages and tools: {names}", "ls ~/languages-and-tools --learned-in=university")


def projects():
    steps = [("cmd", "./projects --featured")]
    head = f"{'PID':<5}{'REPO':<17}{'ABOUT':<47}STACK"
    steps.append(("out", [(head, C["muted"])]))
    steps.append(("out", [("─" * 92, "#1f3d24")]))
    for pid, repo, about, tech in PROJECTS:
        steps.append(("out", [(f"{pid:<5}", C["muted"]), (f"{repo:<17}", C["user"]),
                              (f"{about:<47}", C["out"]), (tech, "#bf5af2")]))
    steps.append(("out", [(f"[ OK ] {len(PROJECTS)} projects loaded — links below", C["green"])]))
    return render(steps, "Featured projects: " + ", ".join(p[1] for p in PROJECTS), "./projects --featured")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("term-json.svg", whoami),):
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(fn())
        print("wrote", os.path.join(OUT, name))
    for name, cmd in (("h-languages.svg", "ls ~/languages-and-tools --learned-in=university"),
                      ("h-projects.svg", "./projects --featured")):
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(heading(cmd))
        print("wrote", os.path.join(OUT, name))
