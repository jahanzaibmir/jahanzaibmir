"""Section headers, social pills, terminal, project cards, upstream card,
toolchain marquee and footer."""

import datetime as dt
import math

from globe import Globe
from svgkit import Svg, ellipsize, f1, text_width, wrap

MONO_W = 0.6  # IBM Plex Mono advance, em

# Stroke icons drawn on the 24×24 simple-icons grid, for marks simple-icons lacks.
STROKE_ICONS = {
    "web": "M12 2.5a9.5 9.5 0 1 0 0 19a9.5 9.5 0 1 0 0-19zM2.5 12h19M12 2.5c-2.6 2.8-3.9 6-3.9 9.5s1.3 6.7 3.9 9.5"
           "c2.6-2.8 3.9-6 3.9-9.5S14.6 5.3 12 2.5z",
    "asm": "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM9 2v3M12 2v3M15 2v3M9 19v3M12 19v3"
           "M15 19v3M2 9h3M2 12h3M2 15h3M19 9h3M19 12h3M19 15h3M9.5 9.5h5v5h-5z",
    "star": "M12 3.2l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.6l-5.3 2.9 1.1-5.9L3.4 9.5l6-.8z",
    "fork": "M6 3.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4zM18 3.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4zM12 16.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4z"
            "M6 7.5v1.5a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V7.5M12 12v4.5",
    "arrow": "M7 17L17 7M9 7h8v8",
}


