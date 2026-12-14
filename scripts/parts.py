"""Social links, section headings, project cards and the tools marquee."""

import datetime as dt
import math

import scene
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

FADE_IN = ("@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
           ".in{opacity:0;animation:in .9s cubic-bezier(.2,.7,.2,1) forwards}")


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


def pill(theme, icon, label, index=0):
    h, pad, isz = 44, 18, 18
    w = round(pad + isz + 10 + text_width(label, "sans-m", 15) + pad)
    s = Svg(w, h, theme, label)
    t = s.t
    s.css.append(FADE_IN)
    s.add(f'<g class="in" style="animation-delay:{.35 + index * .08:.2f}s">'
          f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["panel"]}" stroke="{t["border"]}"/>'
          + any_icon(s, icon, pad, (h - isz) / 2, isz, t["ink"])
          + s.text(label, pad + isz + 10, h / 2 + 5.2, "sans-m", 15, t["ink"]) + "</g>")
    return s.render()


def heading(theme, title):
    W, H = 1200, 56
    s = Svg(W, H, theme, title)
    t = s.t
    s.css.append(FADE_IN + ".ln{stroke-dasharray:1 1;stroke-dashoffset:1;"
                 "animation:ln 1.6s cubic-bezier(.6,0,.2,1) .25s forwards}@keyframes ln{to{stroke-dashoffset:0}}")
    tw = text_width(title, "sans-m", 27)
    s.add('<g class="in">' + s.text(title, 1, 38, "sans-m", 27, t["ink"]) + "</g>")
    s.add(f'<path class="ln" d="M{f1(tw + 22)} 29.5H{W}" stroke="{t["border"]}" pathLength="1"/>')
    return s.render()


def project_card(theme, repo, index=0):
    W, H, band = 590, 248, 66
    s = Svg(W, H, theme, f"{repo['name']}: {repo['description'] or ''}")
    t = s.t
    s.css.append(FADE_IN)
    s.defs.append(f'<clipPath id="card"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16"/></clipPath>')
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{t["panel"]}"/>')
    s.add(f'<g clip-path="url(#card)">{scene.card_sky(s, theme, W, band, 101 + index * 13)}</g>')
    s.add(f'<path d="M0 {band}.5H{W}" stroke="{t["border"]}"/>')
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{t["border"]}"/>')

    d0 = .2 + index * .1
    s.add(f'<g class="in" style="animation-delay:{d0:.2f}s">' + s.text(repo["name"], 28, band + 44, "sans-m", 25, t["ink"]) + "</g>")
    lines = wrap((repo["description"] or "").strip(), "sans", 17, W - 56)
    if len(lines) > 3:
        lines = lines[:2] + [ellipsize(" ".join(lines[2:]), "sans", 17, W - 56)]
    s.add(f'<g class="in" style="animation-delay:{d0 + .12:.2f}s">'
          + "".join(s.text(ln, 28, band + 76 + i * 25, "sans", 17, t["ink2"]) for i, ln in enumerate(lines)) + "</g>")

    fy = H - 24
    x = 28
    foot = []
    for icon, n in (("star", repo["stargazerCount"]), ("fork", repo["forkCount"])):
        foot.append(stroke_icon(icon, x, fy - 13.5, 17, t["ink3"], 1.5))
        foot.append(s.text(str(n), x + 23, fy, "sans", 15.5, t["ink2"]))
        x += 23 + text_width(str(n), "sans", 15.5) + 22
    lang = (repo["primaryLanguage"] or {}).get("name")
    if lang:
        foot.append(s.text(lang, x + 2, fy, "sans", 15.5, t["ink2"]))
    pushed = dt.date.fromisoformat(repo["pushedAt"][:10]).strftime("Updated %b %Y")
    foot.append(s.text(pushed, W - 28, fy, "sans", 15, t["ink3"], anchor="end"))
    s.add(f'<g class="in" style="animation-delay:{d0 + .24:.2f}s">{"".join(foot)}</g>')
    return s.render()


TOOLS = [
    [("c", "C"), ("cplusplus", "C++"), ("asm", "x86-64 Assembly"), ("python", "Python"), ("go", "Go"),
     ("openjdk", "Java"), ("dart", "Dart"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
     ("gnubash", "Bash"), ("lua", "Lua")],
    [("linux", "Linux"), ("archlinux", "Arch Linux"), ("kalilinux", "Kali Linux"), ("wireshark", "Wireshark"),
     ("burpsuite", "Burp Suite"), ("metasploit", "Metasploit"), ("snort", "Snort"), ("docker", "Docker"),
     ("qemu", "QEMU"), ("git", "Git"), ("gitlab", "GitLab"), ("qt", "Qt"), ("cmake", "CMake")],
]


def tools(theme):
    """Two rows of tool chips gliding in opposite directions, faded at the edges."""
    W, chip_h, gap, isz, row_gap = 1200, 50, 12, 21, 14
    H = 2 * chip_h + row_gap + 4
    s = Svg(W, H, theme, "Tools: " + ", ".join(label for row in TOOLS for _, label in row))
    t = s.t
    s.defs.append('<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".1" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/>'
                  '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>')
    s.add('<g mask="url(#m)">')
    for ri, row in enumerate(TOOLS):
        y = 2 + ri * (chip_h + row_gap)
        chips, x = [], 0.0
        for slug, label in row:
            w = 18 + isz + 10 + text_width(label, "sans-m", 16.5) + 20
            chips.append(f'<rect x="{f1(x + .5)}" y="{y + .5}" width="{f1(w - 1)}" height="{chip_h - 1}" rx="{chip_h / 2 - .5}" '
                         f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
                         + any_icon(s, slug, x + 18, y + (chip_h - isz) / 2, isz, t["ink"])
                         + s.text(label, x + 18 + isz + 10, y + chip_h / 2 + 6, "sans-m", 16.5, t["ink"]))
            x += w + gap
        row_w = x
        frm, to = ("0", f"-{f1(row_w)}px") if ri == 0 else (f"-{f1(row_w)}px", "0")
        s.css.append(f".r{ri}{{animation:m{ri} {row_w / 32:.1f}s linear infinite}}"
                     f"@keyframes m{ri}{{from{{transform:translateX({frm})}}to{{transform:translateX({to})}}}}")
        copies = math.ceil(W / row_w) + 1
        s.add(f'<g class="r{ri}">' + "".join(f'<g transform="translate({f1(c * row_w)} 0)">{"".join(chips)}</g>'
                                             for c in range(copies)) + "</g>")
    s.add("</g>")
    return s.render()
