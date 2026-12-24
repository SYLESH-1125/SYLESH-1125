"""Write the current profile view and follower counts into assets/counters/*.svg."""
import json
import os
import re
import urllib.request
from pathlib import Path

USER = "SYLESH-1125"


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


def write(name, value):
    path = Path("assets/counters") / f"{name}.svg"
    svg, changed = re.subn(r'(<text id="count"[^>]*>)[^<]*', rf"\g<1>{value}", path.read_text(encoding="utf-8"))
    if changed != 1:
        raise SystemExit(f"count text not found in {path}")
    path.write_text(svg, encoding="utf-8")
    print(f"{name}: {value}")


write("profile-views", views())
write("followers", followers())