def stroke_icon(name, x, y, size, color, width=1.6):
    k = size / 24
    return (f'<path d="{STROKE_ICONS[name]}" transform="translate({f1(x)} {f1(y)}) scale({k:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="{width / k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


def any_icon(s, slug, x, y, size, color):
    if slug in STROKE_ICONS:
        return stroke_icon(slug, x, y, size, color)
    if slug == "linkedin":
        r = size * .18
        return (f'<rect x="{f1(x + 1)}" y="{f1(y + 1)}" width="{f1(size - 2)}" height="{f1(size - 2)}" rx="{f1(r)}" fill="{color}"/>'
                + s.text("in", x + size * .2, y + size * .8, "sans-m", size * .72, s.t["panel"], tracking=-.3))
    return s.icon(slug, x, y, size, color)


# ---------------------------------------------------------------- headers

def header(theme, num, kicker, roman, italic, note):
    s = Svg(1200, 132, theme, f"{num} {kicker}: {roman} {italic}")
    t = s.t
    s.css.append(".ln{stroke-dasharray:1 1;stroke-dashoffset:1;animation:d 1.4s cubic-bezier(.6,0,.2,1) .15s forwards}"
                 "@keyframes d{to{stroke-dashoffset:0}}")
    s.add(s.text(f"{num}", 2, 34, "mono-m", 13, t["accent"], tracking=2))
    s.add(f'<path d="M30 29.5h26" stroke="{t["accent"]}"/>')
    s.add(s.text(kicker.upper(), 66, 34, "mono-m", 13, t["ink2"], tracking=2.4))
    s.add(s.text(roman, 0, 98, "serif", 56, t["ink"]))
    x = text_width(roman + " ", "serif", 56)
    s.add(s.text(italic, x, 98, "serif-i", 56, t["ink"]))
    s.add(s.text(note, 1198, 96, "mono", 13, t["ink3"], anchor="end", tracking=.5))
    s.add(f'<path d="M0 124.5H1200" stroke="{t["border"]}"/>')
    s.add(f'<path class="ln" d="M0 124.5H1200" stroke="{t["ink"]}" stroke-opacity=".7" pathLength="1"/>')
    return s.render()


# ---------------------------------------------------------------- socials

def pill(theme, icon, label):
    h, pad, isz = 48, 20, 18
    lw = text_width(label.upper(), "mono-m", 13, 1.4)
    w = round(pad + isz + 11 + lw + 12 + 12 + pad)
    s = Svg(w, h, theme, label)
    t = s.t
    s.add(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["panel"]}" stroke="{t["border"]}"/>')
    s.add(any_icon(s, icon, pad, (h - isz) / 2, isz, t["ink"]))
    s.add(s.text(label.upper(), pad + isz + 11, h / 2 + 4.6, "mono-m", 13, t["ink"], tracking=1.4))
    s.add(stroke_icon("arrow", w - pad - 12, (h - 12) / 2, 12, t["ink3"], 1.5))
    return s.render()


# ---------------------------------------------------------------- terminal

def terminal(theme, upstream_count):
    W, top, lh, fs = 1200, 76, 31, 17
    cw = fs * MONO_W
    x0 = 48
    script = [
        ("cmd", "whoami"),
        ("out", [("Jahanzaib Ashraf Mir", "ink", "mono-m"), (" — cybersecurity engineer & researcher, hacker, developer.", "ink2", "mono")]),
        ("gap",),
        ("cmd", "cat focus.txt"),
        ("out", [("offensive / defensive ", "ink", "mono-m"), ("  vulnerability research · malware analysis · honeypots", "ink2", "mono")]),
        ("out", [("computer networking   ", "ink", "mono-m"), ("  packet dissection · protocol analysis · intrusion detection", "ink2", "mono")]),
        ("out", [("low-level systems     ", "ink", "mono-m"), ("  C · x86-64 assembly · a 64-bit kernel from scratch", "ink2", "mono")]),
        ("gap",),
        ("cmd", "git -C ~/src/wireshark log --author=jahanzaib --oneline | wc -l"),
        ("out", [(f"{upstream_count}", "accent", "mono-m"), ("  # commits merged into Wireshark master", "ink3", "mono")]),
        ("gap",),
        ("cmd", "cat motto.txt"),
        ("out", [("“Break things responsibly. Then write the patch.”", "ink", "mono")]),
        ("gap",),
        ("prompt",),
    ]
    rows = sum(1 for e in script)
    H = top + 26 + rows * lh + 22
    s = Svg(W, H, theme, "Terminal: whoami, focus areas and upstream work")
    t = s.t
    T = 24.0  # loop length (s)

    s.css.append(f".cur{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}")
    s.add(s.panel(rx=16))
    s.add(f'<path d="M1 52.5H{W - 1}" stroke="{t["border"]}"/>')
    for i in range(3):
        s.add(f'<circle cx="{30 + i * 20}" cy="26.5" r="5.5" fill="none" stroke="{t["ink3"]}" stroke-opacity=".8"/>')
    s.add(s.text("jahanzaib@arch: ~", W / 2, 31, "mono", 12.5, t["ink3"], anchor="middle", tracking=.4))
    s.add(s.text("zsh", W - 32, 31, "mono", 12.5, t["ink3"], anchor="end"))

    # Build the timeline: (time, x, y) cursor events and per-row reveal specs.
    clock = 0.6
    cursor = []
    body = []
    clips = []
    y = top + 26
    prompt_w = 4 * cw

    def disc(name, times, vals):
        kt = ";".join(f"{min(tm / T, 1):.4f}" for tm in times)
        return (f'<animate attributeName="{name}" dur="{T:g}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="{kt}" values="{";".join(vals)}"/>')

    def prompt(y, at):
        return (f'<g opacity="0">{disc("opacity", [0, at], ["0", "1"])}'
                + s.text("→", x0, y, "mono-m", fs, t["accent"]) + s.text("~", x0 + 2 * cw, y, "mono", fs, t["ink3"]) + "</g>")

    for ri, e in enumerate(script):
        kind = e[0]
        if kind == "cmd":
            body.append(prompt(y, clock))
            cursor.append((clock, x0 + prompt_w, y))
            clock += 0.35
            n = len(e[1])
            times = [0, clock] + [clock + (i + 1) * 0.045 for i in range(n)]
            widths = ["0", "0"] + [f1((i + 1) * cw) for i in range(n)]
            for i in range(n):
                cursor.append((clock + (i + 1) * 0.045, x0 + prompt_w + (i + 1) * cw, y))
            clips.append(f'<clipPath id="r{ri}"><rect x="{x0 + prompt_w}" y="{y - fs}" height="{fs + 8}" width="0">'
                         f'{disc("width", times, widths)}</rect></clipPath>')
            body.append(f'<g clip-path="url(#r{ri})">' + s.text(e[1], x0 + prompt_w, y, "mono-m", fs, t["ink"]) + "</g>")
            clock = times[-1] + 0.45
        elif kind == "out":
            x = x0 + prompt_w
            parts = []
            for txt, col, font in e[1]:
                parts.append(s.text(txt, x, y, font, fs, t[col]))
                x += len(txt) * cw
            body.append(f'<g opacity="0">{disc("opacity", [0, clock], ["0", "1"])}{"".join(parts)}</g>')
            clock += 0.11
        elif kind == "gap":
            clock += 0.5
        elif kind == "prompt":
            body.append(prompt(y, clock))
            cursor.append((clock, x0 + prompt_w, y))
        y += lh

    s.defs.extend(clips)
    fade = (f'<animate attributeName="opacity" dur="{T:g}s" repeatCount="indefinite" '
            f'values="1;1;0;0" keyTimes="0;{(T - 1.1) / T:.4f};{(T - .5) / T:.4f};1"/>')
    s.add(f"<g>{fade}{''.join(body)}")
    times = [0] + [c[0] for c in cursor]
    xs = [f1(x0 + prompt_w)] + [f1(c[1]) for c in cursor]
    ys = [f1(top + 26 - fs + 3)] + [f1(c[2] - fs + 3) for c in cursor]
    s.add(f'<rect class="cur" x="{xs[0]}" y="{ys[0]}" width="{f1(cw)}" height="{fs + 3}" fill="{t["ink"]}" fill-opacity=".8">'
          f'{disc("x", times, xs)}{disc("y", times, ys)}</rect></g>')
    return s.render()


# ---------------------------------------------------------------- cube

def cube_frames(cx, cy, size, steps=12, tilt=28):
    """A wireframe cube spinning about its vertical axis; 90° is a full cycle."""
    pts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8)
             if sum(p != q for p, q in zip(pts[a], pts[b])) == 1]
    tl = math.radians(tilt)
    frames = []
    for i in range(steps + 1):
        a = math.radians(90 * i / steps + 15)
        proj = []
        for x, y, z in pts:
            x2, z2 = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
            y3 = y * math.cos(tl) - z2 * math.sin(tl)
            proj.append((cx + size * .55 * x2, cy - size * .55 * y3))
        frames.append("".join(f"M{f1(proj[a][0])} {f1(proj[a][1])}L{f1(proj[b][0])} {f1(proj[b][1])}" for a, b in edges))
    return frames


