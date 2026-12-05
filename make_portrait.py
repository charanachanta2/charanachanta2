"""Turn scripts/portrait.webp into portrait.svg: a colour stipple (dot) portrait.
Run:  python scripts/make_portrait.py        (needs: pip install pillow)"""
import sys, pathlib
from collections import defaultdict
from PIL import Image
root = pathlib.Path(__file__).resolve().parent
im = Image.open(root / "portrait.webp").convert("RGBA")
W, H = im.size
S = 3                     # dot pitch in source pixels (smaller = denser, bigger file)
px = im.load()
groups = defaultdict(list)
for row, y in enumerate(range(0, H, S)):
    for x in range(0, W, S):
        xx = x + (S / 2 if row & 1 else 0)      # offset every other row like the website
        if xx >= W: continue
        r, g, b, a = px[int(xx), y]
        if a < 130: continue
        lum = (r * .3 + g * .59 + b * .11) / 255
        rad = round(S * (.34 + (1 - lum) * .2) * 2, 1)   # dot diameter, darker = bigger
        q = lambda v: min(255, (v >> 3 << 3) + 4)          # quantise colour so dots share a path
        groups[(f"#{q(r):02x}{q(g):02x}{q(b):02x}", rad)].append((round(xx, 1), y))
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Dot portrait of Charan Achanta">',
       '<style>@media(prefers-color-scheme:dark){#p{filter:brightness(1.7) saturate(1.2)}}@keyframes b{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}#p{animation:b 6s ease-in-out infinite}</style>',
       '<g id="p" stroke-linecap="round" fill="none">']
for (col, rad), pts in sorted(groups.items()):
    d = "".join(f"M{x:g} {y}h.01" for x, y in pts)
    out.append(f'<path stroke="{col}" stroke-width="{rad}" d="{d}"/>')
out.append("</g></svg>")
(root.parent / "portrait.svg").write_text("\n".join(out))
print("dots:", sum(len(v) for v in groups.values()), "paths:", len(groups))
