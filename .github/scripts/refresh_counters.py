"""Write the current profile view and follower counts into the terminal block in README.md."""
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
    path = Path("README.md")
    text = path.read_bytes().decode("utf-8")
    # a line such as "  232 views" or "   34 <a href=...>followers</a>"
    line = re.compile(rf"^ *[\d,]+ (?=(?:<a [^>]*>)?{name}(?:</a>)?\r?$)", re.M)
    text, changed = line.subn(f"{value:>5} ", text)
    if changed != 1:
        raise SystemExit(f"expected one {name} line in {path}, found {changed}")
    path.write_bytes(text.encode("utf-8"))
    print(f"{name}: {value}")


write("views", views())
write("followers", followers())
