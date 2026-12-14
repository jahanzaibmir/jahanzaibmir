"""Anime-style scenery: the banner, the footer strip and the little skies on the
project cards. Day scenes for light mode, night scenes for dark.

Banner: towering clouds over far mountains, still water, a small train on a low
bridge, and a cherry tree on the shore with a cat watching it.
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
    """A sitting cat seen from the side, facing left. It breathes, looks up now
    and then, flicks an ear and swishes its tail."""
    c = pal["cat"]
    return (f'<g transform="translate({x} {y})" fill="{c}"><g class="breathe">'
            '<path d="M-14 0C-17-9-15-22-7-29C-2-33 6-33 10-27C15-19 17-9 15 0Z"/>'
            '<g class="look"><circle cx="-9" cy="-33" r="9.2"/>'
            '<path class="ear" d="M-17.5-37L-16.5-48.5L-10.5-41.5Z"/>'
            '<path d="M-8-42.5L-3.5-50L-1.6-38.5ZM-15.5-31.5L-20-30.2L-16-28.5Z"/></g></g>'
            f'<path class="tail" d="M13-1.5C24-1.5 28-11 25-21" fill="none" stroke="{c}" stroke-width="3.6" '
            'stroke-linecap="round"/></g>')


def sleeping_cat(pal, x, y):
    """The same cat, curled up asleep, tail wrapped round the front."""
    c = pal["cat"]
    return (f'<g transform="translate({x} {y})" fill="{c}"><g class="breathe">'
            '<path d="M-22 0C-24-10-15-18-2-18C11-18 22-11 23 0Z"/>'
            '<circle cx="-17" cy="-8" r="8"/>'
            '<path d="M-23.5-12L-24-21L-18.5-14.5ZM-15.5-15.5L-11.5-22.5L-10.2-13.5Z"/></g>'
            f'<path class="flick" d="M21-2C15 4-5 5-17 2" fill="none" stroke="{c}" stroke-width="3.4" '
            'stroke-linecap="round"/></g>')


PETAL = "M0-4.2C2.6-4.2 3.9-.6 0 4.2C-3.9-.6-2.6-4.2 0-4.2Z"

MOTION_CSS = """
.in{opacity:0;animation:in 1.1s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.drift{animation:drift 240s linear infinite}
@keyframes drift{to{transform:translateX(-1200px)}}
.gl{animation:gl 7s ease-in-out infinite}
@keyframes gl{0%,100%{opacity:.15;transform:translateX(0)}50%{opacity:.8;transform:translateX(7px)}}
.tw{animation:tw 5s ease-in-out infinite}
@keyframes tw{50%{opacity:.15}}
.rp{fill:none;transform-box:fill-box;transform-origin:center;opacity:0;animation:rp 9s ease-out infinite}
@keyframes rp{0%{opacity:0;transform:scale(.15)}6%{opacity:.75}50%,100%{opacity:0;transform:scale(1)}}
.breathe{transform-box:fill-box;transform-origin:50% 100%;animation:breathe 4.6s ease-in-out infinite}
@keyframes breathe{50%{transform:scaleY(1.035)}}
.look{transform-box:fill-box;transform-origin:80% 90%;animation:look 13s ease-in-out infinite}
@keyframes look{0%,58%,100%{transform:rotate(0)}64%,80%{transform:rotate(9deg)}}
.ear{transform-box:fill-box;transform-origin:60% 100%;animation:ear 6.5s ease-in-out infinite}
@keyframes ear{0%,84%,100%{transform:rotate(0)}87%{transform:rotate(-16deg)}90%{transform:rotate(0)}
  93%{transform:rotate(-11deg)}96%{transform:rotate(0)}}
.tail{transform-box:fill-box;transform-origin:0% 100%;animation:tail 3.6s ease-in-out infinite alternate}
@keyframes tail{from{transform:rotate(-8deg)}to{transform:rotate(10deg)}}
.flick{transform-box:fill-box;transform-origin:100% 50%;animation:flick 8s ease-in-out infinite}
@keyframes flick{0%,82%,100%{transform:rotate(0)}86%{transform:rotate(-9deg)}91%{transform:rotate(4deg)}}
.bl{transform-box:fill-box;transform-origin:50% 100%;animation:bl 3.4s ease-in-out infinite alternate}
@keyframes bl{from{transform:rotate(-11deg)}to{transform:rotate(5deg)}}
.pt{transform-box:fill-box;transform-origin:center;opacity:0}
.p1{animation:p1 13s ease-in-out infinite}
.p2{animation:p2 16s ease-in-out infinite}
.p3{animation:p3 11s ease-in-out infinite}
.p4{animation:p4 14s ease-in-out infinite}
@keyframes p1{0%{opacity:0;transform:translate(0,0) rotate(0)}8%{opacity:1}
  35%{transform:translate(-70px,70px) rotate(160deg)}65%{transform:translate(-120px,135px) rotate(300deg)}
  90%{opacity:.9}100%{opacity:0;transform:translate(-210px,190px) rotate(460deg)}}
@keyframes p2{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}
  40%{transform:translate(-40px,80px) rotate(-140deg)}70%{transform:translate(-150px,130px) rotate(-280deg)}
  90%{opacity:.85}100%{opacity:0;transform:translate(-260px,175px) rotate(-420deg)}}
