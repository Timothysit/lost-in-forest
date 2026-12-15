"""Generate _includes/lost-in-forest/fig-overview.html: which forest shapes are solved, newly solved, or open.

Shapes only (no escape paths), coloured by status, each with a one-line answer and who found it.
Run from anywhere:  python blog/figures/make_fig_overview.py
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "_includes/lost-in-forest/fig-overview.html"
# Escape paths placed in each shape, from compute_overview_paths.py (same coordinates as SHAPES below)
PATHS = json.loads(Path(__file__).with_name("overview_paths.json").read_text())
d2r = math.radians


def regular(n, turn=0.0):
    """Regular n-gon with circumradius 1, first vertex at angle `turn` (degrees)."""
    return [(math.cos(d2r(turn + 360 * k / n)), math.sin(d2r(turn + 360 * k / n))) for k in range(n)]


def tri(a, b):
    """Triangle on a base of length 1 with base angles a (left) and b (right), in degrees."""
    x = math.tan(d2r(b)) / (math.tan(d2r(a)) + math.tan(d2r(b)))
    return [(0, 0), (1, 0), (x, x * math.tan(d2r(a)))]


SHAPES = {
    "circle": None,
    "square": [(0, 0), (1, 0), (1, 1), (0, 1)],
    "hexagon": regular(6),
    "octagon": regular(8, 22.5),
    "rect": [(0, 0), (2.2, 0), (2.2, 1), (0, 1)],
    "equi": tri(60, 60),
    "iso50": tri(50, 50),
    "gnomon": tri(36, 36),
    "thin": tri(18, 30),
    "thin_p": tri(28.5, 28.5),
    "trap": [(0, 0), (3.5, 0), (2.35, 1), (1.15, 1)],
    "306090": [(0, 0), (math.sqrt(3), 0), (0, 1)],
    "iso40": tri(40, 40),
    "scalene": tri(40, 60),
    "rhombus": [(0, 0), (1, 0), (1 + math.cos(d2r(50)), math.sin(d2r(50))), (math.cos(d2r(50)), math.sin(d2r(50)))],
    "lshape": [(0, 0), (2, 0), (2, 0.8), (0.8, 0.8), (0.8, 1.8), (0, 1.8)],
}

# Fat regular polygons: the escape walk is the longest diagonal, from a corner to the opposite corner.
PATHS["hexagon"] = [SHAPES["hexagon"][1], SHAPES["hexagon"][4]]
PATHS["octagon"] = [SHAPES["octagon"][1], SHAPES["octagon"][5]]

GROUPS = [
    ("known", "Solved before", [
        ("circle", "Circle", "A straight line, one diameter long.", "classical"),
        (("square", "hexagon", "octagon"), "Square, regular hexagon and octagon, and other &ldquo;fat&rdquo; shapes",
         "The longest diagonal: the longest straight line that fits.", "Gerriets &amp; Poole 1974"),
        ("rect", "Any rectangle", "The diagonal, or Zalgaller&rsquo;s curve once it is long.", "Zalgaller 1961; Jones &amp; Schaer 1970"),
        ("equi", "Equilateral triangle", "A zigzag, 0.982 times the side.", "Besicovitch 1965; Coulton &amp; Movshovich 2006"),
        ("iso50", "Isosceles triangles, base angles 45&deg;&ndash;60&deg;", "A Z-shaped zigzag.", "Movshovich &amp; Wetzel 2011; Movshovich 2012"),
        ("gnomon", "The golden gnomon (base angles 36&deg;)", "Seven pieces of lines and arcs.", "Temerev &amp; Doria 2026"),
    ]),
    ("new", "Solved in this work", [
        ("thin", "Thin triangles", "Zalgaller&rsquo;s curve: as hard to leave as a long rectangle of the same width.", "the two smaller angles add up to at most 55&deg;, neither over 33&deg;"),
        ("thin_p", "Slightly fatter thin triangles", "Zalgaller&rsquo;s curve with one corner cut off.", "just past that limit"),
        ("trap", "Long, symmetric trapezoids", "Zalgaller&rsquo;s curve again.", "a whole family, plus 19 other shapes"),
    ]),
    ("open", "Still open", [
        ("306090", "The 30&deg;&ndash;60&deg;&ndash;90&deg; set square", "Only upper and lower bounds.", ""),
        ("iso40", "Isosceles triangles, base angles 30&deg;&ndash;45&deg;", "Unknown, apart from the golden gnomon.", ""),
        ("scalene", "Most other triangles", "Unknown.", ""),
        ("rhombus", "Thin rhombi, and most four-sided shapes", "Unknown. Computer searches find bent walks that beat the diagonal.", ""),
        ("lshape", "Shapes with dents", "Mostly unknown.", ""),
    ]),
]

STYLE = {  # fill, stroke, dash
    "known": ("var(--forest)", "var(--edge)", ""),
    "new": ("#DCE9F4", "var(--escape)", ""),
    "open": ("#EEEDE6", "#A8A99F", ' stroke-dasharray="5 4"'),
}


def thumb(keys, status):
    """Thumbnail of one shape, or of several side by side (keys may be a tuple)."""
    keys = keys if isinstance(keys, tuple) else (keys,)
    W, H = 140, 84
    pad = 8 if len(keys) == 1 else 5
    slot = W / len(keys)
    fill, stroke, dash = STYLE[status]
    s = [f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">']
    for i, key in enumerate(keys):
        x0 = i * slot
        if SHAPES[key] is None:
            r = min(H, slot) / 2 - pad
            s.append(f'<circle cx="{x0 + slot / 2}" cy="{H / 2}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>')
            to = lambda x, y: (x0 + slot / 2 + 2 * r * x, H / 2 - 2 * r * y)
        else:
            P = SHAPES[key]
            xs, ys = [p[0] for p in P], [p[1] for p in P]
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            k = min((slot - 2 * pad) / w, (H - 2 * pad) / h)
            ox, oy = x0 + (slot - k * w) / 2 - k * min(xs), (H + k * h) / 2 + k * min(ys)
            to = lambda x, y, k=k, ox=ox, oy=oy: (ox + k * x, oy - k * y)
            pts = " ".join("%.1f,%.1f" % to(x, y) for x, y in P)
            s.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-linejoin="round"{dash}/>')
        if key in PATHS:   # the escape walk, hidden until the card is clicked
            pts = " ".join("%.1f,%.1f" % to(x, y) for x, y in PATHS[key])
            s.append(f'<polyline class="ov-path" pathLength="1" points="{pts}" fill="none"/>')
        if status == "open":
            cx, cy = x0 + slot / 2, H / 2
            if SHAPES[key] is not None:   # area centroid of the polygon, so the "?" sits inside it
                Q = [to(x, y) for x, y in P]
                A = cx = cy = 0
                for (xa, ya), (xb, yb) in zip(Q, Q[1:] + Q[:1]):
                    c = xa * yb - xb * ya; A += c / 2; cx += (xa + xb) * c; cy += (ya + yb) * c
                cx, cy = cx / (6 * A), cy / (6 * A)
            s.append(f'<text x="{cx:.1f}" y="{cy + 7:.1f}" text-anchor="middle" style="font-size:20px;font-weight:700;fill:#8A8C82">?</text>')
    s.append("</svg>")
    return "".join(s)


parts = ['<!-- Generated by blog/figures/make_fig_overview.py. Do not edit by hand.\n'
         '     Use in a post as: include lost-in-forest/fig-overview.html (optional caption="...") -->',
         '<figure class="wide overview">']
for status, title, cards in GROUPS:
    hint = '<span class="ov-hint">click a shape to see its escape walk</span>' if status != "open" else ""
    parts.append(f'  <div class="ov-group ov-{status}">\n    <div class="ov-title">{title}{hint}</div>\n    <div class="ov-cards">')
    for key, name, answer, who in cards:
        who_html = f'<div class="ov-who">{who}</div>' if who else ""
        has_path = any(k_ in PATHS for k_ in (key if isinstance(key, tuple) else (key,)))
        click = ' ov-click" role="button" tabindex="0" aria-pressed="false' if has_path else ""
        parts.append(f'      <div class="ov-card{click}">{thumb(key, status)}<div class="ov-name">{name}</div>'
                     f'<div class="ov-ans">{answer}</div>{who_html}</div>')
    parts.append("    </div>\n  </div>")
parts.append('  <figcaption>{% if include.caption %}{{ include.caption }}{% else %}<b>Figure 6.</b> Which forests have an answer. '
             'Shapes are not to a common scale. &ldquo;Thin&rdquo; and &ldquo;long&rdquo; are made precise in the text. '
             'Each walk is drawn where it fits most tightly: it touches the edge but cannot fit strictly inside. '
             'The walks for the 50&deg; isosceles triangle and the golden gnomon were computed numerically.{% endif %}</figcaption>')
parts.append("</figure>\n")
OUT.write_text("\n".join(parts))
print("wrote", OUT)


# ---------- Static SVG version for the repository README (GitHub shows SVG images but runs no scripts) ----------
import html as _html
import re as _re
import textwrap as _tw

README_SVG = Path(__file__).resolve().parents[2] / "assets/solved_forests.svg"
COL = {"var(--forest)": "#DCEBD9", "var(--edge)": "#4E7D4A", "var(--escape)": "#1F6FB2"}
HEAD = {"known": "#4E7D4A", "new": "#1F6FB2", "open": "#8A8C82"}


def _plain(s):
    return _html.unescape(_re.sub(r"<[^>]+>", "", s))


def _resolve(svg):
    for k, v in COL.items():
        svg = svg.replace(k, v)
    return svg


def readme_svg():
    """Three cards per row and large text, so it stays readable at GitHub's README width (~830 px)."""
    NCOL, CW, GAP, PADX, TS = 3, 262, 14, 2, 1.5         # TS: thumbnail scale (thumbnails are 140 x 84)
    W = PADX * 2 + NCOL * CW + (NCOL - 1) * GAP
    TW, TH = 140 * TS, 84 * TS
    out, y = [], 4
    for status, title, cards in GROUPS:
        out.append(f'<text x="{PADX}" y="{y + 20}" class="gt" fill="{HEAD[status]}">{_html.escape(title.upper())}</text>')
        y += 34
        texts = [(_tw.wrap(_plain(n), 27)[:3], _tw.wrap(_plain(a), 32)[:3], _tw.wrap(_plain(w), 38)[:3] if w else [])
                 for _, n, a, w in cards]
        for r0 in range(0, len(cards), NCOL):
            row = list(zip(cards, texts))[r0:r0 + NCOL]
            CHr = max(10 + TH + 26 + 20 * len(a) + 4 + 18 * len(b) + (4 + 16 * len(c) if c else 0) for _, (a, b, c) in row) + 6
            for i, ((key, *_), (nl, al, wl)) in enumerate(row):
                x = PADX + i * (CW + GAP)
                out.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CHr}" rx="8" fill="#fff" stroke="#D9D7CD"/>')
                th = thumb(key, status).replace('<svg viewBox="0 0 140 84" aria-hidden="true">', "").replace("</svg>", "")
                th = th.replace('class="ov-path" pathLength="1"', 'stroke="#1F6FB2" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"')
                out.append(f'<g transform="translate({x + (CW - TW) / 2},{y + 10}) scale({TS})">{_resolve(th)}</g>')
                ty = y + 10 + TH + 26
                for line in nl:
                    out.append(f'<text x="{x + 14}" y="{ty}" class="nm">{_html.escape(line)}</text>'); ty += 20
                ty += 4
                for line in al:
                    out.append(f'<text x="{x + 14}" y="{ty}" class="an">{_html.escape(line)}</text>'); ty += 18
                if wl:
                    ty += 4
                    for line in wl:
                        out.append(f'<text x="{x + 14}" y="{ty}" class="wh">{_html.escape(line)}</text>'); ty += 16
            y += CHr + GAP
        y += 12
    H = y
    style = ('<style>text{font-family:-apple-system,"Segoe UI","Helvetica Neue",Arial,sans-serif}'
             '.gt{font-size:15px;font-weight:700;letter-spacing:.08em}.nm{font-size:16px;font-weight:600;fill:#23241F}'
             '.an{font-size:14px;fill:#23241F}.wh{font-size:12.5px;fill:#5E6058}</style>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{style}'
           + "".join(out) + "</svg>\n")
    README_SVG.write_text(svg)
    print("wrote", README_SVG)

readme_svg()
