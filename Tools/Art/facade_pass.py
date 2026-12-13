"""Pass 2: blue base facade fidelity (runs in Lvl_BRInduction_FacadePass).

Keeps the facade's composition (towers, banners, insignia, gateways, gantry) and improves its execution:
  1. material refinement: per-component material overrides on the facade art meshes, so the shared
     materials and meshes stay untouched. Original slots are recorded in Saved/facade_overrides.json
     and restore() puts them back.
  2. new assemblies (tagged FacadePass): structural joints, plinths, recessed mechanical bays.

Re-running build() restores the overrides, clears the FacadePass actors and rebuilds everything.
"""
import importlib
import json
import os
import sys

import unreal as ue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import induction_kit as K  # noqa: E402
importlib.reload(K)

MAP = 'Lvl_BRInduction_FacadePass'
FOLDER = '/Game/BombingRun/Induction/Facade'
P = K.Pass(MAP, FOLDER, 'Prototype/Facade', 'FacadePass', 'Facade_')
RECORD = 'C:/Dev/BombingRun/Saved/facade_overrides.json'
REPORT = {}

METAL = '/Game/SciFi_Cliff/Materials/Tiled/MI_metal'
CAST = '/Game/BombingRun/Induction/Surfaces/MI_RelayCast'


def facade_materials():
    m = {}
    m['FSteel'] = K.make_mi(FOLDER, 'MI_FacadeSteel', METAL,
                            scalars={'Global_roughness': 0.38},
                            vectors={'Base Color': (0.050, 0.056, 0.064)})
    m['FSteelLight'] = K.make_mi(FOLDER, 'MI_FacadeSteelLight', METAL,
                                 scalars={'Global_roughness': 0.44},
                                 vectors={'Base Color': (0.20, 0.215, 0.23)})
    m['FCast'] = K.make_mi(FOLDER, 'MI_FacadeCast', CAST,
                           scalars={'WallTile': 480.0},
                           vectors={'WallTint': (0.76, 0.79, 0.82)})
    return m


# which facade art meshes get refined materials: shared material name -> facade material key
SWAP = {
    'MI_Foundry_Trim': 'FSteel',
    'MI_Bone': 'FCast',
    'MI_Foundry_Concrete': 'FCast',   # beige scanned concrete: the tan balcony fronts and pier stone
}
# per-actor swaps where a shared material reads wrong at facade scale
ACTOR_SWAP = {
    'Induction_GateHardware': {'MI_Brass': 'FSteelLight'},   # portal frames read as tan paint
    'Court_ApronTall': {'MI_Brass': 'FSteelLight'},          # balcony fronts by the gate ramps
    'Induction_CanyonIntake': {'MI_wall_01': 'FCast'},       # beige kit panel beside Gate 01
    'Induction_Intake0': {'MI_Metal_01': 'FSteelLight', 'MI_Metal_02': 'FSteel'},
    'Induction_Intake1': {'MI_Metal_01': 'FSteelLight', 'MI_Metal_02': 'FSteel'},
    'Induction_Intake2': {'MI_Metal_01': 'FSteelLight', 'MI_Metal_02': 'FSteel'},
}


def facade_components():
    """Art mesh components on the blue base exterior (not blockout cubes, not court or rooftop work)"""
    for a in K.eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(('Facade_', 'Block_', 'Blue_Start', 'Mid_')):
            continue
        if lab.startswith('Court_') and lab != 'Court_ApronTall':
            continue
        o, e = a.get_actor_bounds(False)
        if lab != 'Court_ApronTall' and not (2000 < o.x < 6200 and abs(o.y) < 5800 and o.z > -300 and e.x < 1800):
            continue
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            sm = c.static_mesh
            if sm is None or sm.get_name() == 'Cube':
                continue
            yield a, lab, c


def restore():
    if not os.path.exists(RECORD):
        return 0
    rec = json.load(open(RECORD))
    n = 0
    for a, lab, c in facade_components():
        key = '%s|%s' % (lab, c.get_name())
        for i, path in rec.get(key, {}).items():
            c.set_material(int(i), ue.load_asset(path) if path else None)
            n += 1
    return n


