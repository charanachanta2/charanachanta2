"""Writes langs.svg: your top languages by bytes across your own (non-fork) repos.
Needs env GH_TOKEN. Run locally: GH_TOKEN=xxxx python scripts/update_langs.py"""
import os, json, pathlib, urllib.request
USER = os.environ.get("GH_USER", "charanachanta2")
OUT = pathlib.Path(__file__).resolve().parent.parent / "langs.svg"
def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Authorization": "bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json"})
    return json.load(urllib.request.urlopen(req))
def collect():
    tot, repos, page = {}, [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100: break
        page += 1
    for r in repos:
        if r["fork"]: continue
        for k, v in api(f"/repos/{USER}/{r['name']}/languages").items(): tot[k] = tot.get(k, 0) + v
    return tot
COL = ["#2f4bff", "#5b73ff", "#8a9bff", "#b0bcff", "#cfd6ff", "#e4e8ff"]
def render(tot):
    items = sorted(tot.items(), key=lambda kv: -kv[1])[:6]; s = sum(v for _, v in items) or 1
    W, bar_y, H = 620, 46, 46 + 14 + ((len(items) + 1) // 2) * 24 + 14
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Top languages">',
           '<style>text{font:13px ui-monospace,SFMono-Regular,Menlo,monospace;fill:#24292f}.m{fill:#6e7781}@media(prefers-color-scheme:dark){text{fill:#e6edf3}.m{fill:#8b949e}}</style>',
           '<text x="0" y="20" style="font-weight:700;font-size:15px">top languages</text><text class="m" x="0" y="36" style="font-size:11px">by bytes of code, own repos</text>',
           '<clipPath id="c"><rect x="0" y="46" width="620" height="10" rx="5"/></clipPath><g clip-path="url(#c)">']
    x = 0
    for i, (k, v) in enumerate(items):
        w = v / s * W; out.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{w + .5:.1f}" height="10" fill="{COL[i]}"/>'); x += w
    out.append("</g>")
    for i, (k, v) in enumerate(items):
        cx = (i % 2) * 310; cy = bar_y + 34 + (i // 2) * 24
        out.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{COL[i]}"/><text x="{cx + 18}" y="{cy}">{k}</text><text class="m" x="{cx + 200}" y="{cy}">{v / s * 100:.1f}%</text>')
    out.append("</svg>"); return "\n".join(out)
if __name__ == "__main__":
    OUT.write_text(render(collect())); print("langs.svg written")