# ---------------------------------------------------------------- projects

def project_card(theme, idx, repo):
    W, H = 590, 236
    s = Svg(W, H, theme, f"{repo['name']}: {repo['description'] or ''}")
    t = s.t
    s.add(s.panel(rx=14))
    lang = repo["primaryLanguage"] or {"name": "—", "color": t["ink3"]}
    s.add(s.text(f"{idx:02d}", 32, 44, "mono-m", 12.5, t["accent"], tracking=1.5))
    s.add(f'<path d="M58 39.5h16" stroke="{t["faint"]}"/>')
    s.add(s.text(lang["name"].upper(), 82, 44, "mono", 12.5, t["ink3"], tracking=1.5))

    frames = cube_frames(W - 46, 40, 20)
    s.add(f'<path d="{frames[0]}" fill="none" stroke="{t["ink2"]}" stroke-width="1" stroke-linecap="round">'
          f'<animate attributeName="d" dur="4s" begin="-{idx * .7:.1f}s" repeatCount="indefinite" values="{";".join(frames)}"/></path>')

    s.add(s.text(repo["name"], 30, 100, "serif", 40, t["ink"]))
    nx = 30 + text_width(repo["name"], "serif", 40) + 10
    s.add(stroke_icon("arrow", nx, 76, 17, t["ink3"], 1.6))

    desc = (repo["description"] or "").strip()
    lines = wrap(desc, "sans", 15.5, W - 64)
    if len(lines) > 3:
        lines = lines[:3]
        lines[2] = ellipsize(lines[2] + " …", "sans", 15.5, W - 64)
    for i, ln in enumerate(lines):
        s.add(s.text(ln, 32, 132 + i * 23, "sans", 15.5, t["ink2"]))

    s.add(f'<path d="M32 {H - 47.5}H{W - 32}" stroke="{t["border"]}"/>')
    fy = H - 22
    x = 32
    s.add(stroke_icon("star", x, fy - 12, 15, t["ink2"], 1.5))
    s.add(s.text(str(repo["stargazerCount"]), x + 21, fy, "mono-m", 13, t["ink"]))
    x += 21 + text_width(str(repo["stargazerCount"]), "mono-m", 13) + 22
    s.add(stroke_icon("fork", x, fy - 12, 15, t["ink2"], 1.5))
    s.add(s.text(str(repo["forkCount"]), x + 21, fy, "mono-m", 13, t["ink"]))
    x += 21 + text_width(str(repo["forkCount"]), "mono-m", 13) + 24
    s.add(f'<circle cx="{x + 5}" cy="{fy - 4.5}" r="5" fill="{lang["color"] or t["ink3"]}"/>')
    s.add(s.text(lang["name"], x + 17, fy, "mono", 13, t["ink2"]))
    pushed = dt.date.fromisoformat(repo["pushedAt"][:10]).strftime("%b %Y").upper()
    s.add(s.text(f"PUSHED {pushed}", W - 32, fy, "mono", 12, t["ink3"], anchor="end", tracking=1))
    return s.render()


