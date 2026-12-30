#!/usr/bin/env python3
"""Render animated contribution-square SVG cards + README.md.

Pure standard library: no pip installs needed locally or in GitHub Actions.
Everything visual is made of rounded squares, animated with CSS keyframes
inside each SVG (GitHub serves README images with no JavaScript).
"""
import json
import math
import os
import random
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE = os.path.join(ROOT, "profile")
CARDS = os.path.join(PROFILE, "cards")
LOOP = "12s"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

# 5x7 pixel font (only the glyphs the header name can need)
PIXEL = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["00000"] * 7,
}


def load_json(path, default=None):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def sample_data():
    """Deterministic placeholder until the first Actions fetch lands."""
    rng = random.Random(1975)
    weeks = []
    for w in range(52):
        week = []
        for _ in range(7):
            r = rng.random()
            week.append(0 if r < 0.55 else 1 if r < 0.75 else 2 if r < 0.88 else 3 if r < 0.96 else 5)
        weeks.append(week)
    return {
        "sample": True,
        "stats": {"commits": 128, "prs": 14, "issues": 9, "stars": 6, "repos": 5},
        "languages": [
            {"name": "Python", "percent": 46, "color": "#3572A5"},
            {"name": "JavaScript", "percent": 28, "color": "#F1E05A"},
            {"name": "HTML", "percent": 16, "color": "#E34C26"},
            {"name": "CSS", "percent": 10, "color": "#663399"},
        ],
        "calendar": weeks,
        "total_contributions": sum(sum(w) for w in weeks),
        "current_streak": 4,
        "longest_streak": 11,
    }


def css():
    return f"""
    text {{ font-family: {FONT}; }}
    .sq {{ animation: build {LOOP} ease-in-out infinite; }}
    .fade {{ animation: build {LOOP} ease-in-out infinite; }}
    .type {{ animation: typein {LOOP} steps(28) infinite; }}
    .slide {{ animation: slidein {LOOP} ease-out infinite; }}
    .flip {{ transform-box: fill-box; transform-origin: center;
             animation: flipin {LOOP} ease-out infinite; }}
    .drop {{ animation: dropin {LOOP} ease-out infinite; }}
    @keyframes build {{
      0% {{ opacity: 0; }} 7% {{ opacity: 1; }}
      92% {{ opacity: 1; }} 100% {{ opacity: 0; }}
    }}
    @keyframes typein {{
      0% {{ clip-path: inset(0 100% 0 0); opacity: 1; }}
      12% {{ clip-path: inset(0 0 0 0); opacity: 1; }}
      92% {{ clip-path: inset(0 0 0 0); opacity: 1; }}
      100% {{ clip-path: inset(0 0 0 0); opacity: 0; }}
    }}
    @keyframes slidein {{
      0% {{ opacity: 0; transform: translateX(-26px); }}
      9% {{ opacity: 1; transform: translateX(0); }}
      92% {{ opacity: 1; transform: translateX(0); }}
      100% {{ opacity: 0; transform: translateX(0); }}
    }}
    @keyframes flipin {{
      0% {{ opacity: 0; transform: rotateX(88deg); }}
      8% {{ opacity: 1; transform: rotateX(0deg); }}
      92% {{ opacity: 1; transform: rotateX(0deg); }}
      100% {{ opacity: 0; transform: rotateX(0deg); }}
    }}
    @keyframes dropin {{
      0% {{ opacity: 0; transform: translateY(-14px); }}
      8% {{ opacity: 1; transform: translateY(0); }}
      92% {{ opacity: 1; transform: translateY(0); }}
      100% {{ opacity: 0; transform: translateY(0); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .sq, .fade, .type, .slide, .flip, .drop {{ animation: none; }}
    }}
    """


def wrap(width, height, colors, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{css()}</style>"
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" '
        f'fill="{colors["card"]}" stroke="{colors["border"]}" stroke-width="2"/>'
        f"{body}</svg>"
    )


def sq(x, y, size, fill, delay, cls="sq", rx=None):
    rx = max(2, size * 0.22) if rx is None else rx
    return (
        f'<rect class="{cls}" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" '
        f'width="{size:.1f}" height="{size:.1f}" rx="{rx:.1f}" fill="{fill}"/>'
    )


def text(x, y, content, size, fill, delay=0.0, cls="fade", anchor="start", weight="400"):
    return (
        f'<text class="{cls}" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}">{escape(content)}</text>'
    )


def sample_badge(colors, x, y):
    return text(x, y, "sample data", 17,
                colors["secondary"], 0.4, anchor="end")


# ---------------------------------------------------------------- cards

