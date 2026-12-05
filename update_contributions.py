"""Fetch the last year of GitHub contributions and write contributions.svg
(total, current/longest streak and a heat-map). Needs env GH_TOKEN (the workflow supplies it).
Run locally:  GH_TOKEN=xxxx python scripts/update_contributions.py"""
import os, json, sys, pathlib, urllib.request, datetime as dt
USER = os.environ.get("GH_USER", "charanachanta2")
OUT = pathlib.Path(__file__).resolve().parent.parent / "contributions.svg"
Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions
weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [d for w in cal["weeks"] for d in w["contributionDays"]]

def streaks(days):
    today = dt.date.today().isoformat(); best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0; best = max(best, run)
    cur = 0
    for d in reversed(days):
        if d["date"] > today: continue
        if d["contributionCount"]: cur += 1
        elif d["date"] == today: continue          # today not done yet doesn't break the streak
        else: break
    return cur, best

def render(total, days):
    cur, best = streaks(days)
    mx = max([d["contributionCount"] for d in days] + [1])
    cell, gap, x0, y0 = 11, 3, 20, 92
    cols = (len(days) + 6) // 7
    W = x0 * 2 + cols * (cell + gap); H = y0 + 7 * (cell + gap) + 18
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last year">',
         '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;fill:#24292f}.m{fill:#6e7781}.n{font-size:30px;font-weight:700}'
         '.l0{fill:#ebedf0}.l1{fill:#b6c2ff}.l2{fill:#7d92ff}.l3{fill:#4a64ff}.l4{fill:#1f35c9}'
         '@media(prefers-color-scheme:dark){text{fill:#e6edf3}.m{fill:#8b949e}.l0{fill:#21262d}.l1{fill:#27348f}.l2{fill:#3a52d6}.l3{fill:#6f86ff}.l4{fill:#b9c4ff}}'
         '@keyframes f{from{opacity:0}to{opacity:1}}rect.c{animation:f .5s both}</style>',
         f'<text class="n" x="{x0}" y="42">{total:,}</text><text class="m" x="{x0}" y="62" font-size="12">contributions in the last year</text>',
         f'<text class="n" x="{W//2-20}" y="42">{cur}</text><text class="m" x="{W//2-20}" y="62" font-size="12">current streak (days)</text>',
         f'<text class="n" x="{W-190}" y="42">{best}</text><text class="m" x="{W-190}" y="62" font-size="12">longest streak (days)</text>']
    for i, d in enumerate(days):
        c = d["contributionCount"]; lv = 0 if c == 0 else 1 + min(3, int(c / mx * 4 - 1e-9))
        x = x0 + (i // 7) * (cell + gap); y = y0 + (i % 7) * (cell + gap)
        s.append(f'<rect class="c l{lv}" style="animation-delay:{(i//7)*12}ms" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5"><title>{d["date"]}: {c}</title></rect>')
    s.append(f'<text class="m" x="{x0}" y="{H-4}" font-size="10">updated {dt.date.today().isoformat()}</text></svg>')
    return "\n".join(s)

if __name__ == "__main__":
    total, days = fetch()
    OUT.write_text(render(total, days)); print("total", total, "days", len(days))
