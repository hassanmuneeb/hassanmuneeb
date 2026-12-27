"""Render the contribution calendar as an on-brand SVG.

Usage: python contributions.py <login> <out.svg>
Runs on a schedule from .github/workflows/contributions.yml.

Reads the same calendar github.com shows on the profile page. The GraphQL API is
not used on purpose: it buckets some activity onto different days and returns a
different total, so the two graphs would disagree.
"""
import datetime as dt
import html
import re
import sys
import urllib.request

LOGIN, OUT = sys.argv[1], sys.argv[2]

req = urllib.request.Request(
    f"https://github.com/users/{LOGIN}/contributions",
    headers={"User-Agent": "Mozilla/5.0 (profile-graph)", "X-Requested-With": "XMLHttpRequest", "Accept-Language": "en"},
)
page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
tips = {i: html.unescape(t).strip() for i, t in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)<', page)}
days = []
for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
    attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
    if "data-date" not in attr:
        continue
    m = re.match(r"(No|[\d,]+) contributions? on ", tips.get(attr["id"], ""))
    if not m:
        sys.exit(f"No readable count for {attr['data-date']}; keeping the existing graph.")
    days.append({
        "date": attr["data-date"],
        "contributionCount": 0 if m[1] == "No" else int(m[1].replace(",", "")),
        "contributionLevel": LEVELS[int(attr["data-level"])],
    })
days.sort(key=lambda d: d["date"])

# Never publish numbers that disagree with GitHub's own headline.
headline = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
total = sum(d["contributionCount"] for d in days)
if not headline or int(headline[1].replace(",", "")) != total or len(days) < 350:
    sys.exit(f"Parsed {total} over {len(days)} days but GitHub shows {headline and headline[1]}; keeping the existing graph.")

weeks = []
for d in days:
    if not weeks or dt.date.fromisoformat(d["date"]).weekday() == 6:  # Sunday starts a column
        weeks.append({"contributionDays": []})
    weeks[-1]["contributionDays"].append(d)
cal = {"totalContributions": total, "weeks": weeks}

# streaks
longest = run = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    longest = max(longest, run)
current = 0
tail = days[:-1] if days and days[-1]["contributionCount"] == 0 else days
for d in reversed(tail):
    if not d["contributionCount"]:
        break
    current += 1
best = max(days, key=lambda d: d["contributionCount"])
bd = dt.date.fromisoformat(best["date"])
best_date = f"{bd.strftime('%b')} {bd.day}"
active = sum(1 for d in days if d["contributionCount"])
updated = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %d, %Y")

LEVEL = {
    "NONE": "#211b17",
    "FIRST_QUARTILE": "#4a3322",
    "SECOND_QUARTILE": "#7a4e2c",
    "THIRD_QUARTILE": "#b5783f",
    "FOURTH_QUARTILE": "#e8b77d",
}

CELL = 12
STEP = 15.4  # 53 weeks across an 880px canvas
GX, GY = 32, 126
W, H = 880, 348
ROWS_END = GY + 7 * STEP

cells, months = [], []
last_month = None
for wi, w in enumerate(weeks):
    for d in w["contributionDays"]:
        date = dt.date.fromisoformat(d["date"])
        wd = (date.weekday() + 1) % 7  # Sunday = 0
        x, y = GX + wi * STEP, GY + wd * STEP
        cells.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="3" fill="{LEVEL[d["contributionLevel"]]}" '
            f'style="animation-delay:{wi * 0.018:.3f}s"><title>{d["contributionCount"]} on {d["date"]}</title></rect>'
        )
    first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
    if first.month != last_month and first.day <= 7 and wi < len(weeks) - 2:
        months.append(f'<text class="m" x="{GX + wi * STEP:.1f}" y="{GY - 12}">{first.strftime("%b").upper()}</text>')
        last_month = first.month

# stats row + legend
SY = ROWS_END + 66
cols = [
    (f"{longest}<tspan font-size='16' fill='#a39382'> days</tspan>", "LONGEST STREAK"),
    (f"{active}<tspan font-size='16' fill='#a39382'> days</tspan>", "ACTIVE DAYS"),
    (f"{best['contributionCount']}<tspan font-size='16' fill='#a39382'> on {best_date}</tspan>", "BEST DAY"),
]
stats = "".join(
    f'<text class="v" x="{GX + i * 190}" y="{SY:.0f}">{v}</text><text class="m" x="{GX + i * 190}" y="{SY + 24:.0f}">{l}</text>'
    for i, (v, l) in enumerate(cols))
LX = W - 32 - 262
legend = [f'<text class="m" x="{LX}" y="{SY - 6:.0f}">DECAF</text>']
for i, c in enumerate(LEVEL.values()):
    legend.append(f'<rect x="{LX + 56 + i * 18}" y="{SY - 17:.0f}" width="14" height="14" rx="3" fill="{c}"/>')
legend.append(f'<text class="m" x="{LX + 56 + 5 * 18 + 8}" y="{SY - 6:.0f}">DOUBLE SHOT</text>')

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">{cal["totalContributions"]:,} contributions in the last year. Longest streak {longest} days, {active} active days, best day {best['contributionCount']} on {best_date}.</title>
<style>
  .serif {{ font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif; }}
  .m {{ font-family: 'SF Mono', 'JetBrains Mono', Consolas, Menlo, monospace; font-size: 12px; fill: #8c7b6b; letter-spacing: 1.1px; }}
  .v {{ font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif; font-size: 30px; fill: #f2e8da; }}
  rect[style] {{ opacity: 0; animation: in .5s ease-out forwards; }}
  @keyframes in {{ to {{ opacity: 1; }} }}
</style>
<rect width="{W}" height="{H}" rx="18" fill="#15110f"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#2f2721"/>
<text class="m" x="{GX}" y="42" style="fill:#d9a066;font-size:13px">ACTIVITY · LAST 12 MONTHS</text>
<text class="m" x="{W - 32}" y="42" text-anchor="end">UPDATED {updated.upper()}</text>
<text class="serif" x="{GX}" y="82" font-size="28" fill="#f2e8da">{cal["totalContributions"]:,} contributions <tspan font-style="italic" fill="#a39382">brewed in the last year</tspan></text>
{''.join(months)}
{''.join(cells)}
<line x1="{GX}" y1="{ROWS_END + 16:.0f}" x2="{W - 32}" y2="{ROWS_END + 16:.0f}" stroke="#2f2721"/>
{stats}
{''.join(legend)}
</svg>
"""

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(svg)
print(f"wrote {OUT}: total={cal['totalContributions']} longest={longest} current={current} active={active} best={best['contributionCount']}")
