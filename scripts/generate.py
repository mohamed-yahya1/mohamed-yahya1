"""Builds assets/stats.svg, languages.svg, streak.svg from your real GitHub data.
Pure stdlib. Env: GH_TOKEN (required), GH_USER. Set MOCK=1 to test offline."""
import os, json, math, urllib.request, datetime as dt
from collections import Counter
from pathlib import Path

USER = os.environ.get("GH_USER", "mohamed-yahya1")
TOKEN = os.environ.get("GH_TOKEN")
OUT = Path(__file__).resolve().parent.parent / "assets"
REDS = ["#2a0f12", "#5c1519", "#8f1d22", "#c62828", "#ff4d4d"]
LANG_COLORS = ["#ff4d4d", "#c62828", "#8f1d22", "#5c1519", "#3a3a3a"]
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

QUERY = """
query($login:String!){ user(login:$login){
  followers{totalCount}
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } }
  repositories(ownerAffiliations:OWNER,isFork:false,first:100){
    totalCount
    nodes{ stargazerCount languages(first:6,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name} } } } }
}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-readme"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    cc = u["contributionsCollection"]
    langs = Counter()
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
    days = [(d["date"], d["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return dict(commits=cc["totalCommitContributions"], prs=cc["totalPullRequestContributions"],
                issues=cc["totalIssueContributions"],
                stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
                repos=u["repositories"]["totalCount"], langs=langs, days=days)

def mock():
    import random
    random.seed(4)
    start = dt.date.today() - dt.timedelta(days=364)
    days = [((start + dt.timedelta(d)).isoformat(), random.choice([0, 0, 1, 2, 4, 7])) for d in range(365)]
    return dict(commits=412, prs=38, issues=9, stars=21, repos=17,
                langs=Counter({"JavaScript": 500, "TypeScript": 320, "Python": 150, "HTML": 90, "CSS": 40}),
                days=days)

def wrap(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}"><rect width="{w}" height="{h}" rx="6" fill="#0d1117"/>{body}</svg>')

def text(x, y, s, size=12, fill="#8b949e", anchor="start", weight="normal"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{s}</text>')

def stats_svg(d):
    items = [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]),
             ("stars", d["stars"]), ("repos", d["repos"])]
    mx = max(v for _, v in items) or 1
    S, G, ROWS, base = 14, 3, 10, 205
    b = ""
    for i, (name, v) in enumerate(items):
        x = 28 + i * 66
        n = max(1, round(ROWS * math.log1p(v) / math.log1p(mx))) if v else 0
        for r in range(n):
            y = base - (r + 1) * (S + G)
            col = REDS[min(4, 1 + r * 4 // ROWS)]
            b += f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{col}"/>'
        b += text(x + S / 2, base - n * (S + G) - 6, f"{v:,}", 12, "#e6edf3", "middle", "bold")
        b += text(x + S / 2, base + 18, name, 11, "#8b949e", "middle")
    return wrap(370, 240, b)

def langs_svg(d):
    tot = sum(d["langs"].values()) or 1
    top = d["langs"].most_common(4)
    pcts = [round(v * 100 / tot) for _, v in top]
    other = max(0, 100 - sum(pcts))
    rows = [(n, p) for (n, _), p in zip(top, pcts)] + ([("Other", other)] if other else [])
    cells = []
    for i, (_, p) in enumerate(rows):
        cells += [i] * p
    cells = (cells + [len(rows) - 1] * 100)[:100]
    S, G = 14, 3
    b = ""
    for k, ci in enumerate(cells):
        x, y = 20 + (k % 10) * (S + G), 20 + (k // 10) * (S + G)
        b += f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{LANG_COLORS[ci]}"/>'
    for i, (n, p) in enumerate(rows):
        y = 40 + i * 28
        b += f'<rect x="210" y="{y-11}" width="12" height="12" fill="{LANG_COLORS[i]}"/>'
        b += text(230, y, f"{n}", 12, "#e6edf3") + text(350, y, f"{p}%", 12, "#8b949e", "end")
    return wrap(370, 195, b)

def streaks(days):
    days = sorted(days)
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur = 0
    seq = days[:-1] if days and days[-1][1] == 0 else days   # today may not be counted yet
    for _, c in reversed(seq):
        if c: cur += 1
        else: break
    return cur, longest

def streak_svg(d):
    days = d["days"][-26 * 7:]
    mx = max((c for _, c in days), default=1) or 1
    S, G = 11, 3
    b = ""
    for i, (_, c) in enumerate(days):
        lvl = 0 if c == 0 else min(4, 1 + int(3 * (c - 1) / max(1, mx - 1) + 0.0001))
        x, y = 20 + (i // 7) * (S + G), 20 + (i % 7) * (S + G)
        b += f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{REDS[lvl]}"/>'
    cur, lon = streaks(d["days"])
    b += text(420, 58, f"{cur}", 34, "#ff4d4d", weight="bold") + text(420, 76, "current streak (days)", 11)
    b += text(420, 112, f"{lon}", 22, "#e6edf3", weight="bold") + text(420, 128, "longest streak", 11)
    return wrap(600, 140, b)

if __name__ == "__main__":
    d = mock() if os.environ.get("MOCK") else fetch()
    OUT.mkdir(exist_ok=True)
    (OUT / "stats.svg").write_text(stats_svg(d))
    (OUT / "languages.svg").write_text(langs_svg(d))
    (OUT / "streak.svg").write_text(streak_svg(d))
    print("ok")
