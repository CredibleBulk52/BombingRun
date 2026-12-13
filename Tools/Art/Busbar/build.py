"""Basin busbar run (mock-up, Blue first). Replaces the pink 'confined current' tubes.

Story: the collectors under the grates turn the melt's heat into current. Copper collector bars
cross the basin under the grates, tap into a three-phase laminated spine in the open channel, and
the spine climbs into a terminal housing on the Induction core (Z1_Dynamo) that the goal sits on.

Kill plane rule: the pit hazard (Blue_GoalRoomPit) spans z -1300..-1000. Everything in SM_Busbar_Low
stays below -1000 and keeps collision, so a ball or player touching it is already inside the hazard.
The riser and core terminal climb above the kill plane, so SM_Busbar_Riser has no collision: nothing
can come to rest there and escape the pit.

    b = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Busbar/build.py')
    b['bake']()        # meshes + hide material
    b['place']()       # actors on Blue, old Feed_ slots hidden
    b['restore']()     # remove the mock-up and show the old tubes again
Coordinates are world centimetres (Blue base).
"""
import math
import runpy
from pathlib import Path

import unreal as u

art = Path(__file__).resolve().parents[1]
K = runpy.run_path(str(art / 'InductionCore/core.py'))
F = K['F']
A, lathe, ring, tube, ins, obox, load = [K[k] for k in ('A', 'lathe', 'ring', 'tube', 'ins', 'obox', 'load')]
tri, bolt_row, bolt_ring, norm, cross, add, sub, mul, dot, disk = [F[k] for k in
    ('tri', 'bolt_row', 'bolt_ring', 'norm', 'cross', 'add', 'sub', 'mul', 'dot', 'disk')]
fit = runpy.run_path(str(art / 'CollisionFit/stage.py'))
ed = u.get_editor_subsystem(u.EditorActorSubsystem)
db = u.get_editor_subsystem(u.EditorAssetSubsystem)
DEST = '/Game/BombingRun/Induction/Busbar'
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

MELT = -1281          # melt bed surface
PHASES = (-330, 0, 330)
ZC = -1110            # spine centreline (top -1020, clamps to -1008: under the kill plane)
H = 180               # lamination height
LAM, GAP, NLAM = 13, 11, 6
X0, XB = 9560, 12100  # spine start, first bend
CROSS = [(9530, 2530), (9960, 2530), (10390, 2530), (10820, 2530), (11530, 980), (11800, 980), (12070, 980)]
STATIONS = (9745, 10175, 10605, 11175, 11665, 11935)
JOINTS = (9850, 10960)
ZT = -665             # terminal height at the core
BUSH_X = 12450        # bushing tip (it runs to the housing face at 12560)


# ---- swept rounded profile -------------------------------------------------------------------------------
def rrect(w, h, r, k=4):
    """Rounded rectangle, CCW, as (b, n, nb, nn): position across (b) and along (n) plus the outward normal."""
    pts = []
    for cb, cn, a0 in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)):
        for i in range(k + 1):
            t = math.radians(a0 + 90 * i / k)
            pts.append((cb + r * math.cos(t), cn + r * math.sin(t), math.cos(t), math.sin(t)))
    return pts


