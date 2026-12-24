"""Redraw the towers of a skyline picture from GitHub's contribution calendar.

usage: draw_skyline.py <year> <calendar.json> <template.svg> <output.svg>

calendar.json is the GraphQL answer for user.contributionsCollection over that
year. The template supplies the sky, the board and one tile per day; only the
towers are redrawn. Anything unexpected in the data stops the script before it
writes, so the last good picture stays in place.
"""
import json
import math
import random
import re
import sys

year, calendar_file, template, output = sys.argv[1:5]

# up to this many contributions: right face, left face, top face
TIERS = [
    (3, "#6E5420", "#4A3818", "#8A6A28"),
    (7, "#8A6A28", "#6E5420", "#C9A24A"),
    (11, "#C9A24A", "#8A6A28", "#D4AF37"),
    (math.inf, "#D4AF37", "#C9A24A", "#F3E6C4"),
]
EMPTY = ("#141210", "#0A0A0B", "#1E1B12")
TALLEST, HALF_W, HALF_D = 144, 12.125, 7

with open(calendar_file, encoding="utf8") as f:
    calendar = json.load(f)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = {
    d["date"]: d["contributionCount"]
    for w in calendar["weeks"]
    for d in w["contributionDays"]
    if d["date"].startswith(year)
}
if not days or sum(days.values()) != calendar["totalContributions"] or not any(days.values()):
    sys.exit(f"calendar for {year} is empty or does not add up, picture left alone")

with open(template, encoding="utf8", newline="") as f:
    svg = f.read()
start = svg.index('<g class="city">') + len('<g class="city">')
end = svg.index("</g>", start)
best = max(days.values())
rng = random.Random(int(year))  # same data gives the same picture, so quiet days make no commit


def face(colour, *points):
    return f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in points)}" fill="{colour}"'


city, drawn = [], 0
for tile in re.split(r"(?<=</title></polygon>)", svg[start:end]):
    date = re.search(r"<title>\d+ on ([\d-]+)</title>", tile)
    if not date:
        continue
    date = date[1]
    # a tile ends with its right, left and top faces; the right face's second
    # point is the tile's front corner on the ground
    x, y = map(float, re.findall(r'points="([^"]+)"', tile)[-3].split()[1].split(","))
    n = days.get(date, 0)
    drawn += n
    h = max(6, TALLEST * math.sqrt(n / best)) if n else 1.5
    right, left, top = next(t[1:] for t in TIERS if n <= t[0]) if n else EMPTY
    w, d = HALF_W, HALF_D
    city += [
        face(right, (x + w, y - d), (x, y), (x, y - h), (x + w, y - d - h)) + "/>",
        face(left, (x - w, y - d), (x, y), (x, y - h), (x - w, y - d - h)) + "/>",
        face(top, (x, y - h - 2 * d), (x + w, y - h - d), (x, y - h), (x - w, y - h - d))
        + f"><title>{n} on {date}</title></polygon>",
    ]
    if n > 11 and h > 36:  # lit windows on the busiest days
        for row in range(int((h - 14) // 13)):
            for dx in (3.2, 7.6):
                if rng.random() < 0.72:
                    flicker = f'flicker {rng.choice("bc")}' if rng.random() < 0.35 else ""
                    city.append(
                        f'<rect class="{flicker}" x="{x + dx:.2f}" y="{y - 12 - 13 * row - dx * 0.577:.2f}"'
                        f' width="1.4" height="1.8" fill="{rng.choice(("#F3E6C4", "#FFF3CF"))}"'
                        f' style="animation-delay:-{rng.uniform(0, 6):.1f}s"/>'
                    )

if drawn != sum(days.values()):
    sys.exit(f"drew {drawn} of {sum(days.values())} contributions, template does not match {year}")

with open(output, "w", encoding="utf8", newline="") as f:
    f.write(svg[:start] + "".join(city) + svg[end:])
print(f"{year}: {drawn} contributions, best day {best}")
