# Shared annotation data for plans, sections and the route diagram.
B, L0, L4, R = 'P-B_basement_-5m', 'P-0_lower_0m', 'P-4_main_+4m', 'P-R_roof_+20m'

# id, name, label x, label y, plans, size line
ROOMS = [
 ('L0-A', 'Vestibule', 5450, -900, [L0], '3 x 6 m, clr 7 m'),
 ('L0-B', 'Lower foyer', 6450, 950, [L0], '16.5 x 12 m, clr 3-9 m'),
 ('L0-C', 'Lower spine', 7525, 1700, [L0], '5.5 x 65 m, clr 3 m'),
 ('L0-D', 'North stair', 7560, 2950, [L0, L4], '0 to +4 m, 5 x 10 m'),
 ('B-A', 'Crawl stairs', 8250, -2600, [B, L0], '0 to -5 m, 9 x 20 m'),
 ('B-B', 'Crawl mouth', 8400, -900, [B], 'opening 1.5 x 3 m'),
 ('GC-A', 'Goal floor ring', 10500, -3000, [B], '-5 m, 1037 m2'),
 ('GC-B', 'Pit (kill)', 10200, 800, [B], '-13 m, kill below -10 m'),
 ('GC-C', 'Goal stairs N/S', 10250, -1900, [B, L4], '-5 to +4 m, 19 x 4.5 m'),
 ('GC-D', 'Receiver deck', 11250, -900, [L4], '+4 m, 11 x 12 m'),
 ('GC-E', 'Galleries', 9000, -600, [L4], '+4 m ring, clr ~15 m'),
 ('L4-A', 'Mid hall', 6900, 1480, [L4], '33 x 11.5 m, clr 8 m'),
 ('L4-B', 'North links', 8400, 2750, [L4], '4-10 m wide, clr 8 m'),
 ('L4-C', 'Side corridor', 7600, 3980, [L4], '50 x 10.5 m, clr 8 m'),
 ('L4-D', 'Upper hall', 5950, -1180, [L4], '15 x 10 m, clr 8 m'),
 ('L4-E', 'Upper entry', 7700, -1300, [L4], '19 x 18 m, clr 8 m'),
 ('L4-F', 'Pad shaft', 7300, -3350, [L4, R], '10 x 11 m, open 16 m to sky'),
 ('L9', 'Service landing', 6300, -2350, [R], '+9 m, hatch + stair to +4'),
 ('EXT', 'South yard', 6500, -4700, [L4], '+4 m, open sky, 35 x 20 m'),
 ('R', 'Roof', 9500, 2300, [R], '+20 m, 12-20 m solid below'),
]

DOORS = [('D1', 5300, 0, [L0], 'Centre door'), ('D2', 5300, 1450, [L4], 'Gate 01'),
         ('D3', 5300, 4000, [L4], 'Side door'), ('D4', 5300, -1250, [L4], 'Upper west'),
         ('H', 5300, -1730, [R], 'Service hatch')]

PADS = [('Pad', 7300, -2600, [L4], 'Shaft pad to roof'), ('Pad', 8300, -4500, [L4], 'Yard pad to roof')]
SPAWNS = [(9144, -2200), (9144, -1100), (9144, 1100), (9144, 2300), (10344, -3100), (10344, 3100), (12044, -1500), (12044, 1500)]

# route id, colour, label, {plan: [polyline points]}
ROUTES = [
 ('1', '#e07b00', 'Lower route (D1, foyer, spine)', {L0: [(4900, 0), (7000, 0), (7525, 0), (7525, -2900), (7900, -2900)]}),
 ('2', '#b5179e', 'Crawlway (spine down to goal floor)', {B: [(7900, -2950), (8500, -2950), (8500, -1400), (8900, -1400), (9300, -2350), (11000, -2350)],
                                                       L0: [(7525, -2900), (7900, -2900)]}),
 ('3', '#1f6fd1', 'Mid hall (D2 Gate 01)', {L4: [(4900, 1450), (8350, 1450), (8350, 2800), (8350, 3950), (9050, 3950), (9050, 3200)]}),
 ('4', '#138a52', 'Side corridor (D3)', {L4: [(4900, 4050), (8900, 4050), (9000, 4050), (9000, 3200)]}),
 ('5', '#7b3fbf', 'Upper route (D4, upper hall, upper entry)', {L4: [(4900, -1250), (6000, -1350), (7400, -1500), (8400, -1900), (9000, -1900)]}),
 ('6', '#b8860b', 'Service hatch (+9 down to +4)', {R: [(5100, -1730), (6050, -1730), (6950, -1730)], L4: [(6950, -1730), (7400, -1600)]}),
 ('7', '#c0392b', 'Roof drop through receiver hole', {R: [(9000, -500), (10400, -300), (11150, 0)]}),
 ('8', '#555555', 'Lower spine north branch (stair to side corridor)', {L0: [(7525, 0), (7525, 2550), (7560, 3450)], L4: [(7560, 3450), (7560, 3950)]}),
]

