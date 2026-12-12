"""Draw the dimensioned overhead layout for the Induction concept reference package.

Read-only: it uses numbers measured from Lvl_BRInduction_SpatialStudy (Saved/spatial_actors.json)
and writes an SVG on top of the 13 m plan-cut ortho capture. Nothing in the level is touched.

Run with plain Python (no packages needed):
    python Tools/Art/concept_reference_layout.py
Then render to PNG with Edge headless (see README in Docs/Induction/ConceptReference).
"""
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'Docs', 'Induction', 'ConceptReference')
BG = '01b_Overhead_Ortho_PlanCut_13m.png'

W, H = 3840, 2560          # map area is the top 3840 x 2048, legend below
CM_PER_PX = 30000 / 3840   # ortho width 300 m over 3840 px
PX_PER_M = 100 / CM_PER_PX


def X(x):
    return 1920 + x / CM_PER_PX


def Y(y):
    return 1024 + y / CM_PER_PX


out = []


def add(s):
    out.append(s)


COL = {
    'floor': '#9fb3c8', 'deck': '#7fd1ff', 'ramp': '#ffd166', 'cover': '#ff8c42',
    'ball': '#ffffff', 'gate': '#4da3ff', 'hazard': '#ff4d4d', 'tower': '#c9a7ff',
    'pad': '#3cf2b0', 'room': '#b8e0ff', 'red': '#ff6b6b',
}


def rect(x0, x1, y0, y1, col, fill_op=0.18, dash=None, sw=4, mirror=True):
    for s in ([1, -1] if mirror else [1]):
        a, b = sorted((X(s * x0), X(s * x1)))
        c, d = sorted((Y(s * y0), Y(s * y1)))
        da = f' stroke-dasharray="{dash}"' if dash else ''
        add(f'<rect x="{a:.1f}" y="{c:.1f}" width="{b - a:.1f}" height="{d - c:.1f}" '
            f'fill="{col}" fill-opacity="{fill_op}" stroke="{col}" stroke-width="{sw}"{da}/>')


def hatch(x0, x1, y0, y1, mirror=True):
    for s in ([1, -1] if mirror else [1]):
        a, b = sorted((X(s * x0), X(s * x1)))
        c, d = sorted((Y(s * y0), Y(s * y1)))
        add(f'<rect x="{a:.1f}" y="{c:.1f}" width="{b - a:.1f}" height="{d - c:.1f}" '
            f'fill="url(#haz)" stroke="{COL["hazard"]}" stroke-width="3"/>')


def text(x, y, s, size=26, col='#ffffff', anchor='middle', weight='600', mirror=False, px=False):
    flip = {'start': 'end', 'end': 'start', 'middle': 'middle'}
    pts = [(x, y, anchor)] + ([(-x, -y, flip[anchor])] if mirror else [])
    for (a, b, anc) in pts:
        tx, ty = (a, b) if px else (X(a), Y(b))
        lines = s.split('\n')
        for i, ln in enumerate(lines):
            add(f'<text x="{tx:.1f}" y="{ty + i * size * 1.15:.1f}" font-size="{size}" fill="{col}" '
                f'text-anchor="{anc}" font-weight="{weight}" class="t">{ln}</text>')


def vtext(x, y, s, size, col):
    for sg in (1, -1):
        tx, ty = X(sg * x), Y(sg * y)
        add(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{size}" fill="{col}" text-anchor="middle" '
            f'font-weight="700" class="t" dy="{size * 0.35:.1f}" transform="rotate(-90 {tx:.1f} {ty:.1f})">{s}</text>')


def arrow(pts, col, sw=7, dash=None, mirror=False, head=True):
    for s in ([1, -1] if mirror else [1]):
        d = ' '.join(f'{"M" if i == 0 else "L"}{X(s * x):.1f},{Y(s * y):.1f}' for i, (x, y) in enumerate(pts))
        da = f' stroke-dasharray="{dash}"' if dash else ''
        mk = f' marker-end="url(#ah_{col[1:]})"' if head else ''
        add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" '
            f'stroke-linecap="round" opacity="0.95"{da}{mk}/>')