def sweep(a, mat, path, ups, prof, caps=True):
    """Sweep prof along path. ups[i] is the profile 'n' axis at path[i] (perpendicular to the path)."""
    frames = []
    for i, p in enumerate(path):
        t = norm(sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        n = norm(ups[i])
        b = norm(cross(t, n))
        frames.append((t, n, b))
    s = 0.0
    lengths = [0.0]
    for p, q in zip(path, path[1:]):
        s += math.sqrt(dot(sub(q, p), sub(q, p)))
        lengths.append(s)
    perim = [0.0]
    for (b0, n0, *_), (b1, n1, *_) in zip(prof, prof[1:] + prof[:1]):
        perim.append(perim[-1] + math.hypot(b1 - b0, n1 - n0))
    ring_pts = []
    for (p, (t, n, b)) in zip(path, frames):
        ring_pts.append([(add(p, add(mul(b, pb), mul(n, pn))), norm(add(mul(b, nb), mul(n, nn)))) for pb, pn, nb, nn in prof])
    m = len(prof)
    for i in range(len(path) - 1):
        for j in range(m):
            j1 = (j + 1) % m
            (p00, n00), (p01, n01) = ring_pts[i][j], ring_pts[i][j1]
            (p10, n10), (p11, n11) = ring_pts[i + 1][j], ring_pts[i + 1][j1]
            uv = [(lengths[i] / 200, perim[j] / 200), (lengths[i] / 200, perim[j + 1] / 200),
                  (lengths[i + 1] / 200, perim[j + 1] / 200), (lengths[i + 1] / 200, perim[j] / 200)]
            tri(a, mat, [p00, p01, p11], [n00, n01, n11], [uv[0], uv[1], uv[2]])
            tri(a, mat, [p00, p11, p10], [n00, n11, n10], [uv[0], uv[2], uv[3]])
    if caps:
        for idx, sign in ((0, -1), (len(path) - 1, 1)):
            t = frames[idx][0]
            c = path[idx]
            nrm = mul(t, sign)
            pts = ring_pts[idx]
            for j in range(m):
                q0, q1 = pts[j][0], pts[(j + 1) % m][0]
                tri(a, mat, [c, q0, q1], [nrm] * 3, None, nrm)


def bar_x(a, mat, x0, x1, y, zc, w, h, r=3):
    sweep(a, mat, [(x0, y, zc), (x1, y, zc)], [Z, Z], rrect(w / 2, h / 2, r))


def bar_y(a, mat, y0, y1, x, zc, w, h, r=3):
    sweep(a, mat, [(x, y0, zc), (x, y1, zc)], [Z, Z], rrect(w / 2, h / 2, r))


def lam_offsets(n=NLAM, t=LAM, g=GAP):
    span = n * t + (n - 1) * g
    return [-span / 2 + t / 2 + i * (t + g) for i in range(n)], span


# ---- components ----------------------------------------------------------------------------------------
def spine_path(y):
    """Centre line of one phase: along +x, bend up, vertical, bend back to +x at the terminal height.
    The profile 'n' axis (lamination height) stays in the XZ plane: +z on the runs, -x on the climb."""
    R = 135
    c1 = (XB, ZC + R)
    xv = XB + R
    c2 = (xv + R, ZT - R)
    pts, ups = [(X0, y, ZC)], [Z]
    for i in range(17):
        t = math.radians(-90 + 90 * i / 16)
        pts.append((c1[0] + R * math.cos(t), y, c1[1] + R * math.sin(t)))
        ups.append((-math.cos(t), 0, -math.sin(t)))
    for i in range(17):
        t = math.radians(180 - 90 * i / 16)
        pts.append((c2[0] + R * math.cos(t), y, c2[1] + R * math.sin(t)))
        ups.append((math.cos(t), 0, math.sin(t)))
    pts.append((BUSH_X - 30, y, ZT)); ups.append(Z)
    return pts, ups


def spine(lo, hi):
    """Laminated three-phase spine. lo gets the straight run under the kill plane, hi the climb."""
    offs, span = lam_offsets()
    for y in PHASES:
        pts, ups = spine_path(y)
        for dy in offs:
            for (x0, x1) in ((X0, JOINTS[0] - 30), (JOINTS[0] + 30, JOINTS[1] - 30), (JOINTS[1] + 30, XB)):
                bar_x(lo, 'Copper', x0, x1, y + dy, ZC, LAM, H)
            lp = [(p[0], p[1] + dy, p[2]) for p in pts[1:]]
            sweep(hi, 'Copper', lp, ups[1:], rrect(LAM / 2, H / 2, 3))
        # expansion joints: each lamination becomes five thin sagging leaves between bolted palms
        for xj in JOINTS:
            for x0 in (xj - 44, xj + 30):
                lo.box('CopperDark', x0, x0 + 14, y - span / 2 - 5, y + span / 2 + 5, ZC - H / 2 - 4, ZC + H / 2 + 4, 2)
                for s_ in (-1, 1):
                    yb = y + s_ * (span / 2 + 5)
                    bolt_row(lo, 'Light', (x0 + 7, yb, ZC - 50), (x0 + 7, yb, ZC + 50), 3, (0, s_, 0), 3.2, 3, 6)
            for dy in offs:
                for k in range(5):
                    yy = y + dy - LAM / 2 + 1.3 + k * 2.6
                    path = [(xj - 31 + 62 * i / 12, yy, ZC - 22 * math.sin(math.pi * i / 12) - .8 * k) for i in range(13)]
                    sweep(lo, 'Copper' if k % 2 == 0 else 'CopperDark', path, [Z] * 13, rrect(1.1, H / 2 - 2, .8, 2))
        # spacer clamps every 260 cm along the straight run
        x = X0 + 120
        while x < XB - 60:
            if all(abs(x - j) > 80 for j in JOINTS) and all(abs(x - s) > 70 for s in STATIONS):
                clamp(lo, x, y, span)
            x += 260
        # phase marker sleeve before the climb
        lo.box('Ink', XB - 160, XB - 134, y - span / 2 - 3, y + span / 2 + 3, ZC - H / 2 - 3, ZC + H / 2 + 3, 2)


def clamp(a, x, y, span):
    w = 18
    zt, zb = ZC + H / 2, ZC - H / 2
    for s in (-1, 1):
        yy = y + s * (span / 2 + 4)
        a.box('Steel', x - w, x + w, *sorted((yy, yy + s * 8)), zb - 12, zt + 12, 2)
        bolt_row(a, 'Light', (x, yy + s * 8, zb + 8), (x, yy + s * 8, zt - 8), 3, (0, s, 0), 3.4, 3.5, 6)
    a.box('Struct', x - w, x + w, y - span / 2 - 12, y + span / 2 + 12, zt, zt + 12, 2)
    a.box('Struct', x - w, x + w, y - span / 2 - 12, y + span / 2 + 12, zb - 12, zb, 2)
    # fibre spacers between the laminations
    offs, _ = lam_offsets()
    for d0, d1 in zip(offs, offs[1:]):
        a.box('Rubber', x - w + 3, x + w - 3, y + d0 + LAM / 2, y + d1 - LAM / 2, zb + 10, zt - 10)


def station(lo, x):
    """Support frame: refractory piers, an I-beam across the channel and three post insulators."""
    zb_top = -1262
    for yy in (-560, 560):
        lo.box('Oxide', x - 34, x + 34, yy - 34, yy + 34, MELT - 25, zb_top - 26, 6)
        ring(lo, 'Oxide', (x, yy, MELT), Z, -4, 9, 33, 47, n=32)            # crusted collar where the pier meets the melt
        lo.box('Steel', x - 40, x + 40, yy - 40, yy + 40, zb_top - 26, zb_top - 20, 2)
        bolt_ring(lo, 'Light', (x, yy, zb_top - 20), Z, 30, 4, 3, 3, 6, .5)
    # rolled I-beam across the channel
    for z0, z1, hw in ((zb_top - 20, zb_top - 14, 18), (zb_top - 14, zb_top - 4, 4), (zb_top - 4, zb_top, 18)):
        lo.box('Struct', x - hw, x + hw, -600, 600, z0, z1)
    span = lam_offsets()[1]
    for y in PHASES:
        zi = zb_top
        lo.box('Alu', x - 26, x + 26, y - 26, y + 26, zi, zi + 6, 3)
        bolt_ring(lo, 'Light', (x, y, zi + 6), Z, 20, 4, 2.5, 2.5, 6, .5)
        ins(lo, 'Porcelain', (x, y, zi + 6), Z, 46, 13, 3, 25, 19, 32)
        top = zi + 52
        lo.box('Alu', x - 22, x + 22, y - 22, y + 22, top, top + 6, 3)
        # cast cradle under the pack, with side cheeks
        lo.box('Steel', x - 30, x + 30, y - span / 2 - 14, y + span / 2 + 14, top + 6, ZC - H / 2, 3)
        for s in (-1, 1):
            yy = y + s * (span / 2 + 4)
            lo.box('Steel', x - 30, x + 30, *sorted((yy, yy + s * 10)), ZC - H / 2, ZC - H / 2 + 46, 3)
            bolt_row(lo, 'Light', (x - 18, yy + s * 10, ZC - H / 2 + 26), (x + 18, yy + s * 10, ZC - H / 2 + 26), 2, (0, s, 0), 3.4, 3.5, 6)


def collectors(lo):
    """Copper collector bars under the grates, in place of the old tubes, each tapped into one phase."""
    offs, span = lam_offsets(2, 14, 10)
    zc = -1242
    h = 76
    sp = lam_offsets()[1]
    for k, (x, yend) in enumerate(CROSS):
        for dx in offs:
            bar_y(lo, 'Copper', -yend, yend, x + dx, zc, 14, h)
        # saddle clamps and melt pads every 420
        y = -yend + 120
        while y < yend - 60:
            if all(abs(y - p) > 80 for p in PHASES):
                lo.box('Steel', x - span / 2 - 10, x + span / 2 + 10, y - 16, y + 16, zc + h / 2, zc + h / 2 + 8, 2)
                for s in (-1, 1):
                    xx = x + s * (span / 2 + 4)
                    lo.box('Steel', *sorted((xx, xx + s * 7)), y - 16, y + 16, MELT - 10, zc + h / 2 + 8, 2)
            y += 420
        # bolted end palms with cable tails dropping into the melt (to the collectors)
        for s in (-1, 1):
            ye = s * yend
            lo.box('CopperDark', x - span / 2 - 6, x + span / 2 + 6, *sorted((ye, ye + s * 22)), zc - h / 2 - 4, zc + h / 2 + 4, 3)
            for dx in (-14, 14):
                tube(lo, 'Rubber', (x + dx, ye + s * 22, zc), (x + dx, ye + s * 60, MELT - 20), 6, 12)
        # tap into the assigned phase: copper tee, bolted both ways
        p = PHASES[k % 3]
        lo.box('CopperDark', x - span / 2 - 8, x + span / 2 + 8, p - sp / 2 - 8, p + sp / 2 + 8, zc + h / 2, ZC - H / 2, 2)
        for s in (-1, 1):
            xs = x + s * (span / 2 + 8)
            zb = (zc + h / 2 + ZC - H / 2) / 2
            bolt_row(lo, 'Light', (xs, p - 30, zb), (xs, p + 30, zb), 3, (s, 0, 0), 3.0, 3.0, 6)


def terminal(hi):
    """Terminal housing on the west face of the core, three porcelain wall bushings."""
    x0 = 12560
    hi.box('Tank', x0, 13000, -500, 500, -900, -420, 8)
    hi.box('Struct', x0 - 16, 13000, -520, 520, -420, -404, 4)        # roof cap with drip edge
    hi.box('Struct', x0 - 16, 13000, -516, 516, -916, -900, 4)        # plinth
    for yy in (-520, 506):                                              # front frame posts
        hi.box('Struct', x0 - 14, x0, yy, yy + 14, -900, -420, 2)
    for z in (-900, -434):                                              # front frame rails
        hi.box('Struct', x0 - 14, x0, -506, 506, z, z + 14, 2)
    for z in (-893, -427):
        bolt_row(hi, 'Light', (x0 - 14, -500, z), (x0 - 14, 500, z), 18, (-1, 0, 0), 2.6, 2.5, 6)
    for yy in (-165, 165):                                              # stiffeners between the bushings
        hi.box('Struct', x0 - 12, x0, yy - 7, yy + 7, -886, -434, 2)
    for x in range(12630, 12990, 70):                                   # side ribs
        for s_ in (-1, 1):
            hi.box('Struct', x - 6, x + 6, *sorted((s_ * 500, s_ * 512)), -900, -420, 1)
    # inspection hatch with a warning plate, and two louvre banks
    hi.box('Steel', x0 - 6, x0, -140, 140, -575, -455, 3)
    bolt_row(hi, 'Light', (x0 - 6, -128, -462), (x0 - 6, 128, -462), 8, (-1, 0, 0), 2.4, 2, 6)
    bolt_row(hi, 'Light', (x0 - 6, -128, -568), (x0 - 6, 128, -568), 8, (-1, 0, 0), 2.4, 2, 6)
    hi.box('SafetyYellow', x0 - 8, x0 - 6, -60, 60, -530, -495)
    hi.box('Ink', x0 - 9, x0 - 8, -48, 48, -522, -503)
    for i in range(6):
        z = -470 - i * 13
        for yy in (-430, 330):
            hi.box('Ink', x0 - 6, x0, yy, yy + 100, z, z + 6, 1)
    # gauges either side of the hatch
    for yy in (-245, 245):
        ring(hi, 'Alu', (x0 - 6, yy, -505), X, -6, 0, 18, 26, n=32)
        disk(hi, 'Amber', (x0 - 3, yy, -505), (-1, 0, 0), 0, 19, 32)
        hi.box('Ink', x0 - 5, x0 - 4, yy - 1.2, yy + 1.2, -508, -490)
    # team light strip under the roof cap, and hazard chevrons on the plinth
    hi.box('Lamp', x0 - 18, x0 - 14, -500, 500, -440, -436)
    for i in range(-20, 20):
        y0 = i * 26
        if i % 2 == 0:
            F['quad'](hi, 'SafetyYellow', [(x0 - 17, y0, -914), (x0 - 17, y0 + 13, -914), (x0 - 17, y0 + 25, -902), (x0 - 17, y0 + 12, -902)], (-1, 0, 0))
    # cable glands dropping from the housing into the core skirt, and an earth bar
    for yy in (-450, -190, 190, 450):
        tube(hi, 'Steel', (x0 + 50, yy, -916), (x0 + 50, yy, -1000), 11, 20)
        ring(hi, 'Alu', (x0 + 50, yy, -916), Z, -14, 0, 11, 17, n=20)
    hi.box('CopperDark', x0 - 20, x0 - 14, -480, 480, -884, -874, 1)
    span = lam_offsets()[1]
    for y in PHASES:
        ring(hi, 'Alu', (x0 - 10, y, ZT), X, -14, 0, 0, 90, n=64)                    # mounting flange
        bolt_ring(hi, 'Light', (x0 - 24, y, ZT), (-1, 0, 0), 80, 16, 3, 3, 6)
        ins(hi, 'Porcelain', (x0 - 24, y, ZT), (-1, 0, 0), x0 - 24 - BUSH_X, 36, 6, 66, 55, 48)
        torus(hi, 'Alu', (BUSH_X + 14, y, ZT), X, 80, 7)                                 # grading ring
        for deg in (45, 135, 225, 315):                                                  # its three-arm spider
            q = F['polar']((BUSH_X + 14, y, ZT), X, 0, 76, deg)
            tube(hi, 'Alu', F['polar']((BUSH_X + 14, y, ZT), X, 0, 38, deg), q, 2.5, 8)
        # status lamp under each bushing
        ring(hi, 'Alu', (x0 - 14, y, ZT - 120), X, -4, 0, 0, 16, n=24)
        lathe(hi, 'Lamp', (x0 - 18, y, ZT - 120), (-1, 0, 0), [(0, 0), (0, 12), (4, 11), (8, 7), (10, 0)], 24)
        ring(hi, 'Alu', (BUSH_X, y, ZT), X, -12, 0, 0, 38, n=32)
        tube(hi, 'CopperDark', (BUSH_X - 34, y, ZT), (BUSH_X - 12, y, ZT), 18, 24)
        # palm joining the pack to the bushing stud
        hi.box('CopperDark', BUSH_X - 62, BUSH_X - 30, y - span / 2 - 6, y + span / 2 + 6, ZT - H / 2 - 4, ZT + H / 2 + 4, 3)
        for s in (-1, 1):
            yb = y + s * (span / 2 + 6)
            bolt_row(hi, 'Light', (BUSH_X - 46, yb, ZT - 50), (BUSH_X - 46, yb, ZT + 50), 3, (0, s, 0), 3.4, 3.5, 6)
    # riser bracing: a steel portal behind the three climbing legs, with porcelain stand-offs
    xb = XB + 135 + H / 2 + 20
    for z in (-930, -840):
        hi.box('Struct', xb, xb + 32, -470, 470, z, z + 20, 2)
        for y in PHASES:
            ins(hi, 'Porcelain', (xb, y, z + 10), (-1, 0, 0), 20, 7, 1, 13, 11, 24)
    for yy in (-470, 470):
        hi.box('Struct', xb, xb + 32, yy - 16, yy + 16, -1000, -800, 2)


def torus(a, mat, c, axis, R, r, n=48, k=12):
    prof = [(r * math.cos(math.radians(t)), R + r * math.sin(math.radians(t))) for t in range(360, -1, -360 // k)]
    lathe(a, mat, c, axis, prof, n)


def build():
    lo = A('BusbarLow', (0, 0, 0))
    hi = A('BusbarRiser', (0, 0, 0))
    spine(lo, hi)
    for x in STATIONS:
        station(lo, x)
    collectors(lo)
    terminal(hi)
    return lo, hi


# ---- assets and placement ------------------------------------------------------------------------------
def mats():
    th = '/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_'
    s2 = '/Game/BombingRun/Induction/Surfaces2/MI_S2_'
    m = {k: load(th + k) for k in ('Copper', 'CopperDark', 'Porcelain', 'Alu', 'Rubber', 'SafetyYellow')}
    m.update(Steel=load(s2 + 'SteelDark'), Light=load(s2 + 'SteelLight'), Struct=load(s2 + 'Structural'), Ink=load(s2 + 'Ink'),
             Oxide=load('/Game/BombingRun/Induction/Collector/M_Kiln_Oxide'), Tank=load(th + 'TankPaint'),
             Lamp=load(th + 'LampBlue'), Amber=load(th + 'LampAmber'))
    m['Copper'], m['CopperDark'] = copper()
    return m


COPPER = '''
// Bus copper: polished on the climb, heat-tempered then oxidised close to the melt (world z).
float h = saturate((P.z + 1281.) / 230.);
float grit = Texture2DSample(Pits, PitsSampler, float2(P.x * .0021 + P.z * .003, P.y * .0021 + P.z * .017)).r;
float cloud = Texture2DSample(Pits, PitsSampler, P.xy * .0007 + P.z * .0011).r;
float3 col = lerp(float3(.60, .29, .17), float3(.93, .50, .28), .45 + .55 * cloud) * Tone;
col = lerp(float3(.45, .16, .14), col, smoothstep(.22, .55, h + .05 * (grit - .5)));
col = lerp(float3(.16, .07, .05), col, smoothstep(.0, .16, h + .05 * (grit - .5)));
RoughOut = lerp(.6, .17 + .17 * grit + .1 * (1. - Tone), smoothstep(.08, .45, h));
MetalOut = lerp(.5, 1., smoothstep(.04, .3, h));
return col;
'''


def copper():
    F['_material'].__globals__['MAT_DIR'] = DEST
    m, new = F['_material']('M_BR_BusCopper', True)
    node = F['_custom'](m, COPPER, ['P', 'Pits', 'Tone'], u.CustomMaterialOutputType.CMOT_FLOAT3, -250, 0)
    outs = []
    for name in ('RoughOut', 'MetalOut'):
        o = u.CustomOutput()
        o.set_editor_property('output_name', name)
        o.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT1)
        outs.append(o)
    node.set_editor_property('additional_outputs', outs)
    F['_wire'](F['_expr'](m, u.MaterialExpressionWorldPosition, -650, -100), node, 'P')
    t = F['_expr'](m, u.MaterialExpressionTextureObject, -650, 50)
    t.set_editor_property('texture', load('/Game/MetalMat/Textures/T_Metal2_Roughness'))
    t.set_editor_property('sampler_type', u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    F['_wire'](t, node, 'Pits')
    F['_wire'](F['_scalar'](m, 'Tone', 1.0, -650, 220), node, 'Tone')
    mel = u.MaterialEditingLibrary
    assert mel.connect_material_property(node, '', u.MaterialProperty.MP_BASE_COLOR)
    assert mel.connect_material_property(node, 'RoughOut', u.MaterialProperty.MP_ROUGHNESS)
    assert mel.connect_material_property(node, 'MetalOut', u.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m)
    db.save_loaded_asset(m, False)
    path = DEST + '/MI_BR_BusCopperDark'
    mi = load(path) if db.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        'MI_BR_BusCopperDark', DEST, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', m)
    mel.set_material_instance_scalar_parameter_value(mi, 'Tone', .62)
    mel.update_material_instance(mi)
    db.save_loaded_asset(mi, False)
    return m, mi


def hidden_material():
    path = DEST + '/M_BR_Hidden'
    if db.does_asset_exist(path):
        return load(path)
    m = u.AssetToolsHelpers.get_asset_tools().create_asset('M_BR_Hidden', DEST, u.Material, u.MaterialFactoryNew())
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_MASKED)
    c = u.MaterialEditingLibrary.create_material_expression(m, u.MaterialExpressionConstant, -300, 0)
    c.set_editor_property('r', 0.0)
    u.MaterialEditingLibrary.connect_material_property(c, '', u.MaterialProperty.MP_OPACITY_MASK)
    u.MaterialEditingLibrary.recompile_material(m)
    db.save_loaded_asset(m)
    return m


def write(shape, path, collide):
    m = mats()
    slots = [u.StaticMaterial(material_interface=m[k], material_slot_name=k) for k in shape.parts]
    mesh = fit['buffers'](u, shape)
    opts = u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=collide, enable_nanite=False,
        enable_recompute_normals=False, enable_recompute_tangents=True)
    if db.does_asset_exist(path):
        sm = load(path)
        sm.set_editor_property('static_materials', slots)
        _, status = u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm,
            u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False, enable_recompute_tangents=True),
            u.GeometryScriptMeshWriteLOD(), False)
    else:
        sm, status = u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert status == u.GeometryScriptOutcomePins.SUCCESS, path
    sm.set_editor_property('static_materials', slots)
    body = sm.get_editor_property('body_setup')
    if body:
        body.set_editor_property('collision_trace_flag',
            u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if collide else u.CollisionTraceFlag.CTF_USE_DEFAULT)
    db.save_loaded_asset(sm, False)
    return sm.get_num_triangles(0)


