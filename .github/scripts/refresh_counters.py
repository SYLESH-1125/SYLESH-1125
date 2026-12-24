"""Write the current profile view and follower counts into the terminal panel images."""
import json
import os
import re
import urllib.request
from pathlib import Path

USER = "SYLESH-1125"
PANELS = [Path("assets/term.svg"), Path("assets/term-phone.svg")]
ADVANCE = 1200  # width of one character in the units of the letter shapes


def fetch(url, **headers):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-counters", **headers})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def views():
    svg = fetch(f"https://komarev.com/ghpvc/?username={USER}&style=flat")
    numbers = re.findall(r">\s*([\d,]+)\s*</text>", svg)
    if not numbers:
        raise SystemExit("no view count in the komarev response")
    return numbers[-1].replace(",", "")


def followers():
    token = os.environ.get("GH_TOKEN")
    auth = {"Authorization": f"Bearer {token}"} if token else {}
    return str(json.loads(fetch(f"https://api.github.com/users/{USER}", **auth))["followers"])


def fill(svg, name, value, path):
    # <g id="views"> and <g id="followers"> hold one shape per digit, counted back from the right edge
    digits = f"{int(value):,}"
    shapes = "".join(
        f'<use href="#g6{ord(d):x}" x="{(i - len(digits)) * ADVANCE}"/>' for i, d in enumerate(digits)
    )
    svg, changed = re.subn(
        rf'(<g id="{name}" data-value=")\d+("[^>]*>)(?:<use [^>]*/>)+(?=</g>)', rf"\g<1>{int(value)}\g<2>{shapes}", svg
    )
    if changed != 1:
        raise SystemExit(f"expected one {name} number in {path}, found {changed}")
    return svg


counts = {"views": views(), "followers": followers()}
panels = {path: path.read_bytes().decode("utf-8") for path in PANELS}
for path in panels:
    for name, value in counts.items():
        panels[path] = fill(panels[path], name, value, path)
for path, svg in panels.items():  # only written once every number was found
    path.write_bytes(svg.encode("utf-8"))
print(counts)