CUTS = [('A', 'h', 0), ('B', 'h', -1700), ('C', 'h', 4000), ('D', 'v', 10500), ('E', 'v', 7550)]

# overhead outlines (dashed) per plan
OVERHEAD = {L4: [((5875, -1920), (6975, -1520), 'service landing and stair above (+9 to +4)'),
                 ((10400, -1000), (11900, 1000), 'roof opening above (+20)'),
                 ((6800, -3200), (7800, -2200), 'shaft open to sky')],
            L0: [((5600, -600), (7250, 600), '')],
            B: [((7250, -3000), (7800, 3500), 'lower spine above (0 m)')],
            R: [((5875, -1920), (6975, -1520), 'service landing +9 and stair, under roof slab')]}

# dimension lines: plan, start, end, label
DIMS = [(L4, (8700, -3550), (12300, -3550), '36.0 m goal chamber'),
        (L4, (12550, -3200), (12550, 3300), '65.0 m goal chamber'),
        (L4, (5300, 4700), (10300, 4700), '50.0 m side corridor'),
        (L4, (5300, 750), (8600, 750), '33.0 m mid hall'),
        (L4, (5300, -2050), (6800, -2050), '15.0 m'),
        (L4, (10700, 800), (11800, 800), '11.0 m'),
        (L0, (7100, -3000), (7100, 3500), '65.0 m lower spine'),
        (L0, (5600, -800), (7250, -800), '16.5 m foyer'),
        (L0, (7250, -3300), (7800, -3300), '5.5'),
        (B, (8700, -3550), (12300, -3550), '36.0 m'),
        (B, (12550, -3200), (12550, 3300), '65.0 m'),
        (B, (7800, -3450), (8700, -3450), '9.0 m')]

def dim(P, a, b, lab):
    (x0, y0), (x1, y1) = P(*a), P(*b)
    o = '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#0a3d91" stroke-width="1.2"/>' % (x0, y0, x1, y1)
    import math
    ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang) * 6, math.cos(ang) * 6
    for (x, y) in ((x0, y0), (x1, y1)):
        o += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#0a3d91" stroke-width="1.2"/>' % (x - nx, y - ny, x + nx, y + ny)
        o += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#0a3d91" stroke-width="1.6"/>' % (x - 4, y + 4, x + 4, y - 4)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    rot = math.degrees(ang)
    if rot > 90 or rot < -90: rot += 180
    o += '<g transform="translate(%.1f,%.1f) rotate(%.1f)"><rect x="%.1f" y="-9" width="%.1f" height="13" fill="#fbfaf7" opacity=".9"/><text x="0" y="1" font-size="10.5" font-weight="700" fill="#0a3d91" text-anchor="middle">%s</text></g>' % (mx, my, rot, -len(lab) * 3.1, len(lab) * 6.2, lab)
    return o

def tag(P, S, rid, name, x, y, size):
    px, py = P(x, y)
    w = max(len(name) * 7.4, len(size) * 6.0) + 52
    return ('<g><rect x="%.1f" y="%.1f" width="%.1f" height="34" rx="4" fill="#ffffff" fill-opacity=".9" stroke="#222" stroke-width=".8"/>'
            '<rect x="%.1f" y="%.1f" width="40" height="34" rx="4" fill="#222"/>'
            '<text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">%s</text>'
            '<text x="%.1f" y="%.1f" font-size="11.5" font-weight="600" fill="#111">%s</text>'
            '<text x="%.1f" y="%.1f" font-size="10" fill="#444">%s</text></g>') % (
        px - w / 2, py - 17, w, px - w / 2, py - 17, px - w / 2 + 20, py + 4, rid, px - w / 2 + 46, py - 3, name, px - w / 2 + 46, py + 11, size)

