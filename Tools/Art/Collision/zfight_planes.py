"""For chosen pairs from zfight.py, group the coplanar contacts by plane and say whether a player can see them.

    runpy.run_path('.../zfight_planes.py', init_globals={'PAIRS': [('TH_Vault', 'TH_Walls'), ...]})

For each pair: samples up to N triangles of A (area-weighted is not needed: dense sampling), keeps those within TOL of
B facing the same way, and groups them by (axis-aligned normal, rounded plane coordinate). For each group it traces
from a sample point out along the normal: 'exposed' if nothing blocks within 15 cm (the face is open to a room).
"""
import json
import random

import unreal as ue

PAIRS = globals().get('PAIRS', [])
N = globals().get('N', 4000)
TOL = globals().get('TOL', 1.0)
zf = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/zfight.py', init_globals={'AREAS': ['__none__'],
                                  'OUT': 'C:/Dev/BombingRun/Saved/zfight_tmp.json'})
GS, GQ = ue.GeometryScript_MeshSpatial, ue.GeometryScript_MeshQueries
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
rows = {r['label']: r for r in zf['rows']}


def exposed(p, n):
    s = ue.Vector(p.x + n.x * 1.5, p.y + n.y * 1.5, p.z + n.z * 1.5)
    e = ue.Vector(p.x + n.x * 15, p.y + n.y * 15, p.z + n.z * 15)
    h = ue.SystemLibrary.line_trace_single(world, s, e, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                           ue.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return not (t and t[0])


out = {}
for a, b in PAIRS:
    A, B = zf['world_mesh'](rows[a]), zf['world_mesh'](rows[b])
    dmA, _, nA = A
    dmB, bvhB, _ = B
    random.seed(3)
    tids = random.sample(range(nA), min(N, nA))
    groups = {}
    opt = ue.GeometryScriptSpatialQueryOptions()
    for t in tids:
        ok, v1, v2, v3 = GQ.get_triangle_positions(dmA, t)
        if not ok:
            continue
        c = ue.Vector((v1.x + v2.x + v3.x) / 3, (v1.y + v2.y + v3.y) / 3, (v1.z + v2.z + v3.z) / 3)
        r = GS.find_nearest_point_on_mesh(dmB, bvhB, c, opt)
        hit = next((x for x in r if isinstance(x, ue.GeometryScriptTrianglePoint)), None)
        if not hit or not hit.valid:
            continue
        q = hit.position
        if ((q.x - c.x) ** 2 + (q.y - c.y) ** 2 + (q.z - c.z) ** 2) ** 0.5 > TOL:
            continue
        na = zf['unit'](GQ.get_triangle_face_normal(dmA, t)[0])
        nb = zf['unit'](GQ.get_triangle_face_normal(dmB, hit.triangle_id)[0])
        if na.x * nb.x + na.y * nb.y + na.z * nb.z < 0.99:
            continue
        ax = max(range(3), key=lambda i: abs((na.x, na.y, na.z)[i]))
        sign = '+' if (na.x, na.y, na.z)[ax] > 0 else '-'
        coord = round((c.x, c.y, c.z)[ax])
        k = '%s%s=%d' % (sign, 'xyz'[ax], coord)
        g = groups.setdefault(k, dict(n=0, lo=[1e9] * 3, hi=[-1e9] * 3, exp=0, tested=0,
                                      gap=round(((q.x - c.x) ** 2 + (q.y - c.y) ** 2 + (q.z - c.z) ** 2) ** 0.5, 2)))
        g['n'] += 1
        for i, v in enumerate((c.x, c.y, c.z)):
            g['lo'][i] = min(g['lo'][i], round(v))
            g['hi'][i] = max(g['hi'][i], round(v))
        if g['tested'] < 6:
            g['tested'] += 1
            g['exp'] += exposed(c, na)
    out[a + ' x ' + b] = dict(sampled=len(tids), planes=groups)
json.dump(out, open('C:/Dev/BombingRun/Saved/zfight_planes.json', 'w'), indent=1)
result = {k: {p: (g['n'], '%d/%d exposed' % (g['exp'], g['tested']), g['lo'], g['hi'], g['gap'])
              for p, g in v['planes'].items()} for k, v in out.items()}