def dim(x0, y0, x1, y1, label, off=0, col='#ffffff', size=28, px=False):
    """Dimension line between two world points (or px points), label in the middle."""
    if not px:
        x0, y0, x1, y1 = X(x0), Y(y0), X(x1), Y(y1)
    add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="3" '
        f'marker-start="url(#tick)" marker-end="url(#tick)"/>')
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    vertical = abs(x1 - x0) < abs(y1 - y0)
    if vertical:
        add(f'<text x="{mx + 12 + off:.1f}" y="{my:.1f}" font-size="{size}" fill="{col}" class="t" '
            f'font-weight="700" transform="rotate(-90 {mx + 12 + off:.1f} {my:.1f})" text-anchor="middle" '
            f'dy="{size * 0.9:.1f}">{label}</text>')
    else:
        add(f'<text x="{mx:.1f}" y="{my - 10 + off:.1f}" font-size="{size}" fill="{col}" class="t" '
            f'font-weight="700" text-anchor="middle">{label}</text>')


def dot(x, y, col, r=12, mirror=True):
    for s in ([1, -1] if mirror else [1]):
        add(f'<circle cx="{X(s * x):.1f}" cy="{Y(s * y):.1f}" r="{r}" fill="{col}" stroke="#000" stroke-width="2"/>')


# ---------------------------------------------------------------- header / defs
add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
    f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add('<style>.t{font-family:"Segoe UI",Arial,sans-serif;paint-order:stroke;stroke:#000;stroke-width:5px;'
    'stroke-linejoin:round}</style>')
add('<defs>')
add('<pattern id="haz" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
    f'<rect width="24" height="24" fill="{COL["hazard"]}" fill-opacity="0.12"/>'
    f'<rect width="8" height="24" fill="{COL["hazard"]}" fill-opacity="0.55"/></pattern>')
add('<marker id="tick" markerWidth="4" markerHeight="24" refX="2" refY="12" orient="auto" markerUnits="userSpaceOnUse">'
    '<rect x="0" y="0" width="4" height="24" fill="#fff"/></marker>')
ROUTE_COLS = ['#39d0ff', '#4cff7a', '#ffb000', '#ff4fd8', '#b07cff', '#ffffff']
for c in ROUTE_COLS:
    add(f'<marker id="ah_{c[1:]}" markerWidth="8" markerHeight="8" refX="5" refY="4" orient="auto">'
        f'<path d="M0,0 L8,4 L0,8 z" fill="{c}"/></marker>')
add('</defs>')

add(f'<rect width="{W}" height="{H}" fill="#0d1117"/>')
add(f'<image href="{BG}" x="0" y="0" width="3840" height="2048" opacity="0.42"/>')
add('<rect x="0" y="0" width="3840" height="2048" fill="#0d1117" fill-opacity="0.25"/>')

# ---------------------------------------------------------------- midfield
rect(-5300, 5300, -3500, 3500, COL['floor'], 0.06, dash='18 10', sw=3, mirror=False)
text(-2900, -3150, 'MIDFIELD COURT · floor 0 m', 30, COL['floor'])

rect(-875, 875, -875, 875, COL['ball'], 0.25, sw=5, mirror=False)
text(0, 1010, 'Ball platform 17.5 × 17.5 m', 26, '#fff')
text(0, 1250, 'top 2.5 m · ball spawn 3.3 m', 24, '#ddd')

rect(1290, 1730, 370, 950, COL['cover'], 0.5)              # valve chests (mirrored)
text(1510, 1150, 'Cover 4.4 × 5.8 m\nh 5 m', 22, COL['cover'], mirror=True)

rect(500, 2600, -2900, -2100, COL['deck'], 0.3)            # relay decks
rect(1050, 1550, -2750, -2250, COL['deck'], 0.0, dash='6 6', sw=2)  # support column
text(1550, -3050, 'Relay deck 21 × 8 m · 9 m', 24, COL['deck'], mirror=True)
rect(-1420, 534, -2770, -2230, COL['ramp'], 0.35)          # relay ramps
text(-450, -2000, 'Ramp 25° · 0 → 9 m (19.5 m run)', 22, COL['ramp'], mirror=True)

rect(-5300, 5300, 4500, 4700, COL['deck'], 0.35, mirror=False)
rect(-5300, 5300, -4700, -4500, COL['deck'], 0.35, mirror=False)
text(0, 4930, 'Side catwalk 2 m wide · 4 m (rail 4.6 m)', 24, COL['deck'], mirror=True)
hatch(-5300, 5300, 3500, 4500, mirror=False)
hatch(-5300, 5300, -4500, -3500, mirror=False)
for sx in (-3300, 0, 3300):
    rect(sx - 250, sx + 250, 3750, 4250, '#dddddd', 0.6, sw=2)