def overlay(key, P, S):
    o = []
    for (a, b, lab) in OVERHEAD.get(key, []):
        if not lab: continue
        x0, y0 = P(a[0], b[1]); x1, y1 = P(b[0], a[1])
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333" stroke-width="1.2" stroke-dasharray="7 4"/>' % (x0, y0, x1 - x0, y1 - y0))
        o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#333" font-style="italic">%s</text>' % (x0 + 3, y1 + 11, lab))
    # section cut lines
    for k, a, b, lab in DIMS:
        if k == key: o.append(dim(P, a, b, lab))
    for c, d, v in CUTS:
        if d == 'h':
            a = P(4850, v); b = P(12750, v)
        else:
            a = P(v, 4950); b = P(v, -5650)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#d1007a" stroke-width="1.1" stroke-dasharray="16 4 3 4" opacity=".8"/>' % (a[0], a[1], b[0], b[1]))
        for p in (a, b):
            o.append('<circle cx="%.1f" cy="%.1f" r="9" fill="#d1007a"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">%s</text>' % (p[0], p[1], p[0], p[1] + 4, c))
    for rid, col, lab, pl in ROUTES:
        if key not in pl: continue
        pts = ' '.join('%.1f,%.1f' % P(x, y) for x, y in pl[key])
        dash = ' stroke-dasharray="10 5"' if rid in ('6', '7') else ''
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="4" stroke-opacity=".85" stroke-linejoin="round" marker-end="url(#ar)"%s/>' % (pts, col, dash))
        x, y = P(*pl[key][0])
        o.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">%s</text>' % (x, y, col, x, y + 4, rid))
    if key == L4:
        for x, y in SPAWNS:
            px, py = P(x, y); o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#1a9c3a" stroke="#fff" stroke-width="1.2"/>' % (px, py))
        gx, gy = P(11200, 0)
        o.append('<circle cx="%.1f" cy="%.1f" r="12" fill="none" stroke="#ff8c00" stroke-width="4"/><text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#b35f00" text-anchor="middle">GOAL ring +5.9 to +11.6 m</text>' % (gx, gy, gx, gy + 27))
    for nm, x, y, pl, lab in PADS:
        if key in pl:
            px, py = P(x, y)
            o.append('<rect x="%.1f" y="%.1f" width="16" height="16" fill="#e040fb" stroke="#fff" transform="rotate(45 %.1f %.1f)"/><text x="%.1f" y="%.1f" font-size="10" fill="#8e24aa" font-weight="700">%s</text>' % (px - 8, py - 8, px, py, px + 14, py + 4, lab))
    for d, x, y, pl, lab in DOORS:
        if key in pl:
            px, py = P(x, y)
            o.append('<rect x="%.1f" y="%.1f" width="34" height="18" rx="9" fill="#0b5" stroke="#fff"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">%s</text><text x="%.1f" y="%.1f" font-size="9.5" fill="#075" font-weight="700">%s</text>' % (px - 17, py - 9, px, py + 4, d, px - 17, py + 21, lab))
    for rid, name, x, y, pl, size in ROOMS:
        if key in pl: o.append(tag(P, S, rid, name, x, y, size))
    return o

