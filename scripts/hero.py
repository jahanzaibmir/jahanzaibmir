"""Hero banner: drawn-in serif name, rotating phrase ticker, 3D wireframe globe."""

from globe import Globe
from svgkit import Svg, f1, text_width

W, H = 1200, 500

PHRASES = [
    "dissecting packets upstream in Wireshark",
    "writing a 64-bit kernel in C and assembly",
    "building honeypots that log every move",
    "breaking things, then writing the fix",
]

NODES = {
    "ash": (39.0, -77.5), "sjc": (37.3, -121.9), "gru": (-23.5, -46.6),
    "lon": (51.5, -0.1), "fra": (50.1, 8.7), "jnb": (-26.2, 28.0),
    "bom": (19.1, 72.9), "sin": (1.35, 103.8), "nrt": (35.7, 139.7),
    "syd": (-33.9, 151.2), "dxb": (25.2, 55.3),
}
ARCS = [
    ("ash", "fra"), ("lon", "ash"), ("fra", "dxb"), ("dxb", "bom"),
    ("bom", "sin"), ("sin", "nrt"), ("nrt", "sjc"), ("sjc", "ash"),
    ("ash", "gru"), ("lon", "jnb"), ("sin", "syd"), ("gru", "jnb"),
]


def build(theme):
    s = Svg(W, H, theme, "Jahanzaib Ashraf Mir — cybersecurity engineer and researcher")
    t = s.t
    ink, ink2, ink3, acc = t["ink"], t["ink2"], t["ink3"], t["accent"]
    g = Globe(905, 262, 168)
    P = g.period
    light = theme == "light"

    s.css.append(f"""
.rule{{stroke-dasharray:1 1;stroke-dashoffset:1;animation:draw 1.6s cubic-bezier(.6,0,.2,1) .1s forwards}}
.nm{{fill:{ink};fill-opacity:0;stroke:{ink};stroke-dasharray:1 1;stroke-dashoffset:1;
  animation:draw 2.4s cubic-bezier(.55,.05,.25,1) .3s forwards,fillin 1s ease 2.1s forwards}}
.nm2{{animation-delay:.75s,2.5s}}
.dot{{opacity:0;animation:fadein .5s ease 3.1s forwards}}
.fade{{opacity:0;animation:fadeup .9s ease forwards}}
.tk{{opacity:0;animation:tick {4 * len(PHRASES)}s cubic-bezier(.4,0,.2,1) infinite both}}
.pulse{{fill:none;stroke:{acc};stroke-width:2.4;stroke-linecap:round;stroke-dasharray:.07 1.3;
  stroke-dashoffset:.07;animation:travel 3.2s cubic-bezier(.45,0,.55,1) infinite}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 2.8s ease-out infinite}}
.globe{{opacity:0;animation:fadein 1.4s ease .2s forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes fillin{{to{{fill-opacity:1;stroke-opacity:0}}}}
@keyframes fadein{{to{{opacity:1}}}}
@keyframes fadeup{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes tick{{0%{{opacity:0;transform:translateY(16px)}}4%,21%{{opacity:1;transform:none}}
  25%,100%{{opacity:0;transform:translateY(-16px)}}}}
@keyframes travel{{to{{stroke-dashoffset:-1}}}}
@keyframes ring{{from{{transform:scale(.4);opacity:.9}}to{{transform:scale(2.6);opacity:0}}}}
""")

    s.defs.append(
        f'<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="1" fill="{t["faint"]}"/></pattern>'
        f'<radialGradient id="fadeR" cx="{g.cx}" cy="{g.cy}" r="330" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<mask id="gridMask"><rect width="{W}" height="{H}" fill="url(#fadeR)"/></mask>'
        f'<radialGradient id="shadow"><stop offset="0" stop-color="#000" stop-opacity="{.16 if light else .6}"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="sheen" cx="{g.cx - g.r * .35}" cy="{g.cy - g.r * .45}" r="{g.r * 1.25}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{ink}" stop-opacity="{.05 if light else .07}"/>'
        f'<stop offset="1" stop-color="{ink}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="tkClip"><rect x="56" y="414" width="620" height="40"/></clipPath>'
    )

    s.add(s.panel(rx=18, fill=t["bg"]))
    s.add(f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#gridMask)"/>')

    # Masthead.
    s.add(f'<rect x="56" y="44" width="9" height="9" fill="{acc}"/>')
    s.add(s.text("GITHUB.COM/JAHANZAIBMIR", 76, 53, "mono-m", 12, ink2, tracking=1.6))
    s.add(s.text("SECURITY  ·  NETWORKS  ·  SYSTEMS", W - 56, 53, "mono", 12, ink3, tracking=1.6, anchor="end"))
    s.add(f'<path class="rule" d="M56 76H{W - 56}" stroke="{t["border"]}" pathLength="1"/>')

    # Name, drawn as outlines then filled.
    s.add('<g class="fade" style="animation-delay:.2s">'
          + s.text("— CYBERSECURITY ENGINEER & RESEARCHER", 58, 140, "mono-m", 13, acc, tracking=2.2) + "</g>")
    sw = f'style="stroke-width:{1.1 / (108 / 1000):.1f}"'
    s.add(s.text("Jahanzaib", 52, 238, "serif", 108, cls="nm", attrs=sw))
    s.add(s.text("Ashraf Mir", 54, 334, "serif-i", 108, cls="nm nm2", attrs=sw))
    end = 54 + text_width("Ashraf Mir", "serif-i", 108)
    s.add(f'<circle class="dot" cx="{f1(end + 12)}" cy="326" r="7" fill="{acc}"/>')
    s.add('<g class="fade" style="animation-delay:1.6s">'
          + s.text("Building secure systems, from the kernel to the network.", 58, 382, "sans", 21, ink2) + "</g>")

    # Ticker.
    s.add('<g class="fade" style="animation-delay:2.2s">')
    s.add(s.text("NOW", 58, 440, "mono-m", 12, ink3, tracking=2))
    s.add(f'<path d="M98 435.5h22" stroke="{t["faint"]}"/><g clip-path="url(#tkClip)">')
    for i, p in enumerate(PHRASES):
        s.add(f'<g class="tk" style="animation-delay:{i * 4}s">' + s.text(p, 130, 441, "mono", 16, ink) + "</g>")
    s.add("</g></g>")

    # Globe.
    s.add('<g class="globe">')
    s.add(f'<ellipse cx="{g.cx}" cy="{g.cy + g.r + 34}" rx="{g.r * .85}" ry="14" fill="url(#shadow)"/>')
    s.add(f'<circle cx="{g.cx}" cy="{g.cy}" r="{g.r}" fill="url(#sheen)"/>')

    orx, ory = g.r * 1.36, g.r * .29
    ring_back = f"M{f1(orx)} 0A{f1(orx)} {f1(ory)} 0 0 0 {f1(-orx)} 0"
    ring_front = f"M{f1(orx)} 0A{f1(orx)} {f1(ory)} 0 0 1 {f1(-orx)} 0"
    orbit = f'transform="translate({g.cx} {g.cy + 6}) rotate(-14)"'
    s.add(f'<g {orbit}><path d="{ring_back}" fill="none" stroke="{ink}" stroke-opacity=".16" stroke-dasharray="2 5"/></g>')

    back, front = g.wireframe([-60, -30, 0, 30, 60])
    s.add(f'<g fill="none" stroke="{ink}" stroke-opacity="{.13 if light else .16}" stroke-dasharray="1.5 4">{back}</g>')
    s.add(f'<circle cx="{g.cx}" cy="{g.cy}" r="{g.r}" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="1.2"/>')
    s.add(f'<g fill="none" stroke="{ink}" stroke-opacity="{.42 if light else .4}">{front}</g>')

    for ai, (a, b) in enumerate(ARCS):
        ds, ops = g.arc_frames(NODES[a], NODES[b])
        s.defs.append(f'<path id="arc{ai}" d="{ds[0]}" pathLength="1"><animate attributeName="d" '
                      f'dur="{P:g}s" repeatCount="indefinite" values="{";".join(ds)}"/></path>')
        s.add(f'<g opacity="{ops[0]}"><animate attributeName="opacity" dur="{P:g}s" repeatCount="indefinite" '
              f'values="{";".join(ops)}"/>'
              f'<use href="#arc{ai}" fill="none" stroke="{acc}" stroke-opacity=".38"/>'
              f'<use href="#arc{ai}" class="pulse" style="animation-delay:-{(ai * .83) % 3.2:.2f}s"/></g>')

    for ni, ll in enumerate(NODES.values()):
        tr, ops = g.point_frames(ll)
        ring = (f'<circle class="ring" r="5" fill="none" stroke="{acc}" stroke-width="1.2" '
                f'style="animation-delay:-{(ni * .7) % 2.8:.1f}s"/>') if ni % 2 == 0 else ""
        s.add(f'<g transform="translate({tr[0]})" opacity="{ops[0]}">'
              f'<animateTransform attributeName="transform" type="translate" dur="{P:g}s" repeatCount="indefinite" values="{";".join(tr)}"/>'
              f'<animate attributeName="opacity" dur="{P:g}s" repeatCount="indefinite" values="{";".join(ops)}"/>'
              f'{ring}<circle r="3.4" fill="{t["bg"]}" stroke="{acc}" stroke-width="1.6"/></g>')

    sat = f"M{f1(orx)} 0A{f1(orx)} {f1(ory)} 0 0 1 {f1(-orx)} 0A{f1(orx)} {f1(ory)} 0 0 1 {f1(orx)} 0"
    s.add(f'<g {orbit}><path d="{ring_front}" fill="none" stroke="{ink}" stroke-opacity=".45"/>'
          f'<g><circle r="4.2" fill="{ink}"/><animateMotion dur="15s" repeatCount="indefinite" path="{sat}"/>'
          f'<animate attributeName="opacity" dur="15s" repeatCount="indefinite" values="1;1;.22;.22;1" '
          f'keyTimes="0;.47;.53;.97;1"/></g></g>')
    s.add("</g>")

    s.add(s.text("Fig. 1 — the wired world, turning at 7.5°/s", W - 56, H - 36, "serif-i", 16, ink3, anchor="end"))
    return s.render()
