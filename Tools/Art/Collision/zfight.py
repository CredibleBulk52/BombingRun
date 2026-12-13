"""Z-fighting and clipping scan (editor world, no PIE, read-only).

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/zfight.py', init_globals={'AREAS': [...]})

Uses Saved/collision_dump.json (run dump.py first). For every visible static mesh component in the chosen areas, and
every visible neighbour whose box overlaps it (any area, Codex's included, read-only), it builds world-space copies of
both meshes and a BVH for each, then samples up to N triangles of the first:

  coplanar   the triangle centre lies within TOL cm of the neighbour's surface and both faces point the same way
             (normals within ~8 degrees). Two visible faces in the same plane facing the same way flicker (z-fight).
             Faces back to back (pointing opposite ways) are hidden joints and are ignored.
  inside     a sampled vertex is inside the neighbour (winding number) and more than DEEP cm from its surface.
             Some of that is normal construction (a pipe end buried in a wall); the report keeps the share and an
             example point so I can tell a buried end from a part poking through.

Writes Saved/zfight.json: one row per pair with share coplanar, share inside, and example points.
"""
import json
import random
import time

import unreal as ue

N = globals().get('N', 300)
TOL = globals().get('TOL', 0.3)
DEEP = globals().get('DEEP', 3.0)
AREAS = globals().get('AREAS')
BOXES = globals().get('BOXES')     # optional [x0,y0,z0,x1,y1,z1] list: only pieces overlapping one of these
OUT = globals().get('OUT', 'C:/Dev/BombingRun/Saved/zfight.json')
runpy_ns = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/analyze.py', run_name='zf')
area = runpy_ns['area']

GS, GQ, GT = ue.GeometryScript_MeshSpatial, ue.GeometryScript_MeshQueries, ue.GeometryScript_MeshTransforms
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
rows = [r for r in json.load(open('C:/Dev/BombingRun/Saved/collision_dump.json'))
        if r['lvl'] == 'Lvl_BRInduction_BlueFidelity' and r['box'] and r['vis'] and r['cls'] in (
            'StaticMeshComponent', 'InstancedStaticMeshComponent') and r.get('mesh')]
actors = {}
for a in eas.get_all_level_actors():
    actors.setdefault(a.get_actor_label(), a)


def comp_of(r):
    a = actors.get(r['label'])
    if not a:
        return None
    return next((c for c in a.get_components_by_class(ue.StaticMeshComponent) if c.get_name() == r['comp']), None)


cache = {}


def world_mesh(r):
    k = r['label'] + '/' + r['comp']
    if k in cache:
        return cache[k]
    c = comp_of(r)
    val = None
    if c and c.static_mesh and not isinstance(c, ue.InstancedStaticMeshComponent):
        dm = ue.DynamicMesh()
        res = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
            c.static_mesh, dm, ue.GeometryScriptCopyMeshFromAssetOptions(), ue.GeometryScriptMeshReadLOD())
        dm = res[0] if isinstance(res, tuple) else res
        GT.transform_mesh(dm, c.get_world_transform())
        res = GS.build_bvh_for_mesh(dm)
        bvh = res[1] if isinstance(res, tuple) else res
        n = GQ.get_num_triangle_i_ds(dm)
        val = (dm, bvh, n)
    cache[k] = val
    return val


def overlap(a, b, pad=2):
    return all(a[i] - pad < b[i + 3] and b[i] - pad < a[i + 3] for i in range(3))


def unit(v):
    l = (v.x * v.x + v.y * v.y + v.z * v.z) ** 0.5 or 1
    return ue.Vector(v.x / l, v.y / l, v.z / l)


def scan(ra, rb):
    A, B = world_mesh(ra), world_mesh(rb)
    if not A or not B:
        return None
    dmA, _, nA = A
    dmB, bvhB, _ = B
    random.seed(11)
    tids = random.sample(range(nA), min(N, nA))
    nopt = ue.GeometryScriptSpatialQueryOptions()
    wopt = nopt
    cop = ins = valid = 0
    ex_c = ex_i = None
    for t in tids:
        res = GQ.get_triangle_positions(dmA, t)
        if not res[0]:
            continue
        v1, v2, v3 = res[1], res[2], res[3]
        valid += 1
        ctr = ue.Vector((v1.x + v2.x + v3.x) / 3, (v1.y + v2.y + v3.y) / 3, (v1.z + v2.z + v3.z) / 3)
        # coplanar test at the triangle centre
        r = GS.find_nearest_point_on_mesh(dmB, bvhB, ctr, nopt)
        hit = next((x for x in r if isinstance(x, ue.GeometryScriptTrianglePoint)), None)
        if hit and hit.valid:
            p = hit.position
            d = ((p.x - ctr.x) ** 2 + (p.y - ctr.y) ** 2 + (p.z - ctr.z) ** 2) ** 0.5
            if d < TOL:
                na = unit(GQ.get_triangle_face_normal(dmA, t)[0])
                nb = unit(GQ.get_triangle_face_normal(dmB, hit.triangle_id)[0])
                if na.x * nb.x + na.y * nb.y + na.z * nb.z > 0.99:
                    cop += 1
                    ex_c = ex_c or [round(ctr.x), round(ctr.y), round(ctr.z)]
            # buried test at a vertex
            r2 = GS.is_point_inside_mesh(dmB, bvhB, v1, wopt)
            inside = next((x for x in r2 if isinstance(x, bool)), False)
            if inside:
                r3 = GS.find_nearest_point_on_mesh(dmB, bvhB, v1, nopt)
                h3 = next((x for x in r3 if isinstance(x, ue.GeometryScriptTrianglePoint)), None)
                if h3 and h3.valid:
                    q = h3.position
                    if ((q.x - v1.x) ** 2 + (q.y - v1.y) ** 2 + (q.z - v1.z) ** 2) ** 0.5 > DEEP:
                        ins += 1
                        ex_i = ex_i or [round(v1.x), round(v1.y), round(v1.z)]
    if not valid:
        return None
    return dict(a=ra['label'] + '/' + ra['comp'], b=rb['label'] + '/' + rb['comp'], area_a=area(ra), area_b=area(rb),
                mesh_a=ra['mesh'].split('/')[-1], mesh_b=rb['mesh'].split('/')[-1], n=valid,
                coplanar=round(cop / valid, 3), inside=round(ins / valid, 3), ex_coplanar=ex_c, ex_inside=ex_i)


t0 = time.time()
mine = [r for r in rows if (AREAS is None or area(r) in AREAS)]
if BOXES:
    mine = [r for r in mine if r.get('box') and any(overlap(r['box'], b, 0) for b in BOXES)]
out = []
for ra in mine:
    for rb in rows:
        if rb is ra or not overlap(ra['box'], rb['box']) or max(rb['box'][3] - rb['box'][0], rb['box'][4] - rb['box'][1]) > 20000:
            continue
        try:
            s = scan(ra, rb)
        except Exception as ex:
            s = dict(a=ra['label'], b=rb['label'], err=repr(ex)[:160])
        if s and (s.get('err') or s['coplanar'] > 0 or s['inside'] > 0):
            out.append(s)
json.dump(dict(secs=round(time.time() - t0, 1), n_components=len(mine), pairs=out), open(OUT, 'w'), indent=1)
result = dict(secs=round(time.time() - t0, 1), comps=len(mine), flagged=len(out))
