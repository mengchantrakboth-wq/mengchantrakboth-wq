import json, os, sys, urllib.request
from datetime import date, timedelta

USER = os.environ.get("GH_USER", "mengchantrakboth-wq")
LEVELS = {"NONE": "#21262d", "FIRST_QUARTILE": "#164c2b", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}

def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date weekday contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(str(body["errors"]))
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def text(x, y, s, size=14, fill="#8b949e", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'

def box(x, y, w, h, fill, r=12, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'

def render(cal):
    W = "#f0f6fc"
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="540" viewBox="0 0 780 540" font-family="Segoe UI,Ubuntu,Arial,sans-serif">',
         box(1, 1, 778, 538, "#161b22", 20, "#30363d"),
         text(24, 40, "Contribution Matrix", 21, W, 'font-weight="600"'),
         text(24, 66, "A year of building, learning &amp; shipping"),
         text(24, 102, USER, 15, W),
         box(682, 86, 74, 24, "#12261e"), text(719, 103, "Activity", 13, "#39d353", 'text-anchor="middle"'),
         box(24, 124, 732, 210, "#0d1117", 12, "#30363d"),
         text(40, 154, f'{cal["totalContributions"]} contributions in the last year', 16, W)]
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(text(38, 208 + row * 13, name, 11))
    last_month, last_x = None, 0
    for i, week in enumerate(cal["weeks"]):
        x = 70 + i * 12.7
        d = date.fromisoformat(week["contributionDays"][0]["date"])
        if d.month != last_month and x - last_x > 30 and (i > 0 or d.day <= 14):
            o.append(text(round(x, 1), 186, d.strftime("%b"), 11))
            last_x = x
        last_month = d.month
        for day in week["contributionDays"]:
            o.append(box(round(x, 1), 198 + day["weekday"] * 13, 10, 10, LEVELS[day["contributionLevel"]], 2))
    for x, title, sub in ((24, "Commits", "Development"), (271, "Branches", "Experimentation"), (518, "Projects", "Building")):
        o += [box(x, 356, 238, 86, "#1f252d"), text(x + 16, 394, title, 17, W, 'font-weight="600"'), text(x + 16, 420, sub)]
    o += [text(24, 474, "Less"), text(756, 474, "More", extra='text-anchor="end"')]
    for i, c in enumerate(LEVELS.values()):
        o.append(box(150 + i * 117, 462, 14, 14, c, 3))
    o.append(text(390, 515, "BUILDING SOMETHING EVERY DAY.", 16, W, 'text-anchor="middle"'))
    return "\n".join(o + ["</svg>"])

def sample():
    start = date.today() - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)
    keys, days = list(LEVELS), []
    d = start
    while d <= date.today():
        n = (d.toordinal() * 7) % 11
        days.append({"date": d.isoformat(), "weekday": (d.weekday() + 1) % 7, "contributionLevel": keys[n if n < 5 else 0]})
        d += timedelta(days=1)
    return {"totalContributions": 123, "weeks": [{"contributionDays": days[i:i + 7]} for i in range(0, len(days), 7)]}

if __name__ == "__main__":
    svg = render(sample() if "--sample" in sys.argv else fetch())
    open("contribution-matrix.svg", "w", encoding="utf-8").write(svg)
