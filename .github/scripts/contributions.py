"""Render the contribution calendar as an on-brand SVG.

Usage: GITHUB_TOKEN=... python contributions.py <login> <out.svg>
Runs daily from .github/workflows/contributions.yml.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

LOGIN, OUT = sys.argv[1], sys.argv[2]

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
)
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
days = [d for w in weeks for d in w["contributionDays"]]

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

CELL, GAP = 14, 4
STEP = CELL + GAP
GX, GY = 40, 104
W, H = 1200, 300

cells, months = [], []
last_month = None
for wi, w in enumerate(weeks):
    for d in w["contributionDays"]:
        date = dt.date.fromisoformat(d["date"])
        wd = (date.weekday() + 1) % 7  # Sunday = 0
        x, y = GX + wi * STEP, GY + wd * STEP
        delay = round(wi * 0.018, 3)
        cells.append(
            f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3.5" fill="{LEVEL[d["contributionLevel"]]}" '
            f'style="animation-delay:{delay}s"><title>{d["contributionCount"]} on {d["date"]}</title></rect>'
        )
    first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
    if first.month != last_month and first.day <= 7 and wi < len(weeks) - 2:
        months.append(f'<text class="m" x="{GX + wi * STEP}" y="{GY - 12}">{first.strftime("%b").upper()}</text>')
        last_month = first.month

legend_x = GX
legend = [f'<text class="m" x="{legend_x}" y="{GY + 7 * STEP + 26}">DECAF</text>']
for i, c in enumerate(LEVEL.values()):
    legend.append(f'<rect x="{legend_x + 46 + i * 18}" y="{GY + 7 * STEP + 15}" width="14" height="14" rx="3.5" fill="{c}"/>')
legend.append(f'<text class="m" x="{legend_x + 46 + 5 * 18 + 6}" y="{GY + 7 * STEP + 26}">DOUBLE SHOT</text>')

SX = GX + 53 * STEP + 34  # stats column


def stat(y, value, label):
    return (f'<text class="v" x="{SX}" y="{y}">{value}</text>'
            f'<text class="m" x="{SX}" y="{y + 20}">{label}</text>')


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">{cal["totalContributions"]:,} contributions in the last year. Longest streak {longest} days, current streak {current} days.</title>
<style>
  .serif {{ font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif; }}
  .m {{ font-family: 'SF Mono', 'JetBrains Mono', Consolas, Menlo, monospace; font-size: 10.5px; fill: #8c7b6b; letter-spacing: 1.2px; }}
  .v {{ font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif; font-size: 30px; fill: #f2e8da; }}
  rect[style] {{ opacity: 0; animation: in .5s ease-out forwards; }}
  @keyframes in {{ to {{ opacity: 1; }} }}
</style>
<rect width="{W}" height="{H}" rx="18" fill="#15110f"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#2f2721"/>
<text class="m" x="{GX}" y="42" fill="#d9a066" style="fill:#d9a066">ACTIVITY · LAST 12 MONTHS</text>
<text class="serif" x="{GX}" y="74" font-size="26" fill="#f2e8da">{cal["totalContributions"]:,} contributions <tspan font-style="italic" fill="#a39382">brewed this year</tspan></text>
<text class="m" x="{W - 40}" y="42" text-anchor="end">UPDATED {updated.upper()}</text>
{''.join(months)}
{''.join(cells)}
{''.join(legend)}
<line x1="{SX - 18}" y1="{GY - 4}" x2="{SX - 18}" y2="{GY + 7 * STEP - 4}" stroke="#2f2721"/>
{stat(GY + 22, f"{longest}<tspan font-size='15' fill='#a39382'> days</tspan>", "LONGEST STREAK")}
{stat(GY + 72, f"{active}<tspan font-size='15' fill='#a39382'> days</tspan>", "ACTIVE DAYS")}
{stat(GY + 122, f"{best['contributionCount']}<tspan font-size='15' fill='#a39382'> on {best_date}</tspan>", "BEST DAY")}
</svg>
"""

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(svg)
print(f"wrote {OUT}: total={cal['totalContributions']} longest={longest} current={current} active={active} best={best['contributionCount']}")