text(-1650, 4110, 'Side pit (kill below −15 m) · stepping stones 5 × 5 m, top 0 m', 22, COL['hazard'], mirror=True)

rect(3800, 5200, -2100, -1700, COL['deck'], 0.3)           # upper hallway (winding)
rect(3800, 4200, -1700, -1000, COL['deck'], 0.3)
rect(4200, 5300, -1400, -1000, COL['deck'], 0.3)
text(3550, -1500, 'Upper hall\n9 m', 22, COL['deck'], anchor='end', mirror=True)

rect(2563, 3767, 301, 1899, COL['ramp'], 0.3)              # walkway ramp B
text(3165, 2150, 'Ramp 22° → 4 m', 22, COL['ramp'], mirror=True)
rect(3767, 5300, 600, 1900, COL['deck'], 0.15, dash='10 8', sw=3)
text(4300, 1700, 'Gate deck ≈4 m', 20, COL['deck'], mirror=True)

rect(4165, 5123, -3099, -2201, COL['ramp'], 0.3)           # tower ramp
text(4644, -3330, 'Tower ramp 30°', 22, COL['ramp'], mirror=True)

# ---------------------------------------------------------------- gate / front
rect(4650, 5326, -2120, 2110, COL['gate'], 0.35, sw=5)     # gate B1
rect(3910, 5302, -3241, -2059, COL['tower'], 0.25)         # west relay pier
rect(3910, 5302, 2109, 3291, COL['tower'], 0.25)           # east relay pier
rect(4215, 5231, -2260, 2260, COL['tower'], 0.0, dash='14 8', sw=3)  # relay bridge
text(5450, -3450, 'W relay pier top 45.5 m\nreceiver top 64 m', 22, COL['tower'], anchor='start', mirror=True)
text(5450, 2950, 'E relay pier top 42 m\nreceiver top 52 m', 22, COL['tower'], anchor='start', mirror=True)
vtext(4400, -1300, 'Relay bridge 17–28 m', 20, COL['tower'])
vtext(4988, 1050, 'Gate B1 · 42 m wide · 20 m high', 20, '#ffffff')

# entrances on the gate front (blue x 5300, red x -5300)
DOORS = [(0, 312, 'Central door 6.2 m · floor 0'), (1400, 500, 'Mid door 10 m · floor 4 m'),
         (4000, 500, 'Side door 10 m · floor 4 m'), (-1730, 120, 'Service hatch · sill 9 m')]
for (yc, half, lab) in DOORS:
    for s in (1, -1):
        add(f'<line x1="{X(s * 5330):.1f}" y1="{Y(s * (yc - half)):.1f}" x2="{X(s * 5330):.1f}" '
            f'y2="{Y(s * (yc + half)):.1f}" stroke="#00ffd0" stroke-width="14"/>')
    pass
for s in (1, -1):
    add(f'<line x1="{X(s * 2600):.1f}" y1="{Y(s * -3010):.1f}" x2="{X(s * 2600):.1f}" y2="{Y(s * -2390):.1f}" '
        f'stroke="#00ffd0" stroke-width="12"/>')
text(2650, -1900, 'T', 26, '#00ffd0', anchor='start', mirror=True)
for (yc, _h, tag) in [(0, 0, 'D1'), (1400, 0, 'D2'), (4000, 0, 'D3'), (-1730, 0, 'D4')]:
    text(5420, yc + 120, tag, 26, '#00ffd0', anchor='start', mirror=True)

# ---------------------------------------------------------------- blue base (layout mirrored for red)
rect(5300, 12300, -5500, 5500, COL['room'], 0.0, dash='20 10', sw=3)
text(8800, -5300, 'BASE FOOTPRINT 70 × 110 m (blue shown, red mirrors)', 26, COL['room'], mirror=False)
text(-8800, 5420, 'RED BASE (mirror of blue)', 26, COL['red'], mirror=False)
rect(5305, 6775, 901, 1899, COL['room'], 0.2)              # receiver passage
text(6150, 1100, 'Mid hall 4 m', 20, COL['room'], mirror=True)
rect(5310, 8750, 3495, 4505, COL['room'], 0.2)             # side hall gallery
text(7030, 4110, 'Side gallery corridor · 4 m', 22, COL['room'], mirror=True)
rect(5400, 6970, -1870, -1590, COL['ramp'], 0.35)          # service stair
text(6200, -1250, 'Service stair 29° · 9 → 4 m', 20, COL['ramp'], mirror=True)
rect(7801, 8199, -2740, -1410, COL['ramp'], 0.35)
rect(8301, 8699, -2785, -1461, COL['ramp'], 0.35)
text(8350, -3150, 'Stairs to crawlway −3.5 m', 20, COL['ramp'], mirror=True)