# ---------------------------------------------------------------- upstream

def upstream(theme, mrs, total_commits):
    W = 1200
    shown = mrs[:7]
    row_h = 46
    list_top = 112
    H = list_top + len(shown) * row_h + 70
    s = Svg(W, H, theme, f"Wireshark: {len(mrs)} merge requests merged upstream")
    t = s.t
    s.css.append(".rw{opacity:0;animation:in .7s cubic-bezier(.2,.7,.2,1) forwards}"
                 "@keyframes in{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}"
                 ".pl{transform-box:fill-box;transform-origin:center;animation:pl 2.4s ease-out infinite}"
                 "@keyframes pl{from{transform:scale(1);opacity:.8}to{transform:scale(3.2);opacity:0}}")
    s.add(s.panel(rx=16))

    # Left column.
    s.add(s.icon("wireshark", 48, 46, 30, t["ink"]))
    s.add(s.text("Wireshark", 90, 72, "serif", 40, t["ink"]))
    s.add(s.text("UPSTREAM CONTRIBUTOR", 50, 112, "mono-m", 12, t["accent"], tracking=2))
    s.add(s.text(str(total_commits), 44, 250, "serif", 150, t["ink"]))
    nx = 44 + text_width(str(total_commits), "serif", 150) + 14
    s.add(s.text("commits", nx, 196, "serif-i", 28, t["ink2"]))
    s.add(s.text("in master", nx, 228, "serif-i", 28, t["ink2"]))
    for i, ln in enumerate(["The world’s most widely used network", "protocol analyzer. Dissector fixes, dead-code",
                            "removal and static-analysis tooling."]):
        s.add(s.text(ln, 50, 300 + i * 23, "sans", 15, t["ink2"]))
    # Where the work landed: dissectors vs. tooling (tools/, asn2wrs).
    tooling = sum(1 for m in mrs if m["title"].startswith(("tools/", "asn2wrs")))
    areas = [("DISSECTORS", len(mrs) - tooling, t["ink"]), ("TOOLING", tooling, t["accent"])]
    bx, by, bw = 50, 392, 400
    x = bx
    for label, n, col in areas:
        w = bw * n / max(len(mrs), 1)
        if w:
            s.add(f'<rect x="{f1(x)}" y="{by}" width="{f1(max(w - 3, 0))}" height="6" rx="3" fill="{col}"/>')
        x += w
    x = bx
    for label, n, col in areas:
        s.add(f'<rect x="{x}" y="{by + 22}" width="9" height="9" rx="2" fill="{col}"/>')
        s.add(s.text(label, x + 16, by + 31, "mono-m", 11.5, t["ink2"], tracking=1.4))
        lw = text_width(label, "mono-m", 11.5, 1.4)
        s.add(s.text(str(n), x + 16 + lw + 8, by + 31, "mono-m", 11.5, t["ink"]))
        x += 16 + lw + 8 + 30 + 10
    first = min(m["merged"] for m in mrs)
    s.add(s.text(f"SINCE {dt.date.fromisoformat(first).strftime('%b %Y').upper()}  ·  GITLAB.COM/WIRESHARK",
                 50, H - 36, "mono", 11.5, t["ink3"], tracking=1.2))

    # Right column: git-log style list.
    lx = 520
    s.add(f'<path d="M{lx - 18}.5 40V{H - 40}" stroke="{t["border"]}"/>')
    s.add(s.text("MERGED", lx + 36, 72, "mono-m", 12, t["ink3"], tracking=2))
    s.add(s.text("WHEN", W - 48, 72, "mono-m", 12, t["ink3"], tracking=2, anchor="end"))
    gx = lx + 8
    y0 = list_top + row_h / 2
    s.add(f'<path d="M{gx}.5 {y0 - 6}V{y0 + (len(shown) - 1) * row_h}" stroke="{t["faint"]}" stroke-width="1.5"/>')
    for i, m in enumerate(shown):
        y = list_top + i * row_h
        cy = y + row_h / 2
        dot_col = t["accent"] if i == 0 else t["ink"]
        pulse = (f'<circle class="pl" cx="{gx + .5}" cy="{cy}" r="4.5" fill="none" stroke="{t["accent"]}"/>') if i == 0 else ""
        title = ellipsize(m["title"], "sans", 15.5, W - 48 - 110 - (lx + 100))
        when = dt.date.fromisoformat(m["merged"]).strftime("%d %b %Y").upper()
        s.add(f'<g class="rw" style="animation-delay:{.25 + i * .12:.2f}s">'
              f'{pulse}<circle cx="{gx + .5}" cy="{cy}" r="4.5" fill="{t["panel"]}" stroke="{dot_col}" stroke-width="1.8"/>'
              + s.text(f"!{m['iid']}", lx + 36, cy + 5, "mono-m", 13.5, t["accent"] if i == 0 else t["ink2"])
              + s.text(title, lx + 100, cy + 5.5, "sans", 15.5, t["ink"])
              + s.text(when, W - 48, cy + 5, "mono", 12.5, t["ink3"], anchor="end", tracking=.6)
              + (f'<path d="M{lx + 36} {y + row_h}.5H{W - 48}" stroke="{t["border"]}" stroke-opacity=".7"/>' if i < len(shown) - 1 else "")
              + "</g>")
    more = len(mrs) - len(shown)
    if more > 0:
        s.add(s.text(f"+ {more} more merged", lx + 36, H - 36, "mono", 12.5, t["ink3"], tracking=.6))
    return s.render()