@keyframes p3{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}
  50%{transform:translate(-90px,90px) rotate(200deg)}90%{opacity:.8}
  100%{opacity:0;transform:translate(-160px,160px) rotate(380deg)}}
@keyframes p4{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}
  30%{transform:translate(-30px,50px) rotate(90deg)}60%{transform:translate(-110px,95px) rotate(250deg)}
  90%{opacity:.85}100%{opacity:0;transform:translate(-190px,150px) rotate(390deg)}}
.w1{animation:w1 24s linear infinite}
.w2{animation:w2 29s linear infinite}
@keyframes w1{0%{opacity:0;transform:translate(0,0) rotate(0)}4%{opacity:1}
  30%{transform:translate(-380px,26px) rotate(260deg)}55%{transform:translate(-700px,4px) rotate(470deg)}
  80%{transform:translate(-1010px,40px) rotate(700deg)}96%{opacity:1}
  100%{opacity:0;transform:translate(-1290px,30px) rotate(880deg)}}
@keyframes w2{0%{opacity:0;transform:translate(0,0) rotate(0)}4%{opacity:1}
  25%{transform:translate(-320px,-18px) rotate(-200deg)}50%{transform:translate(-650px,20px) rotate(-420deg)}
  75%{transform:translate(-960px,-6px) rotate(-640deg)}96%{opacity:1}
  100%{opacity:0;transform:translate(-1290px,16px) rotate(-860deg)}}
.ss{opacity:0;animation:ss 17s ease-out infinite}
@keyframes ss{0%,88%{opacity:0;transform:translate(0,0)}89%{opacity:1}
  95%,100%{opacity:0;transform:translate(-260px,110px)}}
"""


def petal(x, y, cls, dur=None, delay=0.0, scale=1.0):
    style = f"animation-delay:{delay:.1f}s" + (f";animation-duration:{dur}s" if dur else "")
    inner = f'<path class="pt {cls}" d="{PETAL}" style="{style}"/>'
    if scale != 1:
        inner = f'<g transform="scale({scale})">{inner}</g>'
    return f'<g transform="translate({f1(x)} {f1(y)})">{inner}</g>'


def blades(pal, rng, n, x0, x1, base_fn, hmin, hmax, wave=3.4, width=1.3):
    """Grass blades that sway in a wave travelling with the wind (right to left)."""
    out = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        h = rng.uniform(hmin, hmax)
        lean = rng.uniform(-3, 2) * h / 9
        delay = -wave * 2 * (1 - x / 1200) - rng.uniform(0, .4)
        out.append(f'<path class="bl" d="M{f1(x)} {f1(base_fn(x) + 2)}q{f1(lean / 2)} {f1(-h / 2)} {f1(lean)} {f1(-h)}" '
                   f'style="animation-delay:{delay:.2f}s"/>')
    return (f'<g fill="none" stroke="{pal["blade"]}" stroke-width="{width}" stroke-linecap="round">'
            + "".join(out) + "</g>")


def star_field(rng, n, x0, x1, y0, y1, avoid=None, twinkle_every=4):
    stars = []
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if avoid and math.hypot(x - avoid[0], y - avoid[1]) < avoid[2]:
            continue
        r = rng.choice((.55, .7, .8, 1.0, 1.25))
        cls = f' class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s"' if i % twinkle_every == 0 else ""
        stars.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" opacity="{rng.uniform(.35, .9):.2f}"{cls}/>')
    return f'<g fill="#F4EEF7">{"".join(stars)}</g>'


def shooting_star(x, y, delay, length=70):
    return (f'<g transform="translate({x} {y})"><path class="ss" d="M0 0l{length} {-length * .43:.1f}" '
            f'stroke="url(#ssg)" stroke-width="1.5" stroke-linecap="round" style="animation-delay:{delay}s"/></g>')


def common_defs(s, pal):
    s.defs.append(
        f'<linearGradient id="cshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal["cloud"][2]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{pal["cloud"][2]}" stop-opacity=".75"/></linearGradient>'
        '<linearGradient id="ssg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/>'
        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')


# ------------------------------------------------------------------ banner

def build(theme):
    pal = PALETTES[theme]
    night = theme == "dark"
    s = Svg(W, H, theme, "Jahanzaib Ashraf Mir, cybersecurity engineer and researcher")
    rng = random.Random(42)

    s.css.append(MOTION_CSS + """
