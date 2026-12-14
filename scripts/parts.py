"""Social links, project cards, the Wireshark card and the tools grid."""

import datetime as dt

from svgkit import Svg, ellipsize, f1, text_width, wrap

# Stroke icons on the 24×24 simple-icons grid, for marks simple-icons lacks.
STROKE_ICONS = {
    "web": "M12 2.5a9.5 9.5 0 1 0 0 19a9.5 9.5 0 1 0 0-19zM2.5 12h19M12 2.5c-2.6 2.8-3.9 6-3.9 9.5s1.3 6.7 3.9 9.5"
           "c2.6-2.8 3.9-6 3.9-9.5S14.6 5.3 12 2.5z",
    "asm": "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM9 2v3M12 2v3M15 2v3M9 19v3M12 19v3"
           "M15 19v3M2 9h3M2 12h3M2 15h3M19 9h3M19 12h3M19 15h3M9.5 9.5h5v5h-5z",
    "star": "M12 3.2l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.6l-5.3 2.9 1.1-5.9L3.4 9.5l6-.8z",
    "fork": "M6 3.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4zM18 3.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4zM12 16.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4z"
            "M6 7.5v1.5a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V7.5M12 12v4.5",
}


def stroke_icon(name, x, y, size, color, width=1.6):
    k = size / 24
    return (f'<path d="{STROKE_ICONS[name]}" transform="translate({f1(x)} {f1(y)}) scale({k:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="{width / k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


def any_icon(s, slug, x, y, size, color):
    if slug in STROKE_ICONS:
        return stroke_icon(slug, x, y, size, color)
    if slug == "linkedin":
        return (f'<rect x="{f1(x + 1)}" y="{f1(y + 1)}" width="{f1(size - 2)}" height="{f1(size - 2)}" '
                f'rx="{f1(size * .18)}" fill="{color}"/>'
                + s.text("in", x + size * .2, y + size * .8, "sans-m", size * .72, s.t["panel"], tracking=-.3))
    return s.icon(slug, x, y, size, color)


def pill(theme, icon, label):
    h, pad, isz = 44, 18, 18
    w = round(pad + isz + 10 + text_width(label, "sans-m", 15) + pad)
    s = Svg(w, h, theme, label)
    t = s.t
    s.add(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["panel"]}" stroke="{t["border"]}"/>')
    s.add(any_icon(s, icon, pad, (h - isz) / 2, isz, t["ink"]))
    s.add(s.text(label, pad + isz + 10, h / 2 + 5.2, "sans-m", 15, t["ink"]))
    return s.render()


def project_card(theme, repo):
    W, H = 590, 212
    s = Svg(W, H, theme, f"{repo['name']}: {repo['description'] or ''}")
    t = s.t
    s.add(s.panel(rx=14))
    s.add(s.text(repo["name"], 28, 54, "sans-m", 25, t["ink"]))

    lines = wrap((repo["description"] or "").strip(), "sans", 17, W - 56)
    if len(lines) > 3:
        lines = lines[:2] + [ellipsize(" ".join(lines[2:]), "sans", 17, W - 56)]
    for i, ln in enumerate(lines):
        s.add(s.text(ln, 28, 92 + i * 25, "sans", 17, t["ink2"]))

    fy = H - 26
    x = 28
    for icon, n in (("star", repo["stargazerCount"]), ("fork", repo["forkCount"])):
        s.add(stroke_icon(icon, x, fy - 13.5, 17, t["ink3"], 1.5))
        s.add(s.text(str(n), x + 23, fy, "sans", 15.5, t["ink2"]))
        x += 23 + text_width(str(n), "sans", 15.5) + 22
    lang = (repo["primaryLanguage"] or {}).get("name")
    if lang:
        s.add(s.text(lang, x + 2, fy, "sans", 15.5, t["ink2"]))
    pushed = dt.date.fromisoformat(repo["pushedAt"][:10]).strftime("Updated %b %Y")
    s.add(s.text(pushed, W - 28, fy, "sans", 15, t["ink3"], anchor="end"))
    return s.render()


def upstream(theme, mrs, total_commits):
    W = 1200
    shown = mrs[:7]
    row_h, top = 50, 104
    H = top + len(shown) * row_h + (56 if len(mrs) > len(shown) else 30)
    s = Svg(W, H, theme, f"Wireshark: {total_commits} commits merged upstream")
    t = s.t
    s.add(s.panel(rx=16))
    s.add(s.icon("wireshark", 34, 33, 27, t["ink"]))
    s.add(s.text("Wireshark", 72, 56, "sans-m", 25, t["ink"]))
    s.add(s.text(f"{total_commits} commits merged into master", W - 34, 55, "sans", 17, t["ink2"], anchor="end"))
    s.add(f'<path d="M34 {top - 14}.5H{W - 34}" stroke="{t["border"]}"/>')
    for i, m in enumerate(shown):
        y = top + i * row_h
        base = y + row_h / 2 + 6
        s.add(s.text(f"!{m['iid']}", 34, base, "sans-m", 16, t["ink3"]))
        s.add(s.text(ellipsize(m["title"], "sans", 17.5, W - 34 - 126 - 140), 126, base, "sans", 17.5, t["ink"]))
        when = dt.date.fromisoformat(m["merged"]).strftime("%-d %b %Y")
        s.add(s.text(when, W - 34, base, "sans", 16, t["ink3"], anchor="end"))
        if i < len(shown) - 1:
            s.add(f'<path d="M34 {y + row_h}.5H{W - 34}" stroke="{t["border"]}" stroke-opacity=".7"/>')
    if len(mrs) > len(shown):
        s.add(s.text(f"and {len(mrs) - len(shown)} more", 126, H - 28, "sans", 16, t["ink3"]))
    return s.render()


TOOLS = [
    ("c", "C"), ("cplusplus", "C++"), ("asm", "x86-64 Assembly"), ("python", "Python"), ("go", "Go"),
    ("openjdk", "Java"), ("dart", "Dart"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
    ("gnubash", "Bash"), ("lua", "Lua"), ("linux", "Linux"), ("archlinux", "Arch Linux"),
    ("kalilinux", "Kali Linux"), ("wireshark", "Wireshark"), ("burpsuite", "Burp Suite"),
    ("metasploit", "Metasploit"), ("snort", "Snort"), ("docker", "Docker"), ("qemu", "QEMU"),
    ("git", "Git"), ("gitlab", "GitLab"), ("qt", "Qt"), ("cmake", "CMake"),
]


def tools(theme):
    W, chip_h, gap, isz = 1200, 50, 10, 21
    chips = []
    for slug, label in TOOLS:
        chips.append((slug, label, 18 + isz + 10 + text_width(label, "sans-m", 16.5) + 18))
    rows, cur, cur_w = [], [], 0.0
    for c in chips:
        if cur and cur_w + gap + c[2] > W:
            rows.append(cur)
            cur, cur_w = [], 0.0
        cur_w += (gap if cur else 0) + c[2]
        cur.append(c)
    rows.append(cur)
    H = len(rows) * chip_h + (len(rows) - 1) * gap + 2
    s = Svg(W, H, theme, "Tools: " + ", ".join(label for _, label in TOOLS))
    t = s.t
    for ri, row in enumerate(rows):
        row_w = sum(c[2] for c in row) + gap * (len(row) - 1)
        x = (W - row_w) / 2
        y = 1 + ri * (chip_h + gap)
        for slug, label, w in row:
            s.add(f'<rect x="{f1(x + .5)}" y="{f1(y + .5)}" width="{f1(w - 1)}" height="{chip_h - 1}" rx="12" '
                  f'fill="{t["panel"]}" stroke="{t["border"]}"/>')
            s.add(any_icon(s, slug, x + 18, y + (chip_h - isz) / 2, isz, t["ink"]))
            s.add(s.text(label, x + 18 + isz + 10, y + chip_h / 2 + 6, "sans-m", 16.5, t["ink"]))
            x += w + gap
    return s.render()