def frame(key, title, W, H, ML, MT, MR, MB, S, BANDS, WALL, LOW):
    o = ['<text x="%d" y="36" font-size="22" font-weight="700" fill="#111">Induction blue base interior survey</text>' % ML,
         '<text x="%d" y="62" font-size="15" fill="#333">%s</text>' % (ML, title),
         '<text x="%d" y="84" font-size="11" fill="#666">Measured from collision on a 25 cm grid, Dec 2026. +X (toward the goal end) right, +Y up. Grid 10 m in world metres.</text>' % ML]
    lx = W - MR + 24; ly = MT
    o.append('<text x="%d" y="%d" font-size="13" font-weight="700">Walkable surfaces by elevation</text>' % (lx, ly)); ly += 10
    for lo, hi, c, lab in BANDS:
        o.append('<rect x="%d" y="%d" width="22" height="14" fill="%s" stroke="#999" stroke-width=".5"/><text x="%d" y="%d" font-size="11">%s</text>' % (lx, ly, c, lx + 30, ly + 11, lab)); ly += 20
    items = [('<rect x="%d" y="0" width="22" height="14" fill="%s"/>' % (lx, WALL), 'Wall or solid at cut height'),
             ('<rect x="%d" y="0" width="22" height="14" fill="#eee"/><rect x="%d" y="0" width="22" height="14" fill="url(#hatch)"/>' % (lx, lx), 'Stair or ramp (sloped surface)'),
             ('<rect x="%d" y="0" width="22" height="14" fill="url(#haz)"/>' % (lx,), 'Hazard: pit kill zone'),
             ('<rect x="%d" y="0" width="22" height="14" fill="%s"/>' % (lx, LOW), 'Floor with under 1.9 m headroom'),
             ('<rect x="%d" y="0" width="22" height="14" fill="#fff" stroke="#999"/>' % (lx,), 'No surface below (sky or void)'),
             ('<rect x="%d" y="0" width="22" height="14" fill="none" stroke="#333" stroke-dasharray="5 3"/>' % (lx,), 'Overhead structure or opening'),
             ('<circle cx="%d" cy="7" r="5" fill="#1a9c3a"/>' % (lx + 11), 'Player start (8, all on +4 m)'),
             ('<rect x="%d" y="0" width="12" height="12" fill="#e040fb" transform="rotate(45 %d 6)"/>' % (lx + 5, lx + 11), 'Jump pad'),
             ('<circle cx="%d" cy="7" r="6" fill="none" stroke="#ff8c00" stroke-width="3"/>' % (lx + 11), 'Goal ring (scoring)'),
             ('<rect x="%d" y="0" width="30" height="14" rx="7" fill="#0b5"/>' % lx, 'Door or hatch to exterior'),
             ('<line x1="%d" y1="7" x2="%d" y2="7" stroke="#d1007a" stroke-width="2" stroke-dasharray="8 3 2 3"/>' % (lx, lx + 24), 'Section cut (see sections/)')]
    ly += 10
    for svg, lab in items:
        o.append('<g transform="translate(0,%d)">%s<text x="%d" y="11" font-size="11">%s</text></g>' % (ly, svg, lx + 30, lab)); ly += 20
    ly += 14
    o.append('<text x="%d" y="%d" font-size="13" font-weight="700">Routes to the goal</text>' % (lx, ly)); ly += 10
    for rid, col, lab, pl in ROUTES:
        o.append('<circle cx="%d" cy="%d" r="8" fill="%s"/><text x="%d" y="%d" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">%s</text><text x="%d" y="%d" font-size="10.5">%s</text>' % (lx + 9, ly + 8, col, lx + 9, ly + 12, rid, lx + 24, ly + 12, lab)); ly += 20
    ly += 14
    # scale bar and north arrow
    o.append('<text x="%d" y="%d" font-size="13" font-weight="700">Scale</text>' % (lx, ly)); ly += 12
    for i in range(4):
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="8" fill="%s" stroke="#111" stroke-width=".6"/>' % (lx + i * 500 * S, ly, 500 * S, '#111' if i % 2 == 0 else '#fff'))
    o.append('<text x="%d" y="%d" font-size="10">0</text><text x="%.1f" y="%d" font-size="10">10 m</text><text x="%.1f" y="%d" font-size="10">20 m</text>' % (lx, ly + 22, lx + 1000 * S - 8, ly + 22, lx + 2000 * S - 10, ly + 22))
    ax = lx + 215; o.append('<g transform="translate(%d,%d)"><path d="M0,-22 L9,8 L0,2 L-9,8 z" fill="#111"/><text x="0" y="24" font-size="11" text-anchor="middle" font-weight="700">+Y</text><path d="M20,-6 L44,-6" stroke="#111" stroke-width="2" marker-end="url(#ar)"/><text x="48" y="-2" font-size="11" font-weight="700">+X</text></g>' % (ax, ly + 10))
    ly += 50
    o.append('<text x="%d" y="%d" font-size="10" fill="#666">Red base and arena centre lie to the left (-X).</text>' % (lx, ly))
    return o