.train{animation:train 40s linear infinite}
@keyframes train{0%{transform:translateX(1240px)}78%,100%{transform:translateX(-300px)}}
.sway{transform-origin:1100px 300px;animation:sway 7s ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-.6deg)}to{transform:rotate(.7deg)}}
.shim{transform-origin:600px 300px;animation:shim 5s ease-in-out infinite alternate}
@keyframes shim{to{transform:scaleY(.972)}}
.flock{animation:flock 44s linear infinite}
@keyframes flock{0%{transform:translateX(0)}62%,100%{transform:translateX(-1520px)}}
.bob{animation:bob 2.6s ease-in-out infinite alternate}
@keyframes bob{to{transform:translateY(-7px)}}
.flap{transform-box:fill-box;transform-origin:50% 100%;animation:flap .9s ease-in-out infinite alternate}
@keyframes flap{to{transform:scaleY(-.45)}}
.mg{animation:mg 6s ease-in-out infinite alternate}
@keyframes mg{from{opacity:.7}to{opacity:1}}
""")

    common_defs(s, pal)
    s.defs.append(
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="{HORIZON}" gradientUnits="userSpaceOnUse">{stops(pal["sky"])}</linearGradient>'
        f'<linearGradient id="water" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">{stops(pal["water"])}</linearGradient>'
        f'<linearGradient id="mtn" x1="0" y1="{HORIZON - 70}" x2="0" y2="{HORIZON}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{pal["mtn_far"][0]}"/><stop offset="1" stop-color="{pal["mtn_far"][1]}"/></linearGradient>'
        f'<radialGradient id="haze" cx="520" cy="{HORIZON}" r="640" gradientUnits="userSpaceOnUse" gradientTransform="translate(0 {HORIZON * .78}) scale(1 .22)">'
        f'<stop offset="0" stop-color="{pal["haze"]}" stop-opacity=".75"/><stop offset="1" stop-color="{pal["haze"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="shore" x1="0" y1="380" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{pal["shore"][0]}"/><stop offset="1" stop-color="{pal["shore"][1]}"/></linearGradient>'
        f'<linearGradient id="reflfade" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".55" stop-color="#fff" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="refl"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#reflfade)"/></mask>'
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
        f'<linearGradient id="wisp"><stop offset="0" stop-color="{pal["wisp"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{pal["wisp"]}"/><stop offset="1" stop-color="{pal["wisp"]}" stop-opacity="0"/></linearGradient>'
    )

    s.add('<g clip-path="url(#frame)">')
    s.add(f'<rect width="{W}" height="{HORIZON + 2}" fill="url(#sky)"/>')

    mx, my = 972, 70
    if night:
        s.defs.append(f'<radialGradient id="moonglow"><stop offset="0" stop-color="{pal["moon"]}" stop-opacity=".28"/>'
                      f'<stop offset="1" stop-color="{pal["moon"]}" stop-opacity="0"/></radialGradient>')
        s.add(star_field(rng, 90, 10, W - 10, 8, HORIZON - 70, avoid=(mx, my, 60)))
        s.add(shooting_star(760, 40, -2) + shooting_star(420, 26, -10.5, 56) + shooting_star(1130, 120, -14, 48))
        s.add(f'<circle class="mg" cx="{mx}" cy="{my}" r="95" fill="url(#moonglow)"/>'
              f'<circle cx="{mx}" cy="{my}" r="19" fill="{pal["moon"]}"/>')

    wisps = [(840, 50, 170, 3.2), (1000, 64, 130, 2.4), (730, 74, 110, 2), (1100, 38, 90, 2)]
    s.add(f'<g fill="url(#wisp)" opacity="{.7 if not night else .4}">'
          '<animateTransform attributeName="transform" type="translate" values="0 0;-30 0;0 0" dur="120s" repeatCount="indefinite"/>'
          + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}"/><ellipse cx="{x + w * .25}" cy="{y + h * 1.6}" '
                    f'rx="{w * .6}" ry="{h * .6}"/>' for x, y, w, h in wisps) + "</g>")

    s.add(f'<rect y="{HORIZON - 160}" width="{W}" height="200" fill="url(#haze)"/>')

    # Far land, also reflected in the water. The big clouds creep sideways.
    creep = lambda dx, dur, body: (f'<g><animateTransform attributeName="transform" type="translate" '
                                   f'values="0 0;{dx} 0;0 0" dur="{dur}s" repeatCount="indefinite"/>{body}</g>')
    land = [
        creep(-26, 110, cloud(s, "c1", pal, 790, HORIZON - 4, 380, 5, 46, 7)
              + cloud(s, "c2", pal, 1050, HORIZON - 2, 240, 3, 36, 11)),
        creep(20, 90, cloud(s, "c3", pal, 290, HORIZON - 2, 300, 2, 26, 3)
              + cloud(s, "c4", pal, 540, HORIZON - 4, 170, 2, 22, 5)),
        f'<path d="{ridge(far_mountains, HORIZON + 1)}" fill="url(#mtn)"/>',
        f'<path d="{ridge(near_hills, HORIZON + 1)}" fill="{pal["mtn_near"]}"/>',
    ]
    s.defs.append(f'<g id="land">{"".join(land)}</g>')
    s.add('<use href="#land"/>')

    drifting = "".join([
        cloud(s, "d1", pal, 130, 236, 130, 2, 17, 21, shade=.4),
        cloud(s, "d2", pal, 470, 214, 90, 2, 14, 22, shade=.4),
        cloud(s, "d3", pal, 735, 228, 150, 2, 18, 23, shade=.4),
        cloud(s, "d4", pal, 1000, 206, 100, 2, 15, 24, shade=.4),
    ])
    s.defs.append(f'<g id="drift">{drifting}</g>')
    s.add('<g class="drift"><use href="#drift"/><use href="#drift" x="1200"/></g>')

    if not night:
        birds = []
        for bx, by, sc, d in ((0, 0, 1.15, 0), (26, 10, 1, -.3), (48, -6, .9, -.6), (70, 14, .8, -.2), (90, 3, .85, -.5)):
            birds.append(f'<g transform="translate({bx} {by}) scale({sc})"><g class="bob" style="animation-delay:{d}s">'
                         f'<path class="flap" d="M-9 0Q-4.5-6 0 0Q4.5-6 9 0" fill="none" stroke="{pal["bird"]}" '
                         f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="animation-delay:{d}s"/></g></g>')
        s.add(f'<g class="flock" style="animation-delay:-6s"><g transform="translate(1250 178)">{"".join(birds)}</g></g>')

    # Water: reflections that waver, drifting glints, the odd ripple.
    s.add(f'<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>')
    s.add(f'<g mask="url(#refl)" opacity="{.42 if not night else .5}"><g class="shim">'
          f'<use href="#land" transform="matrix(1 0 0 -1 0 {2 * HORIZON})"/></g></g>')

    glints = []
    for i in range(34):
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

    ripples = []
    for i, (x, y) in enumerate(((140, 395), (470, 372), (690, 414), (330, 425), (860, 366))):
        d = -i * 1.9
        ripples.append(f'<g transform="translate({x} {y})">'
                       f'<ellipse class="rp" rx="17" ry="3.2" style="animation-delay:{d:.1f}s"/>'
                       f'<ellipse class="rp" rx="17" ry="3.2" style="animation-delay:{d + .7:.1f}s"/></g>')
    s.add(f'<g stroke="{pal["glint"]}" stroke-width="1" opacity="{.7 if not night else .45}">{"".join(ripples)}</g>')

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
    shore_y = lambda x: 396 - (x - 905) * .045 if x < 1000 else 393 - (x - 1000) * .04
    s.add(blades(pal, rng, 34, 905, 1195, shore_y, 4, 10))

    tr = pal["trunk"]
    s.add(f'<path d="M1110 388C1109 350 1103 300 1095 258L1104 256C1112 298 1121 348 1127 387Z" fill="{tr}"/>')
    s.add(f'<g class="sway"><g fill="none" stroke="{tr}" stroke-linecap="round">'
          f'<path d="M1100 286C1084 270 1066 258 1040 248" stroke-width="5"/>'
          f'<path d="M1103 274C1118 258 1136 246 1162 236" stroke-width="4.5"/>'
          f'<path d="M1060 254C1050 262 1040 266 1026 266" stroke-width="2.5"/></g>'
          f'{canopy(pal, 5, 1098, 196, 128, 70)}</g>')

    s.add(cat(pal, 1012, 393))

    falling = [(1050, 238, "p1", None, 0), (1120, 250, "p2", None, -3), (1000, 228, "p3", None, -6),
               (1160, 232, "p1", None, -8.5), (1080, 262, "p3", None, -2), (1140, 214, "p2", None, -10),
               (1030, 250, "p4", None, -5), (1100, 230, "p3", None, -9), (1185, 246, "p4", None, -12),
               (1010, 210, "p2", None, -1.5), (1070, 200, "p1", None, -11), (1130, 268, "p4", None, -4)]
    wind = [(1225, 190, "w1", 24, -2), (1225, 262, "w2", 29, -9), (1225, 226, "w1", 27, -15),
            (1225, 280, "w2", 23, -19), (1225, 172, "w2", 31, -25)]
    s.add(f'<g fill="{pal["petal"]}">'
          + "".join(petal(x, y, c, dur, d, rng.choice((.85, 1, 1.15))) for x, y, c, dur, d in falling + wind) + "</g>")

    s.add('<g class="in" style="animation-delay:.15s">'
          + s.text("Jahanzaib Ashraf Mir", 62, 104, "sans-m", 44, pal["text"]) + "</g>")
    s.add('<g class="in" style="animation-delay:.45s">'
          + s.text("Cybersecurity engineer and researcher", 64, 140, "sans", 19, pal["text2"]) + "</g>")

    s.add("</g>")
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{pal["edge"]}"/>')
    return s.render()


# ------------------------------------------------------------------ footer

def footer(theme):
    """A strip of meadow at the end of the page: grass moving in the wind, a few
    petals blowing through, and the cat from the banner asleep."""
    FW, FH = 1200, 190
    pal = PALETTES[theme]
    night = theme == "dark"
    s = Svg(FW, FH, theme, "A cat asleep in a meadow")
    rng = random.Random(9)
    s.css.append(MOTION_CSS + ".drift{animation-duration:200s}")
    common_defs(s, pal)
    sky = pal["sky"][1:] if not night else pal["sky"]
    s.defs.append(
        f'<linearGradient id="fsky" x1="0" y1="0" x2="0" y2="1">'
        + "".join(f'<stop offset="{i / (len(sky) - 1):.2f}" stop-color="{c}"/>' for i, (_, c) in enumerate(sky))
        + "</linearGradient>"
        f'<linearGradient id="meadow" x1="0" y1="120" x2="0" y2="{FH}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{pal["shore"][0]}"/><stop offset="1" stop-color="{pal["shore"][1]}"/></linearGradient>'
        f'<clipPath id="frame"><rect width="{FW}" height="{FH}" rx="18"/></clipPath>')
    ground = lambda x: 140 + 6 * math.sin(x / 140 + 1) + 3 * math.sin(x / 53)
    hills = lambda x: 122 - 9 * math.sin(x / 170 + 2) - 5 * math.sin(x / 61)

    s.add('<g clip-path="url(#frame)">')
    s.add(f'<rect width="{FW}" height="{FH}" fill="url(#fsky)"/>')
    if night:
        s.add(star_field(rng, 46, 10, FW - 10, 8, 100))
        s.add(shooting_star(900, 22, -6, 52))
    else:
        clouds = (cloud(s, "f1", pal, 210, 78, 110, 2, 14, 31, shade=.4)
                  + cloud(s, "f2", pal, 690, 64, 90, 2, 12, 32, shade=.4)
                  + cloud(s, "f3", pal, 1010, 86, 120, 2, 15, 33, shade=.4))
        s.defs.append(f'<g id="fdrift">{clouds}</g>')
        s.add('<g class="drift"><use href="#fdrift"/><use href="#fdrift" x="1200"/></g>')
    s.add(f'<path d="M-10 {FH}L' + " L".join(f"{x} {f1(hills(x))}" for x in range(-10, FW + 11, 6))
          + f' L{FW + 10} {FH}Z" fill="{pal["mtn_near"]}" opacity=".85"/>')
    s.add(f'<path d="M-10 {FH}L' + " L".join(f"{x} {f1(ground(x))}" for x in range(-10, FW + 11, 6))
          + f' L{FW + 10} {FH}Z" fill="url(#meadow)"/>')
    tall = dict(pal, blade=pal["shore"][1] if not night else "#3A3341")
    s.add(blades(tall, rng, 120, 0, FW, lambda x: ground(x) + rng.uniform(2, 16), 9, 20, wave=3.6, width=1.6))
    s.add(blades(pal, rng, 120, 0, FW, lambda x: ground(x) + rng.uniform(0, 12), 6, 15, wave=3.6, width=1.4))
    s.add(f'<g transform="translate(812 {f1(ground(812) + 16)}) scale(1.45)">{sleeping_cat(pal, 0, 0)}</g>')
    s.add(blades(pal, rng, 30, 770, 860, lambda x: ground(x) + 18, 6, 11, wave=3.6, width=1.4))
    wind = [(1225, 70, "w1", 22, -4), (1225, 112, "w2", 26, -13), (1225, 92, "w1", 25, -20)]
    s.add(f'<g fill="{pal["petal"]}">' + "".join(petal(x, y, c, dur, d) for x, y, c, dur, d in wind) + "</g>")
    s.add("</g>")
    s.add(f'<rect x=".5" y=".5" width="{FW - 1}" height="{FH - 1}" rx="17.5" fill="none" stroke="{pal["edge"]}"/>')
    return s.render()


# ------------------------------------------------------------------ card sky

def card_sky(s, theme, w, h, seed):
    """A thin strip of sky for the top of a project card: gradient, a distant
    ridge, small clouds drifting across, stars at night."""
    pal = PALETTES[theme]
    night = theme == "dark"
    rng = random.Random(seed)
    common_defs(s, pal)
    top, bottom = (("#8DC3EA", "#DCEDF5") if not night else ("#141118", "#342A3E"))
    s.defs.append(f'<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
                  f'<stop offset="1" stop-color="{bottom}"/></linearGradient>')
    out = [f'<rect width="{w}" height="{h}" fill="url(#band)"/>']
    if night:
        out.append(star_field(rng, 22, 6, w - 6, 5, h - 18, twinkle_every=3))
    ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
    far = lambda x: h - 12 - 7 * math.sin(x / 70 + ph1) - 4 * math.sin(x / 27 + ph2)
    near = lambda x: h - 5 - 3 * math.sin(x / 50 + ph2) - 2 * math.sin(x / 19 + ph1)
    clouds = "".join(cloud(s, f"k{i}", pal, x, y, cw, 2, ch, seed * 7 + i, shade=.35)
                     for i, (x, y, cw, ch) in enumerate([(rng.uniform(40, 200), h - 24, rng.uniform(50, 70), 7.5),
                                                          (rng.uniform(300, 520), h - 30, rng.uniform(40, 60), 6.5)]))
    s.defs.append(f'<g id="kd">{clouds}</g>')
    out.append(f'<g class="kdrift"><use href="#kd"/><use href="#kd" x="{w}"/></g>')
    s.css.append(f".kdrift{{animation:kdrift {rng.uniform(70, 95):.0f}s linear infinite;"
                 f"animation-delay:-{rng.uniform(0, 60):.0f}s}}@keyframes kdrift{{to{{transform:translateX(-{w}px)}}}}")
    out.append(f'<path d="M-2 {h}L' + " L".join(f"{x} {f1(far(x))}" for x in range(-2, w + 3, 5))
               + f' L{w + 2} {h}Z" fill="{pal["mtn_far"][0]}"/>')
    out.append(f'<path d="M-2 {h}L' + " L".join(f"{x} {f1(near(x))}" for x in range(-2, w + 3, 5))
               + f' L{w + 2} {h}Z" fill="{pal["mtn_near"]}"/>')
    return "".join(out)