def bake():
    lo, hi = build()
    for k, (v, *_) in lo.parts.items():
        assert max(p.z for p in v) <= -1000.01, (k, max(p.z for p in v))
    hidden_material()
    return {'low': write(lo, DEST + '/SM_Busbar_Low', True), 'riser': write(hi, DEST + '/SM_Busbar_Riser', False)}


FEED_ACTORS = ('LC_heat', 'Kiln_Basin')


def _actors():
    return {a.get_actor_label(): a for a in ed.get_all_level_actors()}


def place(red=False):
    d = _actors()
    hide = hidden_material()
    out = []
    for name in FEED_ACTORS:
        a = d[('Red_' if red else '') + name]
        c = a.static_mesh_component
        a.modify(); c.modify()
        for i, s in enumerate(c.static_mesh.get_editor_property('static_materials')):
            if str(s.material_slot_name).startswith('Feed_'):
                c.set_material(i, hide)
                out.append((name, str(s.material_slot_name)))
    for key, collide in (('Low', True), ('Riser', False)):
        label = ('Red_' if red else '') + 'Basin_Busbar_' + key
        if label in d:
            d[label].destroy_actor()
        rot = u.Rotator(roll=0, pitch=0, yaw=180 if red else 0)
        act = ed.spawn_actor_from_object(load(DEST + '/SM_Busbar_' + key), u.Vector(0, 0, 0), rot)
        act.set_actor_label(label)
        act.set_folder_path(('RedBase/' if red else '') + 'Induction/Busbar')
        act.static_mesh_component.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
        act.set_actor_enable_collision(collide)
        if red:
            act.tags = [u.Name('RedBase'), u.Name('RedOf=Basin_Busbar_' + key)]
            team = {'Lamp': '/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_LampRed',
                    'Oxide': '/Game/BombingRun/Induction/RedTeam/M_Kiln_Oxide_Red'}
            c = act.static_mesh_component
            for i, s in enumerate(c.static_mesh.get_editor_property('static_materials')):
                if str(s.material_slot_name) in team:
                    c.set_material(i, load(team[str(s.material_slot_name)]))
    return out


def restore(red=False):
    d = _actors()
    for name in FEED_ACTORS:
        a = d[('Red_' if red else '') + name]
        c = a.static_mesh_component
        a.modify(); c.modify()
        for i, s in enumerate(c.static_mesh.get_editor_property('static_materials')):
            if str(s.material_slot_name).startswith('Feed_'):
                c.set_material(i, s.material_interface)
    for key in ('Low', 'Riser'):
        label = ('Red_' if red else '') + 'Basin_Busbar_' + key
        if label in d:
            d[label].destroy_actor()
