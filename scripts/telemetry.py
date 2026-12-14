"""Stats panel: count-up numbers, a 3D contribution skyline, language split."""

import datetime as dt
import math

from svgkit import Svg, ease_out, f1, text_width

NOT_CODE = {"HTML", "CSS", "SCSS", "Makefile", "Batchfile", "Dockerfile", "NSIS", "Linker Script", "CMake"}

YAW, ELEV = math.radians(15), math.radians(50)
CELL, FOOT = 19.4, 0.76
MAX_H = 112


def shade(hex_color, k):
    """Scale a #rrggbb colour toward black by factor k."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{max(0, min(255, round(c * k))):02x}" for c in (r, g, b))


def fmt(n):
    return f"{n:,}"


def count_up(s, value, x, y, size, delay, color, frames=16, dur=1.5):
    """Number that ticks up from zero on load (discrete SMIL frames)."""
    out = []
    steps = [round(value * ease_out((i + 1) / frames)) for i in range(frames)]
    times = [delay + dur * i / frames for i in range(frames)]
    for i, (v, tm) in enumerate(zip(steps, times)):
        last = i == frames - 1
        anim = (f'<set attributeName="opacity" to="1" begin="{tm:.2f}s" fill="freeze"/>' if last else
                f'<set attributeName="opacity" to="1" begin="{tm:.2f}s" dur="{dur / frames:.3f}s"/>')
        out.append(f'<g opacity="0">{anim}{s.text(fmt(v), x, y, "serif", size, color)}</g>')
    return "".join(out)


def build(theme, gh, upstream_commits):
    W = 1200
    t_name = theme
    light = theme == "light"

    # ---------------- 3D calendar geometry ----------------
    days = []
    for w in gh["weeks"]:
        for d in w:
            date = dt.date.fromisoformat(d["date"])
            days.append((date, d["count"]))
    first_sunday = days[0][0] - dt.timedelta(days=days[0][0].isoweekday() % 7)
    peak = max(c for _, c in days) or 1

    ca, sa = math.cos(YAW), math.sin(YAW)
    se, ce = math.sin(ELEV), math.cos(ELEV)

    def iso(X, Y, Z):
        return ((X * ca - Y * sa) * CELL, (X * sa + Y * ca) * CELL * se - Z * ce)

    n_weeks = (days[-1][0] - first_sunday).days // 7 + 1
    corners = [iso(X, Y, 0) for X in (0, n_weeks) for Y in (0, 7)]
    min_x = min(c[0] for c in corners)
    max_x = max(c[0] for c in corners)
    max_y = max(c[1] for c in corners)
    min_y = min(c[1] for c in corners) - MAX_H * ce
    cal_w = max_x - min_x
    cal_top = 214
    ox = (W - cal_w) / 2 - min_x + 18
    oy = cal_top - min_y
    cal_bottom = oy + max_y

    lang_y = cal_bottom + 84
    H = round(lang_y + 132)
    s = Svg(W, H, t_name, f"GitHub telemetry: {fmt(gh['year_total'])} contributions in the last year")
    t = s.t

    if light:
        tops = [t["grid"], "#D6D5CF", "#A6A59F", "#5B5A56", t["accent"]]
    else:
        tops = [t["grid"], "#38383B", "#5E5E61", "#9B9B97", t["accent"]]

    # Levels by quantile of active days, like GitHub's own calendar; the
    # accent is reserved for the busiest ~8%.
    active = sorted(c for _, c in days if c)
    q = lambda p: active[min(len(active) - 1, int(p * len(active)))] if active else 0
    cuts = (q(.35), q(.70), q(.92))

    def level(c):
        if c == 0:
            return 0
        return 1 + sum(c > k for k in cuts)

    def height(c):
        return 0 if c == 0 else 7 + (MAX_H - 7) * math.sqrt(c / peak)

    css = [".b{transform-box:fill-box;transform-origin:50% 100%;animation:rise 1s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes rise{from{transform:scaleY(0)}}"
           ".fd{opacity:0;animation:fd .8s ease forwards}@keyframes fd{to{opacity:1}}"
           ".pl{transform-box:fill-box;transform-origin:center;animation:pl 2.2s ease-out infinite}"
           "@keyframes pl{from{transform:scale(.6);opacity:.9}to{transform:scale(2.4);opacity:0}}"
           ".lb{animation:grow 1.6s cubic-bezier(.3,.7,.2,1) .6s both}@keyframes grow{from{transform:scaleX(0)}}"]
    for wk in range(n_weeks):
        css.append(f".w{wk}{{animation-delay:{.35 + wk * .022:.3f}s}}")
    s.css.extend(css)

    def P(X, Y, Z):
        x, y = iso(X, Y, Z)
        return ox + x, oy + y

    def face(pts, fill):
        return f'<path d="M{"L".join(f"{f1(x)} {f1(y)}" for x, y in pts)}Z" fill="{fill}"/>'

    flat, bars = [], []
    by_pos = {}
    for date, c in days:
        X = (date - first_sunday).days // 7
        Y = date.isoweekday() % 7
        by_pos[(X, Y)] = (date, c)
    pad = (1 - FOOT) / 2
    today_marker = ""
    for Y in range(7):
        for X in range(n_weeks):
            if (X, Y) not in by_pos:
                continue
            date, c = by_pos[(X, Y)]
            x0, y0, x1, y1 = X + pad, Y + pad, X + 1 - pad, Y + 1 - pad
            if c == 0:
                flat.append("M" + "L".join(f"{f1(a)} {f1(b)}" for a, b in
                                           (P(x0, y0, 0), P(x1, y0, 0), P(x1, y1, 0), P(x0, y1, 0))) + "Z")
            else:
                h = height(c)
                top = tops[level(c)]
                side_r = shade(top, .74 if light else .62)
                side_f = shade(top, .86 if light else .78)
                bars.append(
                    f'<g class="b w{X}">'
                    + face([P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, h), P(x1, y0, h)], side_r)
                    + face([P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, h), P(x0, y1, h)], side_f)
                    + face([P(x0, y0, h), P(x1, y0, h), P(x1, y1, h), P(x0, y1, h)], top)
                    + "</g>")
            if date == days[-1][0]:
                cx, cy = P(X + .5, Y + .5, height(c))
                today_marker = (f'<circle class="pl" cx="{f1(cx)}" cy="{f1(cy)}" r="6" fill="none" stroke="{t["accent"]}" stroke-width="1.4"/>'
                                f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="3" fill="{t["accent"]}"/>')

    s.add(s.panel(rx=16))

    # ---------------- stat tiles ----------------
    first_day = min(d for d, _ in days)
    best_date, best = max(((d, c) for d, c in days), key=lambda dc: dc[1])
    stats = [
        ("CONTRIBUTIONS", gh["year_total"], "in the last 12 months"),
        ("ALL-TIME", gh["lifetime"]["total"], "since joining GitHub"),
        ("LONGEST STREAK", gh["streak"]["longest"], "days in a row"),
        ("BEST DAY", best, best_date.strftime("contributions, %d %b").replace(" 0", " ")),
        ("STARS EARNED", gh["stars"], f"across {gh['repo_count']} public repos"),
        ("UPSTREAM", upstream_commits, "commits in Wireshark"),
    ]
    tile_w = (W - 96) / len(stats)
    for i, (label, value, sub) in enumerate(stats):
        x = 48 + i * tile_w
        if i:
            s.add(f'<path d="M{f1(x - 0.5)} 52V150" stroke="{t["border"]}"/>')
        tx = x + (22 if i else 4)
        s.add(s.text(label, tx, 66, "mono-m", 11.5, t["ink3"], tracking=1.6))
        s.add(count_up(s, value, tx - 2, 124, 54, .2 + i * .12, t["accent"] if label == "UPSTREAM" else t["ink"]))
        s.add(s.text(sub, tx, 150, "sans", 13.5, t["ink3"]))
    s.add(f'<path d="M48 186.5H{W - 48}" stroke="{t["border"]}"/>')

    # ---------------- skyline ----------------
    s.add(f'<path d="{"".join(flat)}" fill="{tops[0]}"/>')
    s.add("".join(bars))
    s.add(today_marker)

    # Weekday labels on the left edge, month labels along the front edge.
    for Y, name in ((1, "MON"), (3, "WED"), (5, "FRI")):
        x, y = P(-.4, Y + .5, 0)
        s.add(s.text(name, x - 6, y + 4, "mono", 10.5, t["ink3"], anchor="end", tracking=1))
    seen = set()
    for X in range(n_weeks):
        d = first_sunday + dt.timedelta(days=7 * X)
        key = (d.year, d.month)
        if d.day <= 7 and key not in seen and X > 0:
            seen.add(key)
            x, y = P(X + .2, 7.35, 0)
            s.add(s.text(d.strftime("%b").upper(), x - 4, y + 14, "mono", 10.5, t["ink3"], tracking=1))

    # Legend.
    lx = W - 48
    s.add(s.text("MORE", lx, 222, "mono", 10.5, t["ink3"], anchor="end", tracking=1))
    lx -= text_width("MORE", "mono", 10.5, 1) + 10
    for col in reversed(tops):
        lx -= 12
        s.add(f'<rect x="{f1(lx)}" y="213" width="11" height="11" rx="2" fill="{col}"/>')
        lx -= 4
    s.add(s.text("LESS", lx - 6, 222, "mono", 10.5, t["ink3"], anchor="end", tracking=1))
    s.add(s.text("Fig. 2 — a year of commits, rendered as a skyline", 48, 222, "serif-i", 16, t["ink3"]))

    # ---------------- languages ----------------
    langs = [l for l in gh["languages"] if l["name"] not in NOT_CODE]
    total = sum(l["size"] for l in langs) or 1
    top6 = langs[:6]
    rest = sum(l["size"] for l in langs[6:])
    segs = [(l["name"], l["size"] / total) for l in top6] + ([("Other", rest / total)] if rest else [])
    ink, acc = t["ink"], t["accent"]
    s.defs.append(
        f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="6" height="6" fill="{t["panel"]}"/><path d="M0 0V6" stroke="{ink}" stroke-width="2.2"/></pattern>'
        f'<pattern id="dotp" width="5" height="5" patternUnits="userSpaceOnUse">'
        f'<rect width="5" height="5" fill="{t["panel"]}"/><circle cx="2.5" cy="2.5" r="1.2" fill="{ink}"/></pattern>'
        f'<pattern id="hatch2" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        f'<rect width="5" height="5" fill="{t["panel"]}"/><path d="M0 0V5" stroke="{t["ink3"]}" stroke-width="1.2"/></pattern>'
        f'<clipPath id="barclip"><rect x="48" y="{f1(lang_y)}" width="{W - 96}" height="14" rx="7"/></clipPath>')
    fills = [ink, acc, "url(#hatch)", t["ink3"], "url(#dotp)", t["faint"], "url(#hatch2)"]

    s.add(f'<path d="M48 {f1(lang_y - 40)}.5H{W - 48}" stroke="{t["border"]}"/>')
    s.add(s.text("LANGUAGES", 48, lang_y - 14, "mono-m", 11.5, t["ink3"], tracking=1.6))
    s.add(s.text("share of code across public repos, forks excluded", W - 48, lang_y - 14, "sans", 13.5, t["ink3"], anchor="end"))
    x = 48.0
    seg_markup = []
    for (name, frac), fill in zip(segs, fills):
        w = (W - 96) * frac
        seg_markup.append(f'<rect x="{f1(x)}" y="{f1(lang_y)}" width="{f1(w + .6)}" height="14" fill="{fill}"/>')
        x += w
    s.add(f'<g clip-path="url(#barclip)"><g class="lb" style="transform-origin:48px 0">{"".join(seg_markup)}</g></g>')
    s.add(f'<rect x="48.5" y="{f1(lang_y + .5)}" width="{W - 97}" height="13" rx="6.5" fill="none" stroke="{t["border"]}"/>')

    lx = 48.0
    ly = lang_y + 48
    for (name, frac), fill in zip(segs, fills):
        label = f"{name}"
        pct = f"{frac * 100:.1f}%"
        s.add(f'<rect x="{f1(lx)}" y="{f1(ly - 10)}" width="11" height="11" rx="2" fill="{fill}" stroke="{t["border"]}"/>')
        s.add(s.text(label, lx + 19, ly, "sans-m", 14, t["ink"]))
        lw = text_width(label, "sans-m", 14)
        s.add(s.text(pct, lx + 19 + lw + 7, ly, "mono", 12.5, t["ink3"]))
        lx += 19 + lw + 7 + text_width(pct, "mono", 12.5) + 30

    synced = dt.date.fromisoformat(gh["now"]).strftime("%d %b %Y").upper()
    s.add(s.text(f"SYNCED {synced}  ·  GITHUB GRAPHQL API  ·  REBUILT DAILY BY GITHUB ACTIONS",
                 48, H - 30, "mono", 11, t["ink3"], tracking=1.3))
    cur = gh["streak"]["current"]
    s.add(s.text(f"CURRENT STREAK  {cur} DAY{'S' if cur != 1 else ''}", W - 48, H - 30, "mono", 11, t["ink3"],
                 anchor="end", tracking=1.3))
    return s.render()