# ---------------------------------------------------------------- toolchain

TOOLS = [
    [("c", "C"), ("cplusplus", "C++"), ("asm", "x86-64 ASM"), ("python", "Python"), ("go", "Go"),
     ("openjdk", "Java"), ("dart", "Dart"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
     ("gnubash", "Bash"), ("lua", "Lua")],
    [("linux", "Linux"), ("archlinux", "Arch Linux"), ("kalilinux", "Kali"), ("wireshark", "Wireshark"),
     ("burpsuite", "Burp Suite"), ("metasploit", "Metasploit"), ("snort", "Snort"), ("docker", "Docker"),
     ("qemu", "QEMU"), ("git", "Git"), ("gitlab", "GitLab"), ("qt", "Qt"), ("cmake", "CMake")],
]


def toolchain(theme):
    W, H = 1200, 196
    s = Svg(W, H, theme, "Toolchain: " + ", ".join(lbl for row in TOOLS for _, lbl in row))
    t = s.t
    chip_h, gap, isz = 56, 12, 22
    s.defs.append('<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".09" stop-color="#fff"/><stop offset=".91" stop-color="#fff"/>'
                  '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>')
    css = []
    s.add('<g mask="url(#m)">')
    for ri, row in enumerate(TOOLS):
        y = 20 + ri * (chip_h + 24)
        chips, x = [], 0.0
        for slug, label in row:
            lw = text_width(label.upper(), "mono-m", 13, 1.2)
            w = 18 + isz + 12 + lw + 20
            chips.append(f'<rect x="{f1(x + .5)}" y="{y + .5}" width="{f1(w - 1)}" height="{chip_h - 1}" rx="12" '
                         f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
                         + any_icon(s, slug, x + 18, y + (chip_h - isz) / 2, isz, t["ink"])
                         + s.text(label.upper(), x + 18 + isz + 12, y + chip_h / 2 + 4.6, "mono-m", 13, t["ink"], tracking=1.2))
            x += w + gap
        row_w = x
        dur = row_w / 34
        direction = ("0", f"-{f1(row_w)}px") if ri == 0 else (f"-{f1(row_w)}px", "0")
        css.append(f".r{ri}{{animation:m{ri} {dur:.1f}s linear infinite}}"
                   f"@keyframes m{ri}{{from{{transform:translateX({direction[0]})}}to{{transform:translateX({direction[1]})}}}}")
        copies = math.ceil(W / row_w) + 1
        s.add(f'<g class="r{ri}">' + "".join(f'<g transform="translate({f1(c * row_w)} 0)">{"".join(chips)}</g>'
                                             for c in range(copies)) + "</g>")
    s.add("</g>")
    s.css.extend(css)
    return s.render()


# ---------------------------------------------------------------- footer

def footer(theme):
    W, H = 1200, 220
    s = Svg(W, H, theme, "Thanks for stopping by")
    t = s.t
    g = Globe(W / 2, 64, 34, tilt=20, period=24)
    back, front = g.wireframe([-45, 0, 45], spacing=30, steps=8, k=9)
    s.add(f'<path d="M0 64.5H{W / 2 - 60}M{W / 2 + 60} 64.5H{W}" stroke="{t["border"]}"/>')
    s.add(f'<g fill="none" stroke="{t["ink"]}" stroke-opacity=".14">{back}</g>')
    s.add(f'<circle cx="{W / 2}" cy="64" r="34" fill="none" stroke="{t["ink"]}" stroke-opacity=".6"/>')
    s.add(f'<g fill="none" stroke="{t["ink"]}" stroke-opacity=".45">{front}</g>')
    s.add(f'<circle cx="{W / 2}" cy="64" r="3" fill="{t["accent"]}"/>')
    s.add(s.text("Thanks for stopping by.", W / 2, 152, "serif-i", 34, t["ink"], anchor="middle"))
    s.add(s.text("BREAK THINGS RESPONSIBLY  ·  REPORT THEM PROPERLY  ·  PATCH THEM UPSTREAM",
                 W / 2, 192, "mono", 12, t["ink3"], anchor="middle", tracking=1.8))
    return s.render()
