"""Pass 3: blue rooftop as a geothermal cooling and power distribution deck (runs in Lvl_BRInduction_RoofPass).

The roof keeps its gameplay collision exactly. Every new piece is visual only and is fitted to the collision
that already exists, so what players see now matches what they bump into:
  * Blue_Stack_A/B/C  (16-19 m columns)  -> cast cooling stacks with steel bands, galleries and ladders
  * Blue_Stack_D/E    (10 m columns)     -> steel induced-draft fan cells
  * Block_293/294     (3 m walls)        -> a switchgear line-up either side of the daylight-monitor walk
  * Block_290/298     (4 m walls)        -> heat-exchanger manifolds on a cast plinth at the rear parapet
  * Block_299         (4 m block)        -> an acoustic generator enclosure
Ground level gets cast paving, flush service trenches and a steel edge angle. The previous study dressing
(Study_CoolingAndDistributionDeck) and the two loose generator kits are hidden, not deleted.
"""
import importlib
import math
import os
import sys

import unreal as ue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import induction_kit as K  # noqa: E402
importlib.reload(K)

MAP = 'Lvl_BRInduction_RoofPass'
ASSETS = '/Game/BombingRun/Induction/Roof'
P = K.Pass(MAP, ASSETS, 'Prototype/Roof', 'RoofPass', 'Roof_')
REPORT = {}

ROOF = 2000.0          # top of the roof collision
DECK = 2002.0          # top of the new paving (2 cm proud, so nothing is coplanar with the blocks)
MONITOR = (10250.0, 12050.0, -1150.0, 1150.0)  # the roof hole and its daylight-monitor frame: left as they are

STACKS = {   # label: (x, y, collision radius, top)
    'A': (6200.0, -1700.0, 312.5, 3600.0),
    'B': (6200.0, 1800.0, 312.5, 3300.0),
    'C': (7400.0, 0.0, 375.0, 3900.0),
}
FANS = {'D': (9800.0, -2500.0, 250.0, 3000.0), 'E': (9800.0, 2500.0, 250.0, 3000.0)}
SWITCH = ((9300.0, 9400.0), (9600.0, 9700.0))          # x ranges, y -900..900, z 2000..2300
MANIFOLDS = ((-2700.0, -1500.0), (1500.0, 2800.0))     # y ranges at x 12100..12300, z 2000..2400
GENSET = (6300.0, 7100.0, 2000.0, 2800.0, 2400.0)

# flush service trenches: (x0, x1, y0, y1)
W = 30.0
TRENCHES = [
    (5900.0, 9250.0, -1150.0 - W, -1150.0 + W),
    (5900.0, 9250.0, 1150.0 - W, 1150.0 + W),
    (6200.0 - W, 6200.0 + W, -1380.0, -1150.0 - W),
    (6200.0 - W, 6200.0 + W, 1150.0 + W, 1480.0),
    (7400.0 - W, 7400.0 + W, -1150.0 + W, -385.0),
    (7400.0 - W, 7400.0 + W, 385.0, 1150.0 - W),
    (9250.0 - W, 9250.0 + W, -2500.0 - W, -1150.0 + W),
    (9250.0 - W, 9250.0 + W, 1150.0 - W, 2500.0 + W),
    (9250.0 + W, 9540.0, -2500.0 - W, -2500.0 + W),
    (9250.0 + W, 9540.0, 2500.0 - W, 2500.0 + W),
]


def roof_materials():
    court = '/Game/BombingRun/Induction/Court/'
    facade = '/Game/BombingRun/Induction/Facade/'
    m = {
        'CastA': ue.load_asset(court + 'MI_CourtCastA'),
        'CastB': ue.load_asset(court + 'MI_CourtCastB'),
        'CastC': ue.load_asset(court + 'MI_CourtCastC'),
        'Corr': ue.load_asset(court + 'MI_Corrugated'),
        'FSteel': ue.load_asset(facade + 'MI_FacadeSteel'),
        'FSteelLight': ue.load_asset(facade + 'MI_FacadeSteelLight'),
        'FCast': ue.load_asset(facade + 'MI_FacadeCast'),
    }
    m['Haze'] = K.make_mi(ASSETS, 'MI_StackThroat', '/Game/SciFi_Cliff/Materials/Tiled/MI_metal',
                          scalars={'Global_roughness': 0.9}, vectors={'Base Color': (0.012, 0.012, 0.014)})
    return m