def refine(mats):
    rec = json.load(open(RECORD)) if os.path.exists(RECORD) else {}
    n = 0
    for a, lab, c in facade_components():
        key = '%s|%s' % (lab, c.get_name())
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            table = dict(SWAP, **ACTOR_SWAP.get(lab, {}))
            if m is None or m.get_name() not in table:
                continue
            rec.setdefault(key, {})[str(i)] = m.get_path_name().split('.')[0]
            c.set_material(i, mats[table[m.get_name()]])
            n += 1
    json.dump(rec, open(RECORD, 'w'), indent=1)
    return n



# ---- new assemblies ---------------------------------------------------------------------------------
GIRDERS = ((4249.0, 4275.0, 4415.0, 4440.0), (5009.0, 5035.0, 5175.0, 5200.0))  # flange x0, web x0, web x1, flange x1
TOP_FLANGE = 2740.0
UNDER = ((0.0, 2570.0), (760.0, 2570.0), (1510.0, 2510.0), (2180.0, 2380.0))   # girder soffit by |y|


def under(y):
    y = abs(y)
    for (y0, z0), (y1, z1) in zip(UNDER, UNDER[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return UNDER[-1][1]


def plate_x(a, mat, x0, x1, pts):
    """A plate in a YZ outline (convex), thickness along x"""
    a.solid(mat, [[(x0, y, z) for y, z in pts], [(x1, y, z) for y, z in pts]])


def bolts_x(a, x, out, ys, zs, s=7.0):
    """Bolt heads on a plate face at x, standing out by out (sign gives the direction)"""
    for y in ys:
        for z in zs:
            a.box('FSteelLight', min(x, x + out), max(x, x + out), y - s, y + s, z - s, z + s)


def gantry_joints():
    a = K.Asm('GantryJoints', (4700.0, 0.0, 2400.0))
    for fx0, wx0, wx1, fx1 in GIRDERS:
        # web stiffeners, both faces, following the arched soffit
        y = -2025.0
        while y <= 2026.0:
            zb = under(y) + 52.0
            for x0, x1 in ((fx0 + 2, wx0), (wx1, fx1 - 2)):
                a.box('FSteel', x0, x1, y - 2.5, y + 2.5, zb, TOP_FLANGE)
            y += 375.0
        # knee-brace gussets where the braces meet the soffit, a plate each side of the brace
        bx0, bx1 = fx0 - 30.0, fx1 + 10.0
        for sgn in (1.0, -1.0):
            ys = [1070.0, 1450.0]
            pts = [(sgn * ys[0], under(ys[0]) + 40.0), (sgn * ys[1], under(ys[1]) + 40.0),
                   (sgn * ys[1], under(ys[1]) - 120.0), (sgn * 1170.0, under(1170.0) - 150.0)]
            if sgn < 0:
                pts = pts[::-1]
            for x0, x1 in ((bx0 - 10.0, bx0), (bx1, bx1 + 10.0)):
                plate_x(a, 'FSteel', x0, x1, pts)
            zc = under(1260.0) - 50.0
            bolts_x(a, bx0 - 10.0, -4.0, [sgn * 1180.0, sgn * 1260.0, sgn * 1340.0], [zc - 30.0, zc + 30.0])
            bolts_x(a, bx1 + 10.0, 4.0, [sgn * 1180.0, sgn * 1260.0, sgn * 1340.0], [zc - 30.0, zc + 30.0])
            # brace foot: a base plate on the tower cheek with two fins and bolts
            yf = sgn * 2185.0
            yo = sgn * 2150.0
            a.box('FSteel', bx0 - 10.0, bx1 + 10.0, min(yf, yo), max(yf, yo), 1940.0, 2175.0)
            for xf in (bx0 + 20.0, bx1 - 20.0):
                a.box('FSteel', xf - 3.0, xf + 3.0, min(yo, sgn * 2095.0), max(yo, sgn * 2095.0), 1960.0, 2060.0)
            for xb in (bx0 + 5.0, bx1 - 5.0):
                for zb in (1965.0, 2150.0):
                    a.box('FSteelLight', xb - 7.0, xb + 7.0, min(yo, yo - sgn * 4.0), max(yo, yo - sgn * 4.0), zb - 7.0, zb + 7.0)
            # girder end: bearing pad on a cast corbel growing out of the tower cheek
            yc = sgn * 2185.0
            a.box('FSteelLight', fx0 - 6.0, fx1 + 6.0, min(yc, sgn * 2075.0), max(yc, sgn * 2075.0), 2364.0, 2380.0)
            cor = [(yc, 2364.0), (sgn * 2060.0, 2364.0), (sgn * 2060.0, 2330.0), (yc, 2200.0)]
            if sgn < 0:
                cor = cor[::-1]
            plate_x(a, 'FCast', fx0 - 14.0, fx1 + 14.0, cor)
    return P.bake(a)


def tower_plinth():
    """North tower foot: a cast plinth with a battered cap and a recessed louvre bay between the legs"""
    a = K.Asm('TowerPlinth', (3950.0, 2700.0, 0.0))
    X0, XB, XR = 3795.0, 3935.0, 4110.0     # front face, top of the batter, back
    legs = ((2090.0, 2346.0), (3054.0, 3290.0))
    for y0, y1 in legs:
        a.box('Graphite', X0 - 8.0, XR, y0 - 8.0, y1 + 8.0, 0.0, 56.0)                 # base course
        a.chamfer_block('FCast', X0, XR, y0, y1, 60.0, 360.0, 10.0, 0.0)
        a.xsection('FCast', [X0, XB], y0, y1, lambda x: 360.0, lambda x: 360.0 + (x - X0) * 0.86)
        a.box('FCast', XB, XR, y0, y1, 360.0, 480.0)
        a.box('Ink', X0 - 1.0, X0, y0 + 30.0, y1 - 30.0, 196.0, 204.0)                 # form joint
    # the bay: reveals, head, back wall, louvres and mullions
    b0, b1 = 2346.0, 3054.0
    a.box('Graphite', X0 - 8.0, XR, b0, b1, 0.0, 40.0)                                  # sill
    a.box('Graphite', 3905.0, XR, b0, b1, 40.0, 330.0)                                  # back wall
    a.box('FCast', X0, XR, b0, b1, 330.0, 360.0)                                        # head
    a.xsection('FCast', [X0, XB], b0, b1, lambda x: 360.0, lambda x: 360.0 + (x - X0) * 0.86)
    a.box('FCast', XB, XR, b0, b1, 360.0, 480.0)
    a.box('Glow', X0 - 3.0, X0, b0 + 60.0, b1 - 60.0, 318.0, 324.0)                     # one restrained team line
    y = b0
    while y < b1 - 1.0:
        a.box('FSteel', 3850.0, 3905.0, max(b0, y - 6.0), min(b1, y + 6.0), 40.0, 330.0)  # mullions
        y += (b1 - b0) / 4.0
    a.box('FSteel', 3850.0, 3905.0, b1 - 6.0, b1, 40.0, 330.0)
    z = 56.0
    while z < 316.0:
        a.solid('FSteel', [[(3862.0, y_, z), (3900.0, y_, z + 16.0), (3900.0, y_, z + 22.0), (3862.0, y_, z + 6.0)]
                           for y_ in (b0, b1)])
        z += 26.0
    return P.bake(a)


def build():
    mats = facade_materials()
    K.load_mats(dict(mats))
    REPORT['restored'] = restore()
    P.clear()
    REPORT['swapped'] = refine(mats)
    REPORT['joints'] = bool(gantry_joints())
    # the gantry stiffeners, gussets and brace feet collide as their own triangles (Collision/exterior_fit.py, 2026-12-13)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['Facade_GantryJoints'], save=False)
    REPORT['plinth'] = bool(tower_plinth())
    # the plinth stands 480 cm tall and 300 cm proud of the tower leg blockout: it collides as its own triangles
    # (Collision/exterior_fit.py, 2026-12-13)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['Facade_TowerPlinth'], save=False)
    K.les.save_current_level()
    return REPORT

build()
