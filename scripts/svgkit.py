"""Tiny SVG toolkit: themes, text-as-paths from atlas.json, icons.

Stdlib only so the GitHub Action needs no installs.
"""

import json
import math
import pathlib

ATLAS = json.loads((pathlib.Path(__file__).parent / "atlas.json").read_text())
FONTS = ATLAS["fonts"]
ICONS = ATLAS["icons"]

# Short prefixes keep glyph ids small: <use href="#c61"/> is mono "a".
FONT_ID = {"serif": "a", "serif-i": "b", "mono": "c", "mono-m": "d", "sans": "e", "sans-m": "f"}

THEMES = {
    "light": {
        "bg": "#FBFBF9",
        "panel": "#FFFFFF",
        "border": "#E3E2DD",
        "ink": "#151515",
        "ink2": "#55555A",
        "ink3": "#8E8D89",
        "faint": "#D5D4CF",
        "grid": "#ECEBE6",
        "accent": "#E0482D",
        "shade": "#000000",
    },
    "dark": {
        "bg": "#141415",
        "panel": "#161617",
        "border": "#2A2A2D",
        "ink": "#EDEDEA",
        "ink2": "#A4A4A0",
        "ink3": "#707070",
        "faint": "#3A3A3D",
        "grid": "#222224",
        "accent": "#F2603F",
        "shade": "#000000",
    },
}


def f1(v):
    """Compact number formatting for coordinates."""
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    if s == "-0":
        s = "0"
    return s


def text_width(s, font="sans", size=16, tracking=0.0):
    f = FONTS[font]
    k = size / f["upm"]
    w = 0
    prev = None
    for ch in s:
        g = f["glyphs"].get(ch) or f["glyphs"]["?"]
        if prev is not None:
            w += f["kern"].get(prev + ch, 0)
        w += g[0]
        prev = ch
    return w * k + tracking * max(len(s) - 1, 0)


def wrap(s, font, size, max_w, tracking=0.0):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width(trial, font, size, tracking) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def ellipsize(s, font, size, max_w):
    if text_width(s, font, size) <= max_w:
        return s
    while s and text_width(s + "…", font, size) > max_w:
        s = s[:-1]
    return s.rstrip() + "…"


class Svg:
    def __init__(self, w, h, theme, title):
        self.w, self.h = w, h
        self.t = THEMES[theme]
        self.theme = theme
        self.title = title
        self.glyphs = {}
        self.icons = set()
        self.defs = []
        self.css = []
        self.parts = []

    def add(self, *markup):
        self.parts.extend(markup)

    def text(self, s, x, y, font="sans", size=16, fill=None, tracking=0.0,
             anchor="start", cls="", attrs=""):
        """Lay out `s` with baseline at y; returns a <g> of <use> glyphs."""
        f = FONTS[font]
        k = size / f["upm"]
        if anchor != "start":
            w = text_width(s, font, size, tracking)
            x -= w if anchor == "end" else w / 2
        pid = FONT_ID[font]
        uses = []
        pen = 0.0
        prev = None
        track_u = tracking / k
        for ch in s:
            g = f["glyphs"].get(ch) or f["glyphs"]["?"]
            if prev is not None:
                pen += f["kern"].get(prev + ch, 0) + track_u
            if ch != " " and g[1]:
                gid = f"{pid}{ord(ch):x}"
                self.glyphs[gid] = g[1]
                uses.append(f'<use href="#{gid}" x="{round(pen)}"/>' if pen else f'<use href="#{gid}"/>')
            pen += g[0]
            prev = ch
        fill_attr = f' fill="{fill}"' if fill else ""
        cls_attr = f' class="{cls}"' if cls else ""
        return (f'<g transform="translate({f1(x)} {f1(y)}) scale({k:.5f} {-k:.5f})"'
                f'{fill_attr}{cls_attr}{(" " + attrs) if attrs else ""}>{"".join(uses)}</g>')

    def icon(self, slug, x, y, size, fill=None, attrs=""):
        """simple-icons glyph (24x24 grid) with its top-left at (x, y)."""
        self.icons.add(slug)
        fill_attr = f' fill="{fill}"' if fill else ""
        return (f'<use href="#i-{slug}" transform="translate({f1(x)} {f1(y)}) scale({size / 24:.4f})"'
                f'{fill_attr}{(" " + attrs) if attrs else ""}/>')

    def panel(self, rx=16, inset=0.5, fill=None, stroke=None):
        return (f'<rect x="{inset}" y="{inset}" width="{self.w - 2 * inset}" height="{self.h - 2 * inset}" '
                f'rx="{rx}" fill="{fill or self.t["panel"]}" stroke="{stroke or self.t["border"]}"/>')

    def render(self):
        defs = [f'<path id="{gid}" d="{d}" pathLength="1"/>' for gid, d in sorted(self.glyphs.items())]
        defs += [f'<path id="i-{slug}" d="{ICONS[slug]}"/>' for slug in sorted(self.icons)]
        defs += self.defs
        css = "".join(self.css)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{self.title}">'
            f"<title>{self.title}</title>"
            f'<defs>{"".join(defs)}</defs>'
            + (f"<style>{css}</style>" if css else "")
            + "".join(self.parts)
            + "</svg>\n"
        )


def ease_out(t):
    return 1 - (1 - t) ** 3


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smoothstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
