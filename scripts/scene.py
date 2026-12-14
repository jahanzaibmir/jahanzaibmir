"""Banner: a quiet anime-style landscape. Day scene for light mode, night for dark.

Towering clouds over far mountains, still water, a small train on a low bridge,
and a cherry tree on the shore with a cat watching it. Motion is kept slow.
"""

import math
import random

from svgkit import Svg, f1

W, H = 1200, 440
HORIZON = 300
DECK = 334          # top of the bridge deck
WATERLINE = 350     # where the bridge pillars meet the water

PALETTES = {
    "light": {
        "sky": [(0, "#86BDE6"), (.5, "#B6D9F0"), (.83, "#E1EEF3"), (1, "#F5EEDF")],
        "haze": "#FFF6E6",
        "cloud": ("#C7D5E3", "#FFFFFF", "#AFC2D4"),      # shadow, lit, base shade
        "wisp": "#FFFFFF",
        "mtn_far": ("#B3CADB", "#D6E3EA"),
        "mtn_near": "#9CB9C6",
        "water": [(0, "#D9EAF0"), (.3, "#B4D4E5"), (1, "#82B3D2")],
        "glint": "#FFFFFF",
        "bridge": "#5D6975",
        "train": ("#EEE9DE", "#A46A61", "#6B8292", "#C9C2B4"),  # body, stripe, window, roof
        "shore": ("#A3C99B", "#83B08A"),
        "blade": "#76A27E",
        "trunk": "#6A565A",
        "bloom": ("#E4A1B4", "#EFB9C8", "#F7D3DD", "#FCE9EF"),
        "petal": "#EFAFC1",
        "cat": "#3B3941",
        "bird": "#56636F",
        "text": "#22303B",
        "text2": "#475765",
        "edge": "#D5E1EA",
        "light_dir": (-.16, -.2),
    },
    "dark": {
        "sky": [(0, "#121017"), (.42, "#1F1A27"), (.8, "#3B3045"), (1, "#6C566C")],
        "haze": "#8A6C82",
        "cloud": ("#2B2434", "#4F4260", "#1E1926"),
        "wisp": "#6B5A73",
        "mtn_far": ("#30293B", "#4A3D50"),
        "mtn_near": "#251F2C",
        "water": [(0, "#433749"), (.35, "#29222F"), (1, "#121016")],
        "glint": "#EDE3D2",
        "bridge": "#0F0D13",
        "train": ("#1B1821", "#26222C", "#EFD097", "#141118"),
        "shore": ("#231F29", "#18151C"),
        "blade": "#2C2733",
        "trunk": "#1A161D",
        "bloom": ("#5E4658", "#785B70", "#957589", "#B496A9"),
        "petal": "#AE889F",
        "cat": "#0C0A0F",
        "text": "#F1EDF2",
        "text2": "#BDB4C3",
        "edge": "#2A2630",
        "moon": "#F0E9D8",
        "light_dir": (.16, -.2),
    },
}


def stops(pairs, opacity=None):
    return "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{opacity}"' if opacity else "") + "/>"
                   for o, c in pairs)


# ------------------------------------------------------------------ clouds

def puffs(rng, cx, base, width, rows, row_h):
    """Billows stacked in rows: wide flat base, narrower rounded heads."""
    out = []
    for k in range(rows):
        f = k / rows
        rw = width * (1 - f) ** .75
        n = max(1, math.ceil(rw / (row_h * 1.05)))
        for i in range(n):
            u = (i + .5) / n
            x = cx - rw / 2 + u * rw + rng.uniform(-.2, .2) * row_h
            r = row_h * rng.uniform(.88, 1.12) * (1.18 if k == rows - 1 else 1)
            y = base - (k + .35) * row_h * .9 + rng.uniform(-.08, .08) * row_h
            out.append((x, y, r, k))
    return out


def circles(ps):
    return "".join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"/>' for x, y, r in ps)


