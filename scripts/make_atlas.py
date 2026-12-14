"""Build scripts/atlas.json: glyph outlines, kerning and brand icons.

Dev-only. The daily build (build.py) is stdlib-only and reads the atlas, so
every SVG renders text as plain paths: no web fonts, identical on every OS,
and nothing for GitHub's image proxy CSP to block.

    uv pip install fonttools uharfbuzz
    python make_atlas.py --fonts <dir with the .ttf files> --icons <dir of simple-icons .svg>

Fonts (SIL Open Font License): Instrument Serif, IBM Plex Mono, IBM Plex Sans.
Icons: simple-icons (CC0).
"""

import argparse
import json
import pathlib
import re

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = pathlib.Path(__file__).parent

FONTS = {
    # key: (file, variable-axis instance or None, kerning?)
    "serif": ("InstrumentSerif-Regular.ttf", None, True),
    "serif-i": ("InstrumentSerif-Italic.ttf", None, True),
    "mono": ("IBMPlexMono-Regular.ttf", None, False),
    "mono-m": ("IBMPlexMono-Medium.ttf", None, False),
    "sans": ("IBMPlexSans[wdth,wght].ttf", {"wght": 400, "wdth": 100}, True),
    "sans-m": ("IBMPlexSans[wdth,wght].ttf", {"wght": 500, "wdth": 100}, True),
}

CHARS = "".join(chr(c) for c in range(32, 127)) + "—–·→↗←↑↓•…’‘“”×°▸■●★"

ICONS = [
    "instagram", "x", "youtube", "gmail", "gitlab", "github",
    "c", "cplusplus", "python", "go", "openjdk", "dart", "typescript",
    "javascript", "gnubash", "lua", "linux", "archlinux", "kalilinux",
    "wireshark", "burpsuite", "metasploit", "snort", "docker", "qemu",
    "git", "qt", "cmake", "neovim",
]


def font_entry(path, axes, kern):
    tt = TTFont(path)
    if axes:
        tt = instancer.instantiateVariableFont(tt, axes)
    upm = tt["head"].unitsPerEm
    cmap = tt.getBestCmap()
    gs = tt.getGlyphSet()
    hmtx = tt["hmtx"]
    glyphs = {}
    for ch in CHARS:
        name = cmap.get(ord(ch))
        if name is None:
            continue
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[name].draw(TransformPen(pen, (1, 0, 0, 1, 0, 0)))
        glyphs[ch] = [hmtx[name][0], pen.getCommands()]

    kerning = {}
    if kern:
        # Shape every pair once with HarfBuzz and keep the GPOS adjustment.
        tmp = HERE / ".atlas-tmp.ttf"
        tt.save(tmp)
        face = hb.Face(tmp.read_bytes())
        tmp.unlink()
        hbfont = hb.Font(face)
        printable = [c for c in glyphs if c != " "]
        for a in printable:
            for b in printable:
                buf = hb.Buffer()
                buf.add_str(a + b)
                buf.guess_segment_properties()
                hb.shape(hbfont, buf, {"liga": False, "kern": True})
                pos = buf.glyph_positions
                if len(pos) == 2:
                    delta = pos[0].x_advance - glyphs[a][0]
                    if delta:
                        kerning[a + b] = delta

    os2 = tt["OS/2"]
    return {
        "upm": upm,
        "asc": os2.sTypoAscender,
        "desc": os2.sTypoDescender,
        "cap": getattr(os2, "sCapHeight", 0),
        "x": getattr(os2, "sxHeight", 0),
        "glyphs": glyphs,
        "kern": kerning,
    }


def icon_entry(path):
    svg = path.read_text()
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", required=True, type=pathlib.Path)
    ap.add_argument("--icons", required=True, type=pathlib.Path)
    args = ap.parse_args()

    atlas = {"fonts": {}, "icons": {}}
    for key, (file, axes, kern) in FONTS.items():
        atlas["fonts"][key] = font_entry(args.fonts / file, axes, kern)
        f = atlas["fonts"][key]
        print(f"{key:8} {len(f['glyphs'])} glyphs, {len(f['kern'])} kern pairs")
    for slug in ICONS:
        atlas["icons"][slug] = icon_entry(args.icons / f"{slug}.svg")
    out = HERE / "atlas.json"
    out.write_text(json.dumps(atlas, separators=(",", ":"), ensure_ascii=False))
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