rect(9600, 12184, -3200, 3300, COL['room'], 0.12, sw=4)    # goal room / galleries
text(10900, -4150, 'GOAL ROOM + SERVICE GALLERIES\n26 × 65 m · floors −6 to 19 m', 24, COL['room'], mirror=True)
hatch(8800, 12300, -1500, 1500)                            # goal pit (centre strip only, for legibility)
rect(9264, 11242, -2599, -2101, COL['ramp'], 0.35)         # goal room stairs A
rect(9264, 11242, 2101, 2599, COL['ramp'], 0.35)           # goal room stairs B
text(10253, -1800, 'Gallery stairs 25° · −6 → 4 m', 20, COL['ramp'], mirror=True)
text(10253, 2950, 'Gallery stairs 25° · −6 → 4 m', 20, COL['ramp'], mirror=True)
rect(10708, 11696, -590, 590, COL['deck'], 0.45, sw=4)     # receiver deck
dot(11200, 0, '#ffffff', 16)
text(11200, 850, 'Receiver deck 10 × 12 m · 4 m\nGoal centre 8.75 m', 20, '#fff', mirror=True)
text(9300, 1300, 'Goal pit (kill −13 m)', 20, COL['hazard'], mirror=True)

for (px_, py_) in [(8300, -4500), (7300, -2600)]:
    dot(px_, py_, COL['pad'], 18)
text(8300, -4800, 'Jump pad → roof', 20, COL['pad'], mirror=True)
text(7300, -2250, 'Jump pad → roof', 20, COL['pad'], mirror=True)
for (sx, sy) in [(9144, -2200), (9144, -1100), (9144, 1100), (9144, 2300), (10344, -3100), (10344, 3100),
                 (12044, -1500), (12044, 1500)]:
    dot(sx, sy, '#ffe066', 8)
text(9144, -350, 'Player starts 5 m', 18, '#ffe066', mirror=True)

rect(5882, 12304, -3148, 2802, '#ffffff', 0.0, dash='4 10', sw=3)  # roof deck outline
text(9300, 5050, 'Roof deck ≈20 m above (dotted outline) · generators to 39 m', 20, '#ffffff', mirror=True)
rect(10400, 11900, -1000, 1000, '#ffffff', 0.0, dash='4 6', sw=3)
text(11150, -1150, 'Roof hole → goal (17 m)', 20, '#fff', mirror=True)

# ---------------------------------------------------------------- routes (blue attack side; red mirrors)
R_LOWER, R_MID, R_SIDE, R_UPPER, R_CRAWL, R_ROOF = ROUTE_COLS
arrow([(900, 0), (5300, 0), (7800, 0), (10650, 0)], R_LOWER, dash=None)
arrow([(900, 500), (2563, 1100), (3767, 1100), (5300, 1400), (6775, 1400), (9264, 2350), (10600, 2350)], R_MID)
arrow([(2000, 4600), (5000, 4600), (5300, 4000), (8750, 4000), (9050, 3400), (9600, 3000)], R_SIDE)
arrow([(-1420, -2500), (534, -2500), (2600, -2700), (4000, -1900), (4000, -1350), (5300, -1730),
       (6970, -1730), (7825, -1900), (8400, -2500), (8700, -2000), (9600, -2000)], R_UPPER)
arrow([(7800, -400), (8000, -2075), (8500, -2123), (8750, -1350), (9600, -1350)], R_CRAWL, dash='14 10')
arrow([(7300, -2600), (8800, -1600), (10500, -600)], R_ROOF, dash='6 12', sw=6)
arrow([(8300, -4500), (9400, -2600), (10600, -800)], R_ROOF, dash='6 12', sw=6)

# ---------------------------------------------------------------- overall dimensions
dim(X(-5300), 120, X(5300), 120, 'Gate face to gate face 106 m', px=True, size=32)
dim(X(5300), 70, X(12300), 70, 'Base depth 70 m', px=True, size=28)
dim(X(-12300), 70, X(-5300), 70, 'Base depth 70 m', px=True, size=28)
dim(X(-5700), Y(-3500), X(-5700), Y(3500), 'Court 70 m', px=True, size=28)
dim(X(-6000), Y(-4700), X(-6000), Y(4700), 'Court + catwalks 94 m', off=-70, px=True, size=26)
dim(X(12700), Y(-5500), X(12700), Y(5500), 'Base width 110 m', px=True, size=28)