def cloud(s, cid, pal, cx, base, width, rows, row_h, seed, shade=.75):
    """Cumulus: shadowed silhouette with the lit body offset toward the light,
    leaving a soft shadow rim on the far side, plus a darker flat base."""
    rng = random.Random(seed)
    ps = puffs(rng, cx, base, width, rows, row_h)
    shadow, lit, _ = pal["cloud"]
    lx, ly = pal["light_dir"]
    top = min(y - r for _, y, r, _ in ps)
    outline = circles((x, y, r) for x, y, r, _ in ps)
    body = circles((x + lx * r, y + ly * r, r * .9) for x, y, r, _ in ps)
    s.defs.append(f'<clipPath id="{cid}">{outline}</clipPath>'
                  f'<clipPath id="{cid}b"><rect x="-1400" y="{f1(top - 20)}" width="4000" height="{f1(base - top + 20)}"/></clipPath>')
    h = base - top
    return (f'<g clip-path="url(#{cid}b)"><g fill="{shadow}">{outline}</g>'
            f'<g clip-path="url(#{cid})"><g fill="{lit}">{body}</g>'
            f'<rect x="{f1(cx - width)}" y="{f1(base - h * .3)}" width="{f1(width * 2)}" height="{f1(h * .3)}" '
            f'fill="url(#cshade)" opacity="{shade}"/></g></g>')


# ------------------------------------------------------------------ land

def ridge(fn, close_y, step=5):
    pts = " L".join(f"{x} {f1(fn(x))}" for x in range(-10, W + 11, step))
    return f"M-10 {close_y} L{pts} L{W + 10} {close_y}Z"


def far_mountains(x):
    peaks = [(80, 44, 150), (330, 28, 120), (600, 60, 200), (880, 38, 150), (1150, 58, 170)]
    h = max(p * max(0.0, 1 - abs(x - c) / sp) ** 1.35 for c, p, sp in peaks)
    return HORIZON - 5 - h - 2.4 * math.sin(x / 23) - 1.4 * math.sin(x / 9 + 2)


def near_hills(x):
    return HORIZON - 8 - 5 * math.sin(x / 110 + .8) - 3.5 * math.sin(x / 47 + 2) - 1.6 * math.sin(x / 15)


# ------------------------------------------------------------------ train

def train(pal):
    body, stripe, window, roof = pal["train"]
    car_w, gap = 80, 4
    out = []
    for i in range(3):
        x0 = i * (car_w + gap)
        rx_left = 7 if i == 0 else 2.5
        out.append(f'<rect x="{x0 + 3}" y="{DECK - 23}" width="{car_w - 6}" height="3.5" rx="1.5" fill="{roof}"/>')
        out.append(f'<path d="M{x0 + rx_left} {DECK - 20}H{x0 + car_w - 2.5}a2.5 2.5 0 0 1 2.5 2.5V{DECK - 3}'
                   f'H{x0}V{DECK - 20 + rx_left}a{rx_left} {rx_left} 0 0 1 {rx_left}-{rx_left}z" fill="{body}"/>')
        out.append(f'<rect x="{x0}" y="{DECK - 8}" width="{car_w}" height="3" fill="{stripe}"/>')
        first = 13 if i == 0 else 7
        for j in range(7 if i else 6):
            out.append(f'<rect x="{x0 + first + j * 10}" y="{DECK - 17}" width="6" height="6" rx="1" fill="{window}"/>')
        if i == 0:
            out.append(f'<rect x="{x0 + 3}" y="{DECK - 17}" width="6" height="7" rx="2" fill="{window}"/>')
        if i == 1:
            px = x0 + 30
            out.append(f'<path d="M{px} {DECK - 23}l7-8l7 8M{px + 2} {DECK - 31}h10" fill="none" '
                       f'stroke="{roof}" stroke-width="1.2"/>')
    return "".join(out)


# ------------------------------------------------------------------ tree, cat, petals

