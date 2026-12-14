"""Render the profile SVGs into ../assets, light and dark.

    GITHUB_TOKEN=$(gh auth token) python scripts/build.py
    python scripts/build.py --data cache.json     # offline, from a saved fetch
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import data  # noqa: E402
import parts  # noqa: E402
import scene  # noqa: E402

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=pathlib.Path, help="use a saved data.fetch() JSON instead of the network")
    ap.add_argument("--save", type=pathlib.Path, help="write the fetched data here")
    args = ap.parse_args()

    d = json.loads(args.data.read_text()) if args.data else data.fetch()
    if args.save:
        args.save.write_text(json.dumps(d))
    gh = d["github"]

    OUT.mkdir(exist_ok=True)
    written = []

    def write(name, svg):
        (OUT / name).write_text(svg)
        written.append((name, len(svg.encode())))

    for theme in ("light", "dark"):
        write(f"banner-{theme}.svg", scene.build(theme))
        write(f"footer-{theme}.svg", scene.footer(theme))
        for i, (key, icon, label) in enumerate(SOCIALS):
            write(f"social-{key}-{theme}.svg", parts.pill(theme, icon, label, i))
        for key, title in (("projects", "Projects"), ("tools", "Tools")):
            write(f"h-{key}-{theme}.svg", parts.heading(theme, title))
        for i, name in enumerate(FEATURED):
            write(f"repo-{name.lower()}-{theme}.svg", parts.project_card(theme, gh["repos"][name], i))
        write(f"tools-{theme}.svg", parts.tools(theme))

    total = sum(n for _, n in written)
    print(f"{len(written)} files, {total // 1024} KB total; largest: "
          + ", ".join(f"{n} {b // 1024}KB" for n, b in sorted(written, key=lambda w: -w[1])[:4]))


if __name__ == "__main__":
    main()