# north / scale
sb0, sb1, sby = 150, 150 + 20 * PX_PER_M, 1960
add(f'<rect x="{sb0}" y="{sby}" width="{10 * PX_PER_M}" height="16" fill="#fff"/>')
add(f'<rect x="{sb0 + 10 * PX_PER_M}" y="{sby}" width="{10 * PX_PER_M}" height="16" fill="#555" stroke="#fff" stroke-width="2"/>')
text(sb0, sby - 12, '0', 22, anchor='middle', px=True)
text(sb0 + 10 * PX_PER_M, sby - 12, '10 m', 22, anchor='middle', px=True)
text(sb1, sby - 12, '20 m', 22, anchor='middle', px=True)
text(sb0, sby + 60, 'Scale 1 m = 12.8 px at full size', 20, '#bbb', anchor='start', px=True)
text(3700, 1990, '+X → blue      +Y ↓', 24, '#bbb', anchor='end', px=True)

# ---------------------------------------------------------------- legend
LY = 2100
add(f'<rect x="0" y="2048" width="{W}" height="{H - 2048}" fill="#0d1117"/>')
text(60, LY, 'INDUCTION — DIMENSIONED OVERHEAD LAYOUT (approximate, measured from Lvl_BRInduction_SpatialStudy)', 36,
     '#fff', anchor='start', weight='700', px=True)
text(60, LY + 48, 'Elevations are walking-surface heights above the midfield floor (0 m). Blue base at +X (right), red '
     'base at −X (left); the layout is point-mirrored, so red labels match blue. Background: 13 m plan cut.',
     24, '#bbb', anchor='start', weight='400', px=True)
items = [
    (COL['floor'], 'Court floor'), (COL['deck'], 'Raised deck / catwalk'), (COL['ramp'], 'Ramp / stairs'),
    (COL['cover'], 'Cover'), (COL['gate'], 'Gate block'), (COL['tower'], 'Relay piers / bridge'),
    (COL['room'], 'Base rooms'), (COL['hazard'], 'Hazard / kill zone'), ('#00ffd0', 'Entrance'),
    (COL['pad'], 'Jump pad'), ('#ffe066', 'Player start'),
    ('#00ffd0', 'D1 central door 6.2 m · 0 m'), ('#00ffd0', 'D2 mid door 10 m · 4 m'), ('#00ffd0', 'D3 side door 10 m · 4 m'),
    ('#00ffd0', 'D4 service hatch · sill 9 m'), ('#00ffd0', 'T tower door · 9 m'),
]
for i, (c, lab) in enumerate(items):
    lx = 60 + (i % 6) * 460
    ly = LY + 110 + (i // 6) * 50
    add(f'<rect x="{lx}" y="{ly - 24}" width="36" height="28" fill="{c}" fill-opacity="0.6" stroke="{c}" stroke-width="3"/>')
    text(lx + 50, ly, lab, 24, '#eee', anchor='start', weight='500', px=True)
routes = [(R_LOWER, 'Lower route · central door, floor 0 m'), (R_MID, 'Mid hall · ramp 22° to 4 m, mid door'),
          (R_SIDE, 'Side · catwalk 4 m, side gallery corridor'), (R_UPPER, 'Upper / tower · relay deck 9 m, hatch, upper hall'),
          (R_CRAWL, 'Crawlway · stairs down to −3.5 m'), (R_ROOF, 'Roof · jump pads to roof, drop through roof hole')]
for i, (c, lab) in enumerate(routes):
    lx = 60 + (i % 3) * 1250
    ly = LY + 310 + (i // 3) * 50
    add(f'<line x1="{lx}" y1="{ly - 10}" x2="{lx + 60}" y2="{ly - 10}" stroke="{c}" stroke-width="7"/>')
    text(lx + 75, ly, lab, 24, '#eee', anchor='start', weight='500', px=True)
text(60, LY + 440, 'Routes are drawn for an attacker entering the blue base; red is the mirror. '
     'Positions ±1 m; heights from actor bounds, so read them as ±0.5 m.', 22, '#999', anchor='start', weight='400', px=True)

add('</svg>')

path = os.path.abspath(os.path.join(OUT_DIR, '00_Dimensioned_Layout.svg'))
with open(path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('wrote', path)