def canopy(pal, seed, cx, cy, rx, ry):
    """Blossom mass: dense small circles in two tones (cel-shaded, darker away
    from the light), flecks of single flowers, and a fluffy rim."""
    rng = random.Random(seed)
    lx, ly = pal["light_dir"]
    dark, mid, _, hi = pal["bloom"]
    pts = []
    for _ in range(95):
        a = rng.uniform(0, 2 * math.pi)
        d = math.sqrt(rng.uniform(0, 1))
        pts.append((cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry, rng.uniform(13, 22)))
    for i in range(44):
        a = 2 * math.pi * i / 44 + rng.uniform(-.04, .04)
        e = rng.uniform(.93, 1.04)
        pts.append((cx + math.cos(a) * rx * e, cy + math.sin(a) * ry * e * (1.12 if math.sin(a) > 0 else 1),
                    rng.uniform(7, 12)))
    out = [
        f'<g fill="{dark}">' + circles((x, y + 3, r) for x, y, r in pts) + "</g>",
        f'<g fill="{mid}">' + circles((x + lx * r * 1.1, y + ly * r * 1.1, r * .84) for x, y, r in pts) + "</g>",
    ]
    flecks = []
    for _ in range(80):
        a = rng.uniform(0, 2 * math.pi)
        d = math.sqrt(rng.uniform(0, 1))
        flecks.append((cx + math.cos(a) * d * rx * .95, cy + math.sin(a) * d * ry * .92, rng.choice((1, 1.25, 1.5))))
    out.append(f'<g fill="{hi}" opacity=".7">' + circles(flecks) + "</g>")
    return "".join(out)


def cat(pal, x, y):
    """A sitting cat seen from the side, facing left."""
    c = pal["cat"]
    return (f'<g transform="translate({x} {y})" fill="{c}">'
            '<path d="M-14 0C-17-9-15-22-7-29C-2-33 6-33 10-27C15-19 17-9 15 0Z"/>'
            '<circle cx="-9" cy="-33" r="9.2"/>'
            '<path d="M-17.5-37L-16.5-48.5L-10.5-41.5ZM-8-42.5L-3.5-50L-1.6-38.5Z"/>'
            '<path d="M-15.5-31.5L-20-30.2L-16-28.5Z"/>'
            f'<path class="tail" d="M13-1.5C24-1.5 28-11 25-21" fill="none" stroke="{c}" stroke-width="3.6" stroke-linecap="round"/>'
            "</g>")


PETAL = "M0-4.2C2.6-4.2 3.9-.6 0 4.2C-3.9-.6-2.6-4.2 0-4.2Z"


# ------------------------------------------------------------------ scene

