"""Writes the small section-heading SVGs (hd-*.svg). Run once: python scripts/make_headings.py"""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
HEADS = {"hd-about": "about", "hd-stack": "stack", "hd-projects": "projects",
         "hd-stats": "activity", "hd-about-this-page": "about this page"}
for f, t in HEADS.items():
    w = 620
    (root / f"{f}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="44" viewBox="0 0 {w} 44" role="img" aria-label="{t}">
<style>text{{font:600 15px ui-monospace,SFMono-Regular,Menlo,monospace;fill:#24292f;letter-spacing:.5px}}.a{{fill:#2f4bff}}line{{stroke:#d0d7de}}
@media(prefers-color-scheme:dark){{text{{fill:#e6edf3}}.a{{fill:#7d92ff}}line{{stroke:#30363d}}}}</style>
<text class="a" x="0" y="28">//</text><text x="26" y="28">{t}</text><line x1="{34 + len(t) * 9}" y1="23" x2="{w}" y2="23"/></svg>''')
print("wrote", len(HEADS), "headings")
