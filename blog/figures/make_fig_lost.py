"""Generate _includes/lost-in-forest/fig-lost.html: the opening figure.

Left panel: first-person view of trees everywhere (no landmark, no way out in sight).
Right panel: what you do know, the map of the forest (a circle), with faint arrows
for the places and directions you might be in.

Run from anywhere:  python blog/figures/make_fig_lost.py
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "_includes/lost-in-forest/fig-lost.html"

W, H, HORIZON = 720, 340, 178
NEAR, FAR = "#33402D", "#E4ECDF"   # trunk colour close up / lost in the fog
LEAF_NEAR, LEAF_FAR = "#4E7D4A", "#DCE7D7"


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def pov():
    rng = random.Random(7)
    trees = []
    for _ in range(95):
        d = math.exp(rng.uniform(math.log(1.6), math.log(16)))   # distance
        trees.append((d, rng.uniform(-40, W + 40), rng.uniform(0.8, 1.25)))
    trees.sort(key=lambda t: -t[0])                               # far first

    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="First-person view: tree trunks in every direction, fading into fog">',
         '<defs><linearGradient id="lf-sky" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#C9D9C2"/><stop offset="1" stop-color="#EEF2EA"/></linearGradient>'
         '<linearGradient id="lf-ground" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#E2E9DA"/><stop offset="1" stop-color="#AFC4A2"/></linearGradient>'
         '<clipPath id="lf-clip"><rect width="720" height="340" rx="6"/></clipPath></defs>',
         '<g clip-path="url(#lf-clip)">',
         f'<rect width="{W}" height="{HORIZON}" fill="url(#lf-sky)"/>',
         f'<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#lf-ground)"/>']
    for d, x, k in trees:
        fog = 1 - math.exp(-d / 5.5)
        base = HORIZON + 230 / d
        w = 46 / d * k
        trunk, leaf = mix(NEAR, FAR, fog), mix(LEAF_NEAR, LEAF_FAR, fog)
        top = HORIZON - 520 / d                                    # where the canopy starts
        s.append(f'<ellipse cx="{x:.1f}" cy="{base:.1f}" rx="{w * 1.3:.1f}" ry="{w * .22:.1f}" fill="{trunk}" opacity=".25"/>')
        s.append(f'<path d="M{x - w / 2:.1f},{base:.1f} L{x - w * .42:.1f},{top:.1f} L{x + w * .42:.1f},{top:.1f} L{x + w / 2:.1f},{base:.1f} Z" fill="{trunk}"/>')
        # canopy: a cluster of blobs around the top of the trunk
        r = 150 / d
        for _ in range(4):
            cx, cy = x + rng.uniform(-1.1, 1.1) * r, top - rng.uniform(.1, .9) * r
            s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * rng.uniform(.75, 1.15):.1f}" fill="{leaf}"/>')
    # a few grass tufts in the foreground
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(HORIZON + 60, H)
        h = (y - HORIZON) * .07
        s.append(f'<path d="M{x - h * .6:.1f},{y:.1f} L{x - h * .2:.1f},{y - h:.1f} M{x:.1f},{y:.1f} L{x + .1:.1f},{y - h * 1.3:.1f} '
                 f'M{x + h * .6:.1f},{y:.1f} L{x + h * .3:.1f},{y - h:.1f}" stroke="#7E9A70" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    s.append('</g></svg>')
    return "\n".join(s)


def mapview():
    rng = random.Random(3)
    cx = cy = 150
    R = 118
    s = ['<svg viewBox="0 0 300 340" role="img" aria-label="Map of the forest: a circle of diameter 1. You could be anywhere in it, facing any direction.">']
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="var(--forest)" stroke="var(--edge)" stroke-width="2"/>')
    # little map-style trees
    pts = []
    while len(pts) < 70:
        x, y = rng.uniform(-R, R), rng.uniform(-R, R)
        if x * x + y * y < (R - 9) ** 2 and all((x - a) ** 2 + (y - b) ** 2 > 200 for a, b in pts):
            pts.append((x, y))
    for x, y in pts:
        s.append(f'<path d="M{cx + x:.1f},{cy + y - 5:.1f} l4,7 h-8 Z" fill="#A9C6A2"/>')
    # "you might be here, facing this way": faint arrows
    spots = []
    while len(spots) < 7:
        a, rr, th = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.uniform(.12, .62)), rng.uniform(0, 2 * math.pi)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if all((x - u) ** 2 + (y - v) ** 2 > 52 ** 2 for u, v in spots):
            spots.append((x, y))
        else:
            continue
        dx, dy = math.cos(th), math.sin(th)
        s.append(f'<g opacity=".6"><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="var(--ink)"/>'
                 f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + 24 * dx:.1f}" y2="{y + 24 * dy:.1f}" stroke="var(--ink)" stroke-width="2"/>'
                 f'<path d="M{x + 31 * dx:.1f},{y + 31 * dy:.1f} L{x + 22 * dx - 5 * dy:.1f},{y + 22 * dy + 5 * dx:.1f} '
                 f'L{x + 22 * dx + 5 * dy:.1f},{y + 22 * dy - 5 * dx:.1f} Z" fill="var(--ink)"/></g>')
    s.append(f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" style="font-size:30px;font-weight:700;fill:var(--ink);opacity:.8">?</text>')
    # diameter marker under the map
    y = cy + R + 26
    s.append(f'<line x1="{cx - R}" y1="{y}" x2="{cx + R}" y2="{y}" stroke="var(--edge)" stroke-width="1.5"/>'
             f'<line x1="{cx - R}" y1="{y - 5}" x2="{cx - R}" y2="{y + 5}" stroke="var(--edge)" stroke-width="1.5"/>'
             f'<line x1="{cx + R}" y1="{y - 5}" x2="{cx + R}" y2="{y + 5}" stroke="var(--edge)" stroke-width="1.5"/>'
             f'<text x="{cx}" y="{y + 18}" text-anchor="middle">1 km</text>')
    s.append('</svg>')
    return "\n".join(s)


HTML = """<!-- Generated by blog/figures/make_fig_lost.py. Do not edit by hand.
     Use in a post as: include lost-in-forest/fig-lost.html (optional caption="...") -->
<figure class="wide">
  <div class="row row-pov">
    <div><div class="panel-label">What you see</div>
{pov}
    </div>
    <div><div class="panel-label">What you know</div>
{map}
    </div>
  </div>
  <figcaption>{{% if include.caption %}}{{{{ include.caption }}}}{{% else %}}<b>Figure 1.</b> Left: every direction looks the same, and the edge of the
    forest is nowhere in sight. Right: you do have a map, so you know the forest is a circle one kilometre across. You just don't know where on the
    map you are, or which way you're facing: any of the arrows could be you.{{% endif %}}</figcaption>
</figure>
"""

OUT.write_text(HTML.format(pov=pov(), map=mapview()))
print("wrote", OUT)