def build(theme):
    pal = PALETTES[theme]
    night = theme == "dark"
    s = Svg(W, H, theme, "Jahanzaib Ashraf Mir, cybersecurity engineer and researcher")
    rng = random.Random(42)

    s.css.append("""
.drift{animation:drift 320s linear infinite}
@keyframes drift{to{transform:translateX(-1200px)}}
.train{animation:train 52s linear infinite}
@keyframes train{0%{transform:translateX(1240px)}64%{transform:translateX(-300px)}100%{transform:translateX(-300px)}}
.gl{animation:gl 7s ease-in-out infinite}
@keyframes gl{0%,100%{opacity:.15}50%{opacity:.75}}
.tw{animation:tw 6s ease-in-out infinite}
@keyframes tw{50%{opacity:.2}}
.tail{transform-box:fill-box;transform-origin:0% 100%;animation:tail 3.6s ease-in-out infinite alternate}
@keyframes tail{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}
.pt{transform-box:fill-box;transform-origin:center;opacity:0}
.p1{animation:p1 13s ease-in-out infinite}
.p2{animation:p2 16s ease-in-out infinite}
.p3{animation:p3 11s ease-in-out infinite}
@keyframes p1{0%{opacity:0;transform:translate(0,0) rotate(0)}8%{opacity:1}
  35%{transform:translate(-70px,70px) rotate(160deg)}65%{transform:translate(-120px,135px) rotate(300deg)}
  90%{opacity:.9}100%{opacity:0;transform:translate(-210px,190px) rotate(460deg)}}
@keyframes p2{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}
  40%{transform:translate(-40px,80px) rotate(-140deg)}70%{transform:translate(-150px,130px) rotate(-280deg)}
  90%{opacity:.85}100%{opacity:0;transform:translate(-260px,175px) rotate(-420deg)}}
@keyframes p3{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}
  50%{transform:translate(-90px,90px) rotate(200deg)}90%{opacity:.8}
  100%{opacity:0;transform:translate(-160px,160px) rotate(380deg)}}
.bird{animation:bird 70s linear infinite}
@keyframes bird{from{transform:translateX(0)}to{transform:translateX(-1500px)}}
.flap{animation:flap 1.4s ease-in-out infinite alternate}
@keyframes flap{to{transform:scaleY(.55)}}
""")

    shade_color = pal["cloud"][2]
    s.defs.append(
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="{HORIZON}" gradientUnits="userSpaceOnUse">{stops(pal["sky"])}</linearGradient>'
        f'<linearGradient id="water" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">{stops(pal["water"])}</linearGradient>'
        f'<linearGradient id="mtn" x1="0" y1="{HORIZON - 70}" x2="0" y2="{HORIZON}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{pal["mtn_far"][0]}"/><stop offset="1" stop-color="{pal["mtn_far"][1]}"/></linearGradient>'
        f'<linearGradient id="cshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade_color}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{shade_color}" stop-opacity=".75"/></linearGradient>'
        f'<radialGradient id="haze" cx="520" cy="{HORIZON}" r="640" gradientUnits="userSpaceOnUse" gradientTransform="translate(0 {HORIZON * .78}) scale(1 .22)">'
        f'<stop offset="0" stop-color="{pal["haze"]}" stop-opacity=".75"/><stop offset="1" stop-color="{pal["haze"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="shore" x1="0" y1="380" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{pal["shore"][0]}"/><stop offset="1" stop-color="{pal["shore"][1]}"/></linearGradient>'
        f'<linearGradient id="reflfade" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".55" stop-color="#fff" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="refl"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#reflfade)"/></mask>'
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
    )

    s.add('<g clip-path="url(#frame)">')
    s.add(f'<rect width="{W}" height="{HORIZON + 2}" fill="url(#sky)"/>')

    # Night sky: moon and a sparse star field.
    if night:
        mx, my = 972, 70
        s.defs.append(f'<radialGradient id="moonglow"><stop offset="0" stop-color="{pal["moon"]}" stop-opacity=".28"/>'
                      f'<stop offset="1" stop-color="{pal["moon"]}" stop-opacity="0"/></radialGradient>')
        stars = []
        for i in range(85):
            x, y = rng.uniform(10, W - 10), rng.uniform(8, HORIZON - 70)
            if math.hypot(x - mx, y - my) < 60:
                continue
            r = rng.choice((.55, .7, .8, 1.0, 1.25))
            op = rng.uniform(.35, .9)
            cls = f' class="tw" style="animation-delay:-{rng.uniform(0, 6):.1f}s"' if i % 7 == 0 else ""
            stars.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" opacity="{op:.2f}"{cls}/>')
        s.add(f'<g fill="#F4EEF7">{"".join(stars)}</g>')
        s.add(f'<circle cx="{mx}" cy="{my}" r="95" fill="url(#moonglow)"/>'
              f'<circle cx="{mx}" cy="{my}" r="19" fill="{pal["moon"]}"/>')

    # High wisps on the right.
    s.defs.append(f'<linearGradient id="wisp"><stop offset="0" stop-color="{pal["wisp"]}" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="{pal["wisp"]}"/><stop offset="1" stop-color="{pal["wisp"]}" stop-opacity="0"/></linearGradient>')
    wisps = [(840, 50, 170, 3.2), (1000, 64, 130, 2.4), (730, 74, 110, 2), (1100, 38, 90, 2)]
    s.add(f'<g fill="url(#wisp)" opacity="{.7 if not night else .4}">'
          + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}"/><ellipse cx="{x + w * .25}" cy="{y + h * 1.6}" '
                    f'rx="{w * .6}" ry="{h * .6}"/>' for x, y, w, h in wisps) + "</g>")

    s.add(f'<rect y="{HORIZON - 160}" width="{W}" height="200" fill="url(#haze)"/>')

    # Far land (also reflected in the water): towering clouds, mountains, hills.
    land = [
        cloud(s, "c1", pal, 790, HORIZON - 4, 380, 5, 46, 7),
        cloud(s, "c2", pal, 1050, HORIZON - 2, 240, 3, 36, 11),
        cloud(s, "c3", pal, 290, HORIZON - 2, 300, 2, 26, 3),
        cloud(s, "c4", pal, 540, HORIZON - 4, 170, 2, 22, 5),
        f'<path d="{ridge(far_mountains, HORIZON + 1)}" fill="url(#mtn)"/>',
        f'<path d="{ridge(near_hills, HORIZON + 1)}" fill="{pal["mtn_near"]}"/>',
    ]
    s.defs.append(f'<g id="land">{"".join(land)}</g>')
    s.add('<use href="#land"/>')

    # Small clouds drifting in front of the far range; the layer repeats every 1200px.
    drifting = "".join([
        cloud(s, "d1", pal, 130, 236, 130, 2, 17, 21, shade=.4),
        cloud(s, "d2", pal, 470, 214, 90, 2, 14, 22, shade=.4),
        cloud(s, "d3", pal, 735, 228, 150, 2, 18, 23, shade=.4),
        cloud(s, "d4", pal, 1000, 206, 100, 2, 15, 24, shade=.4),
    ])
    s.defs.append(f'<g id="drift">{drifting}</g>')
    s.add('<g class="drift"><use href="#drift"/><use href="#drift" x="1200"/></g>')

    # Birds (day only).
    if not night:
        for bx, by, sc, delay in ((1260, 150, 1, 0), (1290, 162, .8, -1.1)):
            s.add(f'<g class="bird" style="animation-delay:{delay}s"><g transform="translate({bx} {by}) scale({sc})">'
                  f'<path class="flap" d="M-7-1Q-3.5-4 0 0Q3.5-4 7-1" fill="none" stroke="{pal["bird"]}" stroke-width="1.4" '
                  f'stroke-linecap="round" style="transform-box:fill-box;transform-origin:center;animation-delay:{delay}s"/></g></g>')

    # Water, with the far land reflected and faded.
    s.add(f'<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>')
    s.add(f'<g mask="url(#refl)" opacity="{.42 if not night else .5}"><use href="#land" transform="matrix(1 0 0 -1 0 {2 * HORIZON})"/></g>')

    glints = []
    for i in range(30):
        y = rng.uniform(HORIZON + 4, H - 6)
        depth = (y - HORIZON) / (H - HORIZON)
        length = 6 + 34 * depth * rng.uniform(.5, 1.2)
        x = rng.uniform(0, W)
        glints.append(f'<path class="gl" d="M{f1(x)} {f1(y)}h{f1(length)}" style="animation-delay:-{rng.uniform(0, 7):.1f}s"/>')
    s.add(f'<g stroke="{pal["glint"]}" stroke-width="1.1" stroke-linecap="round" opacity="{.45 if not night else .28}">{"".join(glints)}</g>')
    if night:
        col = []
        for i in range(18):
            y = HORIZON + 6 + i * 7.5
            w = 10 + i * 2.2 + rng.uniform(-4, 4)
            col.append(f'<path class="gl" d="M{f1(mx - w / 2 + rng.uniform(-6, 6))} {f1(y)}h{f1(w)}" '
                       f'style="animation-delay:-{rng.uniform(0, 7):.1f}s"/>')
        s.add(f'<g stroke="{pal["moon"]}" stroke-width="1.6" stroke-linecap="round" opacity=".55">{"".join(col)}</g>')

    # Bridge and train, plus their reflections.
    pillars = "".join(f'<rect x="{x}" y="{DECK + 4}" width="5" height="{WATERLINE - DECK - 4}"/>' for x in range(26, W, 74))
    s.add(f'<g fill="{pal["bridge"]}"><rect x="-10" y="{DECK}" width="{W + 20}" height="4"/>'
          f'<rect x="-10" y="{DECK - 3}" width="{W + 20}" height="1.4" opacity=".65"/>{pillars}</g>')
    s.add(f'<g fill="{pal["bridge"]}" opacity=".28">'
          + "".join(f'<rect x="{x}" y="{WATERLINE}" width="5" height="9"/>' for x in range(26, W, 74)) + "</g>")
    s.defs.append(f'<g id="train">{train(pal)}</g>')
    s.add('<g class="train"><use href="#train"/></g>')
    s.add(f'<g opacity=".22" mask="url(#refl)"><g transform="matrix(1 0 0 -1 0 {2 * WATERLINE})">'
          f'<g class="train"><use href="#train"/></g></g></g>')

    # Shore, cherry tree and cat.
    s.add(f'<path d="M860 {H}C900 418 938 398 1000 393C1062 388 1130 385 1210 378V{H}Z" fill="url(#shore)"/>')
    blades = []
    for i in range(26):
        x = rng.uniform(905, 1195)
        base_y = 396 - (x - 905) * .045 if x < 1000 else 393 - (x - 1000) * .04
        h = rng.uniform(4, 9)
        lean = rng.uniform(-3, 2)
        blades.append(f'<path d="M{f1(x)} {f1(base_y + 2)}q{f1(lean / 2)} {f1(-h / 2)} {f1(lean)} {f1(-h)}"/>')
    s.add(f'<g fill="none" stroke="{pal["blade"]}" stroke-width="1.3" stroke-linecap="round">{"".join(blades)}</g>')

    tr = pal["trunk"]
    s.add(f'<path d="M1110 388C1109 350 1103 300 1095 258L1104 256C1112 298 1121 348 1127 387Z" fill="{tr}"/>')
    s.add(f'<g fill="none" stroke="{tr}" stroke-linecap="round">'
          f'<path d="M1100 286C1084 270 1066 258 1040 248" stroke-width="5"/>'
          f'<path d="M1103 274C1118 258 1136 246 1162 236" stroke-width="4.5"/>'
          f'<path d="M1060 254C1050 262 1040 266 1026 266" stroke-width="2.5"/></g>')
    s.add(canopy(pal, 5, 1098, 196, 128, 70))

    s.add(cat(pal, 1012, 393))

    starts = [(1050, 238, "p1", 0), (1120, 250, "p2", -3), (1000, 228, "p3", -6), (1160, 232, "p1", -8.5),
              (1080, 262, "p3", -2), (1140, 214, "p2", -10), (1030, 250, "p1", -5), (1100, 230, "p3", -9)]
    s.add(f'<g fill="{pal["petal"]}">' + "".join(f'<g transform="translate({x} {y})"><path class="pt {cls}" d="{PETAL}" '
                                                 f'style="animation-delay:{delay}s"/></g>' for x, y, cls, delay in starts) + "</g>")

    # Name.
    s.add(s.text("Jahanzaib Ashraf Mir", 62, 104, "sans-m", 44, pal["text"]))
    s.add(s.text("Cybersecurity engineer and researcher", 64, 140, "sans", 19, pal["text2"]))

    s.add("</g>")
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{pal["edge"]}"/>')
    return s.render()
