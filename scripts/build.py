"""Render every profile SVG into ../assets, light and dark.

    GITHUB_TOKEN=$(gh auth token) python scripts/build.py
    python scripts/build.py --data cache.json     # offline, from a saved fetch
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import data  # noqa: E402
import hero  # noqa: E402
import parts  # noqa: E402
import telemetry  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"

FEATURED = ["relis", "Mirage", "Misery", "ShieldX", "snitch", "canyon-runner"]

SOCIALS = [
    ("website", "web", "Website"),
    ("linkedin", "linkedin", "LinkedIn"),
    ("x", "x", "X"),
    ("gitlab", "gitlab", "GitLab"),
    ("instagram", "instagram", "Instagram"),
    ("youtube", "youtube", "YouTube"),
    ("email", "gmail", "Email"),
]

HEADERS = {
    "about": ("01", "About", "The short", "version", "~/whoami"),
    "work": ("02", "Selected work", "Things I've", "built", "github.com/jahanzaibmir"),
    "oss": ("03", "Open source", "Upstream,", "merged", "gitlab.com/wireshark/wireshark"),
    "tools": ("04", "Toolchain", "Tools of the", "trade", "languages · systems · security"),
    "stats": ("05", "Telemetry", "By the", "numbers", "live from the GitHub API"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=pathlib.Path, help="use a saved data.fetch() JSON instead of the network")
    ap.add_argument("--save", type=pathlib.Path, help="write the fetched data here")
    args = ap.parse_args()

    d = json.loads(args.data.read_text()) if args.data else data.fetch()
    if args.save:
        args.save.write_text(json.dumps(d))
    gh, ws = d["github"], d["wireshark"]

    OUT.mkdir(exist_ok=True)
    written = []

    def write(name, svg):
        (OUT / name).write_text(svg)
        written.append((name, len(svg.encode())))

    for theme in ("light", "dark"):
        write(f"hero-{theme}.svg", hero.build(theme))
        for key, (num, kicker, roman, italic, note) in HEADERS.items():
            write(f"h-{key}-{theme}.svg", parts.header(theme, num, kicker, roman, italic, note))
        for key, icon, label in SOCIALS:
            write(f"social-{key}-{theme}.svg", parts.pill(theme, icon, label))
        write(f"terminal-{theme}.svg", parts.terminal(theme, ws["commits"]))
        for i, name in enumerate(FEATURED, 1):
            write(f"repo-{name.lower()}-{theme}.svg", parts.project_card(theme, i, gh["repos"][name]))
        write(f"upstream-{theme}.svg", parts.upstream(theme, ws["mrs"], ws["commits"]))
        write(f"toolchain-{theme}.svg", parts.toolchain(theme))
        write(f"telemetry-{theme}.svg", telemetry.build(theme, gh, ws["commits"]))
        write(f"footer-{theme}.svg", parts.footer(theme))

    total = sum(n for _, n in written)
    big = sorted(written, key=lambda w: -w[1])[:6]
    print(f"{len(written)} files, {total // 1024} KB total; largest: "
          + ", ".join(f"{n} {b // 1024}KB" for n, b in big))


if __name__ == "__main__":
    main()