# ---- paving --------------------------------------------------------------------------------------
def roof_cells():
    """100 cm cells covered by a visible roof block whose top is the roof level"""
    cells = set()
    for a in K.eas.get_all_level_actors():
        if not a.get_actor_label().startswith('Block_'):
            continue
        c = a.get_component_by_class(ue.StaticMeshComponent)
        if c is None or not c.is_visible():
            continue
        o, e = a.get_actor_bounds(False)
        if abs(o.z + e.z - ROOF) > 1.0 or o.x + e.x <= 5300.0:
            continue
        for i in range(int(round((o.x - e.x) / 100.0)), int(round((o.x + e.x) / 100.0))):
            for j in range(int(round((o.y - e.y) / 100.0)), int(round((o.y + e.y) / 100.0))):
                x, y = i * 100.0 + 50.0, j * 100.0 + 50.0
                if MONITOR[0] < x < MONITOR[1] and MONITOR[2] < y < MONITOR[3]:
                    continue
                if x < 5300.0:
                    continue
                cells.add((i, j))
    return cells


def deck(cells):
    a = K.Asm('Deck', (8500.0, 0.0, ROOF))
    keys = ('CastA', 'CastA', 'CastA', 'CastC')
    groups = {}
    for i, j in cells:
        groups.setdefault((i // 4, j // 4), []).append((i, j))
    n = 0
    for (gi, gj), cs in groups.items():
        rows = {}
        for i, j in cs:
            rows.setdefault(j, []).append(i)
        rects = []
        if len(cs) == 16:
            rects = [(gi * 400.0, gi * 400.0 + 400.0, gj * 400.0, gj * 400.0 + 400.0)]
        else:
            for j, iis in rows.items():
                iis.sort()
                s = iis[0]
                for k in range(1, len(iis) + 1):
                    if k == len(iis) or iis[k] != iis[k - 1] + 1:
                        rects.append((s * 100.0, iis[k - 1] * 100.0 + 100.0, j * 100.0, j * 100.0 + 100.0))
                        if k < len(iis):
                            s = iis[k]
        mat = keys[int(K.hashf(gi, gj, 7) * len(keys)) % len(keys)]
        for r in K.subtract_all(rects, TRENCHES):
            a.rect_slab(mat, r[0], r[1], r[2], r[3], ROOF - 4.0, DECK, gap=0.75, bevel=1.0)
            n += 1
    P.bake(a)
    return n


def edges(cells):
    """A steel edge angle wherever the roof ends (a parapet, an opening or the drop)"""
    a = K.Asm('DeckEdges', (8500.0, 0.0, ROOF))
    runs = 0
    for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge = sorted((i, j) for i, j in cells if (i + di, j + dj) not in cells)
        if di:
            by = {}
            for i, j in edge:
                by.setdefault(i, []).append(j)
            for i, js in by.items():
                js.sort()
                s = js[0]
                for k in range(1, len(js) + 1):
                    if k == len(js) or js[k] != js[k - 1] + 1:
                        x = i * 100.0 + (100.0 if di > 0 else 0.0)
                        x0, x1 = (x - 8.0, x) if di > 0 else (x, x + 8.0)
                        a.box('FSteel', x0, x1, s * 100.0, js[k - 1] * 100.0 + 100.0, ROOF - 6.0, DECK + 5.0)
                        runs += 1
                        if k < len(js):
                            s = js[k]
        else:
            by = {}
            for i, j in edge:
                by.setdefault(j, []).append(i)
            for j, iis in by.items():
                iis.sort()
                s = iis[0]
                for k in range(1, len(iis) + 1):
                    if k == len(iis) or iis[k] != iis[k - 1] + 1:
                        y = j * 100.0 + (100.0 if dj > 0 else 0.0)
                        y0, y1 = (y - 8.0, y) if dj > 0 else (y, y + 8.0)
                        a.box('FSteel', s * 100.0, iis[k - 1] * 100.0 + 100.0, y0, y1, ROOF - 6.0, DECK + 5.0)
                        runs += 1
                        if k < len(iis):
                            s = iis[k]
    P.bake(a)
    return runs


def trenches():
    a = K.Asm('Trenches', (8000.0, 0.0, ROOF))
    for x0, x1, y0, y1 in TRENCHES:
        along_x = (x1 - x0) > (y1 - y0)
        a.box('Ink', x0, x1, y0, y1, ROOF - 4.0, ROOF - 2.0)                  # trench floor
        if along_x:
            a.box('Graphite', x0, x1, y0, y0 + 4.0, ROOF - 4.0, DECK + 1.0)
            a.box('Graphite', x0, x1, y1 - 4.0, y1, ROOF - 4.0, DECK + 1.0)
            x = x0
            while x < x1 - 1.0:
                xe = min(x + 120.0, x1)
                a.box('Tread', x + 1.0, xe - 1.0, y0 + 5.0, y1 - 5.0, DECK - 1.0, DECK + 1.0)
                for bx in (x + 12.0, xe - 12.0):
                    for by in (y0 + 12.0, y1 - 12.0):
                        a.box('FSteelLight', bx - 2.5, bx + 2.5, by - 2.5, by + 2.5, DECK + 1.0, DECK + 1.8)
                x = xe
        else:
            a.box('Graphite', x0, x0 + 4.0, y0, y1, ROOF - 4.0, DECK + 1.0)
            a.box('Graphite', x1 - 4.0, x1, y0, y1, ROOF - 4.0, DECK + 1.0)
            y = y0
            while y < y1 - 1.0:
                ye = min(y + 120.0, y1)
                a.box('Tread', x0 + 5.0, x1 - 5.0, y + 1.0, ye - 1.0, DECK - 1.0, DECK + 1.0)
                for bx in (x0 + 12.0, x1 - 12.0):
                    for by in (y + 12.0, ye - 12.0):
                        a.box('FSteelLight', bx - 2.5, bx + 2.5, by - 2.5, by + 2.5, DECK + 1.0, DECK + 1.8)
                y = ye
    P.bake(a)


# ---- cooling stacks ------------------------------------------------------------------------------
def cooling_stack(key):
    cx, cy, R, top = STACKS[key]
    a = K.Asm('Stack' + key, (cx, cy, ROOF))
    h = top - DECK
    # plinth: a graphite drum with a cast collar, full collision radius
    a.lathe('Graphite', cx, cy, [(DECK - 2.0, R), (DECK + 60.0, R)], n=32)
    a.lathe('FCast', cx, cy, [(DECK + 60.0, R - 4.0), (DECK + 140.0, R - 4.0), (DECK + 170.0, R - 22.0)], n=32)
    # the shell: a gentle hyperbolic waist, cast in 3 m lifts with a dark lift joint
    z0 = DECK + 170.0
    lifts = max(2, int(round((top - 160.0 - z0) / 300.0)))
    lh = (top - 160.0 - z0) / lifts

    def r_at(z):
        t = (z - z0) / (top - z0)
        return (R - 22.0) * (1.0 - 0.10 * math.sin(math.pi * min(1.0, t * 1.15)))

    for k in range(lifts):
        za, zb = z0 + k * lh, z0 + (k + 1) * lh
        prof = [(za + (zb - za) * s / 3.0, r_at(za + (zb - za) * s / 3.0)) for s in range(4)]
        a.lathe('FCast', cx, cy, prof, n=32)
        a.lathe('Ink', cx, cy, [(zb - 3.0, r_at(zb) + 1.0), (zb + 3.0, r_at(zb) + 1.0)], n=32)
    # steel bands at every other lift
    for k in range(1, lifts, 2):
        zb = z0 + k * lh
        a.lathe('FSteel', cx, cy, [(zb - 18.0, r_at(zb) + 5.0), (zb + 18.0, r_at(zb) + 5.0)], n=32)
    # the head: a steel ring beam, a dark throat and a gallery
    rt = r_at(top - 160.0)
    a.ring('FSteel', cx, cy, rt - 16.0, rt + 2.0, top - 165.0, top, n=32)                       # open ring beam
    a.ring('FSteelLight', cx, cy, rt - 18.0, rt + 4.0, top - 6.0, top, n=32)
    a.lathe('Haze', cx, cy, [(top - 160.0, rt - 15.0), (top - 156.0, rt - 15.0)], n=32)        # dark throat
    a.ring('FSteelLight', cx, cy, rt + 2.0, rt + 95.0, top - 175.0, top - 165.0, n=32)            # gallery deck
    for k in range(32):                                                                           # posts
        a.ring_seg('FSteel', cx, cy, rt + 88.0, rt + 95.0, k * 11.25 - 0.8, k * 11.25 + 0.8, top - 165.0, top - 60.0)
    a.ring('FSteel', cx, cy, rt + 88.0, rt + 95.0, top - 66.0, top - 60.0, n=32)                  # top rail
    a.ring('FSteel', cx, cy, rt + 88.0, rt + 95.0, top - 118.0, top - 113.0, n=32)                # knee rail
    for k in range(0, 32, 4):                                                                     # brackets
        ang = math.radians(k * 11.25)
        bx, by = math.cos(ang), math.sin(ang)
        pts = [(rt, top - 175.0), (rt + 90.0, top - 175.0), (rt, top - 280.0)]
        rings = []
        for off in (-3.0, 3.0):
            ox, oy = -by * off, bx * off
            rings.append([(cx + bx * r + ox, cy + by * r + oy, z) for r, z in pts])
        a.solid('FSteel', rings)
    # ladder and cage on the side facing the court (-x)
    lx = cx - (R - 22.0) - 30.0          # ladder plane, on standoffs clear of the shell's widest lift
    for side in (-24.0, 24.0):
        a.box('FSteel', lx - 6.0, lx, cy + side - 3.0, cy + side + 3.0, DECK + 170.0, top - 165.0)
    z = DECK + 200.0
    while z < top - 180.0:
        a.box('FSteelLight', lx - 5.0, lx - 1.0, cy - 24.0, cy + 24.0, z, z + 4.0)
        z += 30.0
    z = DECK + 260.0
    while z < top - 180.0:
        a.box('FSteel', lx, cx - r_at(z) + 2.0, cy - 3.0, cy + 3.0, z, z + 6.0)            # standoffs
        z += 360.0
    z = DECK + 400.0
    while z < top - 180.0:
        a.box('FSteel', lx - 76.0, lx, cy - 40.0, cy - 36.0, z, z + 5.0)
        a.box('FSteel', lx - 76.0, lx, cy + 36.0, cy + 40.0, z, z + 5.0)
        a.box('FSteel', lx - 80.0, lx - 76.0, cy - 40.0, cy + 40.0, z, z + 5.0)
        z += 180.0
    for side in (-38.0, 0.0, 38.0):                                                           # cage straps
        a.box('FSteel', lx - 80.0 if side == 0.0 else lx - 76.0, lx - 76.0 if side == 0.0 else lx - 72.0,
              cy + side - 2.0, cy + side + 2.0, DECK + 400.0, top - 175.0)
    if key == 'C':   # one restrained team beacon on the tallest stack
        a.box('Glow', cx - rt - 96.0, cx - rt - 92.0, cy - 30.0, cy + 30.0, top - 64.0, top - 60.0)
    # feed pipe collars where the trench meets the plinth
    return P.bake(a)


def fan_cell(key):
    cx, cy, R, top = FANS[key]
    a = K.Asm('FanCell' + key, (cx, cy, ROOF))
    a.lathe('Graphite', cx, cy, [(DECK - 2.0, R), (DECK + 50.0, R)], n=24)
    a.lathe('Corr', cx, cy, [(DECK + 50.0, R - 10.0), (top - 140.0, R - 10.0)], n=24)
    z = DECK + 150.0
    while z < top - 150.0:
        a.lathe('FSteel', cx, cy, [(z - 8.0, R - 4.0), (z + 8.0, R - 4.0)], n=24)
        z += 300.0
    for k in range(0, 24, 6):                       # vertical stiffeners
        a.ring_seg('FSteel', cx, cy, R - 10.0, R - 2.0, k * 15.0 - 2.0, k * 15.0 + 2.0, DECK + 50.0, top - 140.0)
    # fan shroud: a flared velocity stack
    a.lathe('Haze', cx, cy, [(top - 140.0, R - 15.0), (top - 136.0, R - 15.0)], n=24)          # dark plenum
    a.ring('FSteelLight', cx, cy, R - 16.0, R - 4.0, top - 140.0, top - 60.0, n=24, turn=-7.5)  # open shroud
    a.ring('FSteelLight', cx, cy, R - 12.0, R, top - 60.0, top, n=24, turn=-7.5)
    a.ring('FSteel', cx, cy, R - 14.0, R + 4.0, top - 6.0, top, n=24, turn=-7.5)
    # fan: hub and seven blades just below the rim, a motor bridge across the top
    a.lathe('FSteel', cx, cy, [(top - 98.0, 36.0), (top - 60.0, 36.0), (top - 52.0, 20.0)], n=16)
    for k in range(7):
        a.ring_seg('FSteelLight', cx, cy, 40.0, R - 30.0, k * 51.43, k * 51.43 + 16.0, top - 92.0, top - 86.0)
    a.box('FSteel', cx - R + 10.0, cx + R - 10.0, cy - 8.0, cy + 8.0, top - 30.0, top - 14.0)
    a.box('FSteel', cx - 40.0, cx + 40.0, cy - 30.0, cy + 30.0, top - 52.0, top - 14.0)
    # a hot-air shimmer line is too much here; a single amber status lamp on the access side instead
    a.box('Lamp', cx - R - 2.0, cx - R + 2.0, cy - 8.0, cy + 8.0, DECK + 180.0, DECK + 196.0)
    return P.bake(a)


# ---- switchgear, manifolds and the generator enclosure ------------------------------------------
def switchgear():
    a = K.Asm('Switchgear', (9500.0, 0.0, ROOF))
    for x0, x1 in SWITCH:
        y0, y1, zt = -900.0, 900.0, 2300.0
        a.box('Ink', x0 - 4.0, x1 + 4.0, y0 - 4.0, y1 + 4.0, ROOF - 2.0, DECK + 12.0)      # plinth
        n = 15
        step = (y1 - y0) / n
        for k in range(n):
            ya, yb = y0 + k * step, y0 + (k + 1) * step
            a.box('FSteelLight', x0, x1, ya + 1.0, yb - 1.0, DECK + 12.0, zt - 30.0)         # cabinet
            for fx, out in ((x0, -1.0), (x1, 1.0)):
                face = fx + out * 0.5
                lo, hi = min(fx, face), max(fx, face)
                if k % 3 == 1:                                                              # louvred section
                    z = DECK + 60.0
                    while z < zt - 90.0:
                        a.box('Ink', lo - out * 0.0, hi, ya + 18.0, yb - 18.0, z, z + 5.0)
                        z += 14.0
                else:                                                                       # door
                    a.box('Ink', lo, hi, ya + 8.0, ya + 9.0, DECK + 30.0, zt - 50.0)
                    a.box('Ink', lo, hi, yb - 9.0, yb - 8.0, DECK + 30.0, zt - 50.0)
                    a.box('FSteel', min(fx, fx + out * 3.0), max(fx, fx + out * 3.0), yb - 26.0, yb - 20.0,
                          DECK + 120.0, DECK + 150.0)                                       # handle
                    if k % 3 == 0:
                        a.box('Lamp', min(fx, fx + out * 1.5), max(fx, fx + out * 1.5), ya + 24.0, ya + 34.0,
                              zt - 80.0, zt - 70.0)
        a.box('FSteel', x0 - 6.0, x1 + 6.0, y0 - 6.0, y1 + 6.0, zt - 30.0, zt - 18.0)       # roof sheet
        a.box('FSteel', x0 + 10.0, x1 - 10.0, y0, y1, zt - 18.0, zt)                        # cable tray
        for k in range(12):
            yy = y0 + 70.0 + k * 140.0
            a.box('Ink', x0 + 18.0, x1 - 18.0, yy, yy + 60.0, zt - 12.0, zt - 2.0)          # bundles
    return P.bake(a)


def hcyl(a, mat, cx, cz, r, stations, n=20):
    """A horizontal solid along y; stations are (y, radius scale) pairs"""
    rings = []
    for y, k in stations:
        rings.append([(cx + r * k * math.cos(2 * math.pi * i / n), y, cz + r * k * math.sin(2 * math.pi * i / n))
                      for i in range(n)])
    a.solid(mat, rings)


def manifolds():
    """Shell-and-tube heat exchangers on cast plinths, filling the two rear collision walls"""
    a = K.Asm('Exchangers', (12200.0, 0.0, ROOF))
    x0, x1, cx = 12100.0, 12300.0, 12200.0
    for y0, y1 in MANIFOLDS:
        a.box('Graphite', x0, x1, y0, y1, ROOF - 2.0, DECK + 40.0)                       # plinth
        a.box('FCast', x0 + 6.0, x1 - 6.0, y0 + 6.0, y1 - 6.0, DECK + 40.0, DECK + 56.0)
        # the shell: r 94 centred at z 2200, dished heads, flanged channel at one end
        ya, yb = y0 + 70.0, y1 - 150.0
        hcyl(a, 'FSteelLight', cx, 2200.0, 94.0, [(ya, 1.0), (yb, 1.0)])
        hcyl(a, 'FSteelLight', cx, 2200.0, 94.0, [(ya, 1.0), (ya - 24.0, 0.86), (ya - 40.0, 0.55), (ya - 46.0, 0.2)])
        hcyl(a, 'FSteel', cx, 2200.0, 100.0, [(yb, 1.0), (yb + 14.0, 1.0)])                # body flange
        hcyl(a, 'FSteel', cx, 2200.0, 92.0, [(yb + 14.0, 1.0), (y1 - 40.0, 1.0)])          # channel
        hcyl(a, 'FSteel', cx, 2200.0, 100.0, [(y1 - 40.0, 1.0), (y1 - 26.0, 1.0)])         # cover flange
        hcyl(a, 'FSteelLight', cx, 2200.0, 92.0, [(y1 - 26.0, 1.0), (y1 - 14.0, 0.6)])
        for fy in (yb, y1 - 40.0):                                                         # flange bolts
            for k in range(16):
                t = 2 * math.pi * (k + 0.5) / 16
                bx, bz = cx + 97.0 * math.cos(t), 2200.0 + 97.0 * math.sin(t)
                a.box('Ink', bx - 3.0, bx + 3.0, fy - 3.0, fy + 17.0, bz - 3.0, bz + 3.0)
        # shell girth seams
        y = ya + 300.0
        while y < yb - 100.0:
            hcyl(a, 'FSteel', cx, 2200.0, 96.0, [(y - 3.0, 1.0), (y + 3.0, 1.0)])
            y += 300.0
        # saddles
        for sy in (ya + 120.0, yb - 120.0):
            a.box('FSteel', cx - 80.0, cx + 80.0, sy - 14.0, sy + 14.0, DECK + 56.0, DECK + 72.0)
            a.solid('FSteel', [[(cx - 70.0, sy - 8.0, DECK + 72.0), (cx + 70.0, sy - 8.0, DECK + 72.0),
                                (cx + 40.0, sy - 8.0, 2140.0), (cx - 40.0, sy - 8.0, 2140.0)],
                               [(cx - 70.0, sy + 8.0, DECK + 72.0), (cx + 70.0, sy + 8.0, DECK + 72.0),
                                (cx + 40.0, sy + 8.0, 2140.0), (cx - 40.0, sy + 8.0, 2140.0)]])
        # header on top, fed by riser nozzles
        hcyl(a, 'FSteel', cx, 2352.0, 34.0, [(y0 + 30.0, 1.0), (y1 - 30.0, 1.0)])
        for hy in (y0 + 30.0, y1 - 30.0):
            hcyl(a, 'FSteelLight', cx, 2352.0, 40.0, [(hy - 6.0, 1.0), (hy + 6.0, 1.0)])
        y = ya + 150.0
        while y < yb - 60.0:
            a.lathe('FSteel', cx, y, [(2280.0, 18.0), (2330.0, 18.0)], n=12)
            a.lathe('FSteelLight', cx, y, [(2290.0, 24.0), (2296.0, 24.0)], n=12)
            y += 300.0
        # nameplate and a status lamp on the court-facing end
        a.box('FSteelLight', x0 - 1.0, x0, y0 + 90.0, y0 + 150.0, 2120.0, 2150.0)
        a.box('Lamp', x0 - 2.0, x0, y0 + 160.0, y0 + 172.0, 2128.0, 2140.0)
    return P.bake(a)


def parapets():
    """The 7 m walls at the gantry end of the roof: cast panels, coping and a cable tray"""
    a = K.Asm('Parapets', (5600.0, 0.0, ROOF))
    X = 5600.0
    for y0, y1 in ((-3500.0, -1000.0), (1000.0, 5500.0)):
        a.box('FSteel', X - 2.0, X + 6.0, y0, y1, 2690.0, 2706.0)                            # coping
        a.box('Graphite', X, X + 3.0, y0, y1, DECK, DECK + 40.0)                             # kick plate
        y = y0
        while y < y1 - 1.0:                                                                  # panels
            ye = min(y + 250.0, y1)
            for za, zb in ((DECK + 40.0, 2360.0), (2360.0, 2690.0)):
                a.box('FCast', X, X + 2.0, y + 1.0, ye - 1.0, za + 0.5, zb - 0.5)
            y = ye
        y = y0 + 125.0
        while y < y1 - 60.0:                                                                 # tray brackets
            a.box('FSteel', X, X + 34.0, y - 3.0, y + 3.0, 2520.0, 2526.0)
            a.box('FSteel', X, X + 4.0, y - 3.0, y + 3.0, 2470.0, 2526.0)
            y += 250.0
        a.box('FSteelLight', X + 4.0, X + 36.0, y0 + 20.0, y1 - 20.0, 2526.0, 2530.0)        # tray
        a.box('FSteelLight', X + 32.0, X + 36.0, y0 + 20.0, y1 - 20.0, 2530.0, 2546.0)
        for off in (10.0, 18.0, 26.0):
            a.box('Ink', X + off - 3.0, X + off + 3.0, y0 + 20.0, y1 - 20.0, 2530.0, 2537.0)
    return P.bake(a)


def nozzles():
    """Flanged pipe stubs where each service trench meets a stack or fan plinth"""
    a = K.Asm('Nozzles', (8000.0, 0.0, ROOF))
    for x, y0, y1 in ((6200.0, -1380.0, -1180.0), (6200.0, 1180.0, 1480.0)):
        yy = y0 if y0 < 0 else y1                    # the end that touches the plinth
        dy = -1.0 if y0 < 0 else 1.0
        hcyl(a, 'FSteel', x, DECK + 24.0, 18.0, [(yy - dy * 40.0, 1.0), (yy + dy * 6.0, 1.0)], n=12)
        hcyl(a, 'FSteelLight', x, DECK + 24.0, 25.0, [(yy - dy * 10.0, 1.0), (yy, 1.0)], n=12)
    for y, s in ((-385.0, -1.0), (385.0, 1.0)):
        hcyl(a, 'FSteel', 7400.0, DECK + 24.0, 18.0, [(y + s * 40.0, 1.0), (y - s * 6.0, 1.0)], n=12)
        hcyl(a, 'FSteelLight', 7400.0, DECK + 24.0, 25.0, [(y + s * 10.0, 1.0), (y, 1.0)], n=12)
    return P.bake(a)


def generator_hall():
    x0, x1, y0, y1, zt = GENSET
    a = K.Asm('GeneratorHall', ((x0 + x1) / 2, (y0 + y1) / 2, ROOF))
    a.box('Graphite', x0 - 6.0, x1 + 6.0, y0 - 6.0, y1 + 6.0, ROOF - 2.0, DECK + 30.0)
    a.box('Corr', x0 + 8.0, x1 - 8.0, y0 + 8.0, y1 - 8.0, DECK + 30.0, zt - 24.0)
    for px in (x0, x1 - 16.0):
        for py in (y0, y1 - 16.0):
            a.box('FSteel', px, px + 16.0, py, py + 16.0, DECK + 30.0, zt - 24.0)           # corner posts
    for z in (DECK + 30.0, DECK + 200.0, zt - 40.0):
        a.box('FSteel', x0 + 2.0, x1 - 2.0, y0 + 2.0, y0 + 10.0, z, z + 16.0)
        a.box('FSteel', x0 + 2.0, x1 - 2.0, y1 - 10.0, y1 - 2.0, z, z + 16.0)
        a.box('FSteel', x0 + 2.0, x0 + 10.0, y0 + 2.0, y1 - 2.0, z, z + 16.0)
        a.box('FSteel', x1 - 10.0, x1 - 2.0, y0 + 2.0, y1 - 2.0, z, z + 16.0)
    # intake louvre banks on the court face, a double door on the -y face
    for yc in (y0 + 200.0, y1 - 200.0):
        a.box('FSteel', x0 + 4.0, x0 + 8.0, yc - 130.0, yc + 130.0, DECK + 60.0, DECK + 190.0)
        z = DECK + 70.0
        while z < DECK + 182.0:
            a.box('Ink', x0 + 2.0, x0 + 5.0, yc - 120.0, yc + 120.0, z, z + 5.0)
            z += 12.0
    a.box('Ink', x0 + 300.0, x0 + 500.0, y0 + 4.0, y0 + 8.0, DECK + 30.0, DECK + 250.0)
    a.box('FSteelLight', x0 + 304.0, x0 + 398.0, y0 + 2.0, y0 + 6.0, DECK + 32.0, DECK + 246.0)
    a.box('FSteelLight', x0 + 402.0, x0 + 496.0, y0 + 2.0, y0 + 6.0, DECK + 32.0, DECK + 246.0)
    a.box('Lamp', x0 + 380.0, x0 + 420.0, y0 + 0.0, y0 + 4.0, DECK + 266.0, DECK + 274.0)
    # roof: a steel cap and two exhaust silencers
    a.box('FSteel', x0 - 4.0, x1 + 4.0, y0 - 4.0, y1 + 4.0, zt - 24.0, zt)
    for sy in (y0 + 250.0, y1 - 250.0):
        a.lathe('FSteel', x1 - 200.0, sy, [(zt, 42.0), (zt + 20.0, 42.0), (zt + 20.0, 34.0), (zt + 200.0, 34.0),
                                           (zt + 210.0, 38.0)], n=16)
        a.lathe('Haze', x1 - 200.0, sy, [(zt + 210.0, 31.0), (zt + 212.0, 31.0)], n=16)
    return P.bake(a)


HIDE = ['Study_CoolingAndDistributionDeck', 'Study_GeneratorSet0', 'Study_GeneratorSet1']


def build():
    K.load_mats(roof_materials())
    P.clear()
    P.hide_visual(HIDE)
    cells = roof_cells()
    REPORT['cells'] = len(cells)
    REPORT['slabs'] = deck(cells)
    REPORT['edges'] = edges(cells)
    trenches()
    for k in STACKS:
        cooling_stack(k)
    for k in FANS:
        fan_cell(k)
    switchgear()
    manifolds()
    parapets()
    nozzles()
    generator_hall()
    K.les.save_current_level()
    return REPORT


build()