def header(cfg, grid, c):
    body = []
    step = 364.0 / max(1, len(grid))
    cell = step * 0.88
    ox, oy = 52, 48
    for gy, row in enumerate(grid):
        for gx, level in enumerate(row):
            delay = (gx + gy) * 0.016
            body.append(sq(ox + gx * step, oy + gy * step, cell,
                           c["avatarShades"][level], delay))
    # faint contribution backdrop behind the pixel name
    rng = random.Random(42)
    bx, by = 452, 62
    for gy in range(9):
        for gx in range(46):
            level = rng.choice([0, 0, 0, 0, 0, 0, 1])
            body.append(sq(bx + gx * 16.4, by + gy * 16.4, 13.5,
                           c["squares"][level], gx * 0.03))
    # pixel name
    name = cfg["name"].upper()[:8]
    pcell, pstep = 15.0, 17.2
    nx, ny = 470, 84
    for ci, ch in enumerate(name):
        glyph = PIXEL.get(ch, PIXEL[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    delay = 0.25 + (ci * 6 + gx) * 0.045 + gy * 0.02
                    body.append(sq(nx + (ci * 6 + gx) * pstep, ny + gy * pstep,
                                   pcell, c["squares"][4], delay))
    body.append(text(470, 262, f'{cfg["fullName"]} · {cfg["brand"]}', 27,
                     c["text"], 0.9, weight="700"))
    body.append(text(470, 306, cfg["role"], 27, c["squares"][3], 1.15, cls="type"))
    body.append(text(470, 348, cfg["location"], 23, c["secondary"], 1.5))
    body.append(text(470, 390, cfg["tagline"], 22, c["secondary"], 1.8, cls="type"))
    return wrap(1280, 420, c, "".join(body), f'{cfg["fullName"]} — {cfg["role"]}')


def about(cfg, c):
    body = [text(52, 58, "$ git log --oneline", 26, c["squares"][3], 0.1, cls="type", weight="700")]
    rows = cfg["about"][:4]
    top, row_h = 104, 52
    # branch line between first and last node
    body.append(
        f'<rect class="fade" style="animation-delay:0.3s" x="76" y="{top - 8}" '
        f'width="4" height="{row_h * (len(rows) - 1) + 16}" rx="2" fill="{c["squares"][2]}"/>'
    )
    for i, item in enumerate(rows):
        y = top + i * row_h
        delay = 0.35 + i * 0.28
        body.append(sq(66, y - 12, 24, c["squares"][4 - (i % 3)], delay, cls="drop"))
        body.append(text(122, y + 8, item["message"], 25, c["text"], delay, cls="slide"))
        body.append(text(1228, y + 8, item["date"], 21, c["secondary"], delay + 0.15, anchor="end"))
    return wrap(1280, 320, c, "".join(body), "About")


def stack(cfg, c):
    body = []
    y = 56
    tile_w, tile_h, gap = 134, 112, 16
    for cat in cfg["stack"]:
        body.append(text(52, y, cat["title"], 24, c["squares"][3], 0.1, weight="700"))
        ty = y + 22
        for i, item in enumerate(cat["items"][:8]):
            x = 52 + i * (tile_w + gap)
            delay = 0.2 + i * 0.12
            body.append(
                f'<g class="flip" style="animation-delay:{delay:.2f}s">'
                f'<rect x="{x}" y="{ty}" width="{tile_w}" height="{tile_h}" rx="12" '
                f'fill="{c["squares"][0]}" stroke="{c["border"]}"/>'
                f'<rect x="{x + tile_w / 2 - 17}" y="{ty + 16}" width="34" height="34" rx="8" '
                f'fill="{c["squares"][3]}"/>'
                f'<text x="{x + tile_w / 2}" y="{ty + 40}" font-size="19" font-weight="700" '
                f'fill="{c["card"]}" text-anchor="middle">{escape(item["mark"])}</text>'
                f'<text x="{x + tile_w / 2}" y="{ty + 80}" font-size="16" '
                f'fill="{c["text"]}" text-anchor="middle">{escape(item["label"])}</text>'
                f"</g>"
            )
        y = ty + tile_h + 52
    return wrap(1280, y - 16, c, "".join(body), "Tech stack")


def stats(data, c):
    body = [text(40, 56, "GitHub stats", 26, c["text"], 0.1, weight="700")]
    items = [("Commits", data["stats"]["commits"]), ("PRs", data["stats"]["prs"]),
             ("Issues", data["stats"]["issues"]), ("Stars", data["stats"]["stars"]),
             ("Repos", data["stats"]["repos"])]
    base_y, max_blocks = 252, 6
    for i, (label, value) in enumerate(items):
        x = 52 + i * 112
        blocks = 1 if value <= 0 else max(1, min(max_blocks, round(math.log10(value + 1) * 3.2)))
        for b in range(blocks):
            delay = 0.3 + i * 0.15 + b * 0.09
            body.append(sq(x, base_y - (b + 1) * 22, 21, c["squares"][min(4, 1 + b // 2)],
                           delay, cls="drop"))
        body.append(text(x + 10, base_y - blocks * 22 - 14, str(value), 26,
                         c["text"], 0.5 + i * 0.15, anchor="middle", weight="700"))
        body.append(text(x + 10, base_y + 30, label, 19, c["secondary"],
                         0.6 + i * 0.15, anchor="middle"))
    if data.get("sample"):
        body.append(sample_badge(c, 590, 56))
    return wrap(630, 310, c, "".join(body), "GitHub stats")


def languages(data, c):
    body = [text(40, 56, "Top languages", 26, c["text"], 0.1, weight="700")]
    langs = data["languages"][:5]
    cells = []
    for lang in langs:
        cells += [lang["color"]] * round(lang["percent"])
    cells = (cells + [c["squares"][0]] * 100)[:100]
    for i, color in enumerate(cells):
        gx, gy = i % 10, i // 10
        body.append(sq(48 + gx * 27, 84 + gy * 21, 18, color,
                       0.25 + i * 0.018))
    for i, lang in enumerate(langs):
        y = 108 + i * 42
        body.append(sq(352, y - 17, 20, lang["color"], 0.6 + i * 0.15, cls="drop"))
        body.append(text(386, y, f'{lang["name"]}  {lang["percent"]:.0f}%', 22,
                         c["text"], 0.7 + i * 0.15))
    if data.get("sample"):
        body.append(sample_badge(c, 590, 56))
    return wrap(630, 310, c, "".join(body), "Top languages")


def streak(data, c):
    body = [text(52, 56, "Contribution streak", 26, c["text"], 0.1, weight="700")]
    weeks = data["calendar"][-52:]
    cell, step = 17, 20.4
    ox, oy = 52, 84
    flat = [d for week in weeks for d in week]
    longest_end = -1
    run = best = 0
    for i, count in enumerate(flat):
        run = run + 1 if count > 0 else 0
        if run > best:
            best, longest_end = run, i
    hot = set(range(longest_end - best + 1, longest_end + 1)) if best else set()
    for wi, week in enumerate(weeks):
        for di, count in enumerate(week):
            level = 0 if count == 0 else 1 if count <= 2 else 2 if count <= 5 else 3 if count <= 9 else 4
            fill = c["squares"][level]
            idx = wi * 7 + di
            if idx in hot and level == 0:
                fill = c["squares"][1]
            body.append(sq(ox + wi * step, oy + di * step, cell, fill,
                           0.2 + wi * 0.022 + di * 0.01))
    y = oy + 7 * step + 44
    facts = [(f'{data["total_contributions"]}', "total contributions"),
             (f'{data["current_streak"]} days', "current streak"),
             (f'{data["longest_streak"]} days', "longest streak")]
    for i, (value, label) in enumerate(facts):
        x = 52 + i * 400
        body.append(text(x, y, value, 30, c["squares"][3], 1.2 + i * 0.2, weight="700"))
        body.append(text(x + 8 + len(value) * 19, y, label, 21, c["secondary"], 1.35 + i * 0.2))
    if data.get("sample"):
        body.append(sample_badge(c, 1228, 56))
    return wrap(1280, 330, c, "".join(body), "Contribution streak")


def projects_heading(c):
    body = []
    rng = random.Random(7)
    for gx in range(30):
        body.append(sq(52 + gx * 22, 26, 17, c["squares"][rng.choice([1, 2, 3, 4])], gx * 0.03))
    body.append(text(52, 92, "Featured work", 32, c["text"], 0.5, cls="type", weight="700"))
    return wrap(1280, 118, c, "".join(body), "Featured work")


def project_card(project, c, seed):
    body = []
    rng = random.Random(seed)
    for gx in range(24):
        body.append(sq(36 + gx * 23, 30, 16, c["squares"][rng.choice([0, 1, 2, 3])], gx * 0.025))
    body.append(text(36, 92, project["name"], 29, c["text"], 0.35, cls="slide", weight="700"))
    # wrap description to two lines of ~52 chars
    words, lines, cur = project["description"].split(), [], ""
    for word in words:
        if len(cur) + len(word) + 1 > 44 and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    for i, line in enumerate(lines[:2]):
        body.append(text(36, 128 + i * 30, line, 21, c["secondary"], 0.55 + i * 0.15))
    x = 36
    body.append(sq(x, 168, 16, c["squares"][4], 0.85, cls="drop"))
    body.append(text(x + 26, 183, project["language"], 20, c["text"], 0.9))
    x += 40 + len(project["language"]) * 13
    for tag in project["tags"]:
        w = len(tag) * 12 + 26
        body.append(
            f'<g class="fade" style="animation-delay:1.0s">'
            f'<rect x="{x}" y="160" width="{w}" height="32" rx="16" fill="none" '
            f'stroke="{c["border"]}"/>'
            f'<text x="{x + w / 2}" y="182" font-size="18" fill="{c["secondary"]}" '
            f'text-anchor="middle">{escape(tag)}</text></g>'
        )
        x += w + 12
    return wrap(630, 212, c, "".join(body), project["name"])


def link_card(link, c):
    body = [
        f'<g class="flip" style="animation-delay:0.2s">'
        f'<rect x="26" y="22" width="40" height="40" rx="10" fill="{c["squares"][3]}"/>'
        f'<text x="46" y="50" font-size="20" font-weight="700" fill="{c["card"]}" '
        f'text-anchor="middle">{escape(link["mark"])}</text></g>',
        text(84, 52, link["label"], 25, c["text"], 0.45, cls="type", weight="700"),
        sq(252, 34, 17, c["squares"][4], 0.9, cls="drop"),
    ]
    return wrap(295, 84, c, "".join(body), link["label"])


def footer(c):
    body = [text(52, 54, "$ git push origin main", 25, c["squares"][3], 0.1, cls="type", weight="700")]
    for i in range(30):
        body.append(sq(52 + i * 24, 74, 18, c["squares"][4], 0.5 + i * 0.035))
    body.append(text(800, 92, "Everything up-to-date", 21, c["secondary"], 2.0, cls="type"))
    return wrap(1280, 122, c, "".join(body), "Everything up-to-date")


def picture(name, alt, width="100%"):
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="profile/cards/{name}-dark.svg">'
        f'<source media="(prefers-color-scheme: light)" srcset="profile/cards/{name}-light.svg">'
        f'<img alt="{escape(alt)}" src="profile/cards/{name}-light.svg" width="{width}">'
        f"</picture>"
    )


def build_readme(cfg):
    parts = ['<div align="center">', picture("header", cfg["fullName"]),
             picture("about", "About"), picture("stack", "Tech stack")]
    parts.append(picture("stats", "GitHub stats", "49%") + " " +
                 picture("languages", "Top languages", "49%"))
    parts.append(picture("streak", "Contribution streak"))
    parts.append(picture("projects", "Featured work"))
    for i in range(0, len(cfg["projects"]), 2):
        row = []
        for project in cfg["projects"][i:i + 2]:
            slug = project["name"].lower().replace(" ", "-").replace("·", "").replace("--", "-")
            row.append(f'<a href="{project["url"]}">{picture("project-" + slug, project["name"], "49%")}</a>')
        parts.append(" ".join(row))
    row = []
    for link in cfg["links"]:
        slug = link["label"].lower().replace(" ", "-")
        row.append(f'<a href="{link["url"]}">{picture("link-" + slug, link["label"], "23%")}</a>')
    parts.append(" ".join(row))
    parts.append(picture("footer", "Everything up-to-date"))
    parts.append("</div>")
    parts.append(
        f'<sub>{escape(cfg["fullName"])} ({escape(cfg["brand"])}) — {escape(cfg["role"])} '
        f'in {escape(cfg["location"])}. '
        f'<a href="https://www.youtube.com/@steelandsaltTV">Steel and Salt on YouTube</a> · '
        f'<a href="https://instagram.com/steelandsalt.tv">Instagram</a> · '
        f'<a href="https://karan-singh-operations.lovable.app">Portfolio</a></sub>'
    )
    return "\n\n".join(parts) + "\n"


def slugify(name):
    return name.lower().replace(" ", "-").replace("·", "").replace("--", "-")


def main():
    cfg = load_json(os.path.join(PROFILE, "config.json"))
    grid = load_json(os.path.join(PROFILE, "avatar-grid.json"))
    data = load_json(os.path.join(PROFILE, "data", "github.json")) or sample_data()
    os.makedirs(CARDS, exist_ok=True)
    written = []
    for theme in ("light", "dark"):
        c = cfg["colors"][theme]
        cards = {
            "header": header(cfg, grid, c),
            "about": about(cfg, c),
            "stack": stack(cfg, c),
            "stats": stats(data, c),
            "languages": languages(data, c),
            "streak": streak(data, c),
            "projects": projects_heading(c),
            "footer": footer(c),
        }
        for i, project in enumerate(cfg["projects"]):
            cards["project-" + slugify(project["name"])] = project_card(project, c, 100 + i)
        for link in cfg["links"]:
            cards["link-" + slugify(link["label"])] = link_card(link, c)
        for name, svg in cards.items():
            path = os.path.join(CARDS, f"{name}-{theme}.svg")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(svg)
            written.append(path)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(build_readme(cfg))
    print(f"rendered {len(written)} cards + README.md (sample={bool(data.get('sample'))})")


if __name__ == "__main__":
    main()
