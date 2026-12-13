"""Measure how far each visible, non-colliding mesh sticks out of the collision around it (editor world, no PIE).

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/coverage.py', init_globals={'AREAS': [...]})

For each component listed as a ghost in Saved/collision_divergence.json (analyze.py), samples up to N mesh vertices in
world space and finds, for each, the smallest sphere (4, 10, 20, 40, 80, 160 cm) that touches player-blocking
collision. A vertex more than 4 cm from collision is visible geometry a player, ball or shot could pass into.
Writes Saved/collision_coverage.json: per component, the share of sampled vertices in each distance band.
"""
import json
import random

import unreal as ue

N = globals().get('N', 220)
AREAS = globals().get('AREAS')
RADII = (4, 10, 20, 40, 80, 160)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
OT = [ue.ObjectTypeQuery.OBJECT_TYPE_QUERY1, ue.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
blocking_cache = {}


def blocks(c):
    k = c.get_path_name()
    if k not in blocking_cache:
        try:
            ok = (c.get_collision_enabled() != ue.CollisionEnabled.NO_COLLISION
                  and c.get_collision_response_to_channel(ue.CollisionChannel.ECC_PAWN) == ue.CollisionResponseType.ECR_BLOCK
                  and c.get_owner().get_actor_enable_collision())
        except Exception:
            ok = False
        blocking_cache[k] = ok
    return blocking_cache[k]


def band(p):
    for r in RADII:
        res = ue.SystemLibrary.sphere_overlap_components(world, p, r, OT, None, [])
        comps = res[-1] if isinstance(res, tuple) else res
        if comps and any(blocks(c) for c in comps):
            return r
    return 999


def verts(c):
    m = c.static_mesh
    dm = ue.DynamicMesh()
    opts = ue.GeometryScriptCopyMeshFromAssetOptions()
    r = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, opts, ue.GeometryScriptMeshReadLOD())
    dm = r[0] if isinstance(r, tuple) else r
    r = ue.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True)
    pts = next(x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, ue.GeometryScriptVectorList))
    pts = list(ue.GeometryScript_List.get_vector_list_copy(pts) if hasattr(ue.GeometryScript_List, 'get_vector_list_copy') else ue.GeometryScript_List.convert_vector_list_to_array(pts))
    random.seed(7)
    if len(pts) > N:
        pts = random.sample(pts, N)
    t = c.get_world_transform()
    return [t.transform_location(p) for p in pts]


div = json.load(open('C:/Dev/BombingRun/Saved/collision_divergence.json'))
actors = {}
for a in eas.get_all_level_actors():
    actors.setdefault(a.get_actor_label(), a)
out = {}
for area, d in div.items():
    if AREAS and area not in AREAS:
        continue
    for e in d['ghost']:
        a = actors.get(e['label'])
        if not a:
            continue
        comp = next((c for c in a.get_components_by_class(ue.StaticMeshComponent) if c.get_name() == e['comp']), None)
        if not comp or not comp.static_mesh:
            continue
        try:
            vs = verts(comp)
        except Exception as ex:
            out[e['label'] + '/' + e['comp']] = dict(area=area, err=repr(ex)[:120])
            continue
        hist = {}
        far = []
        for p in vs:
            b = band(p)
            hist[b] = hist.get(b, 0) + 1
            if b >= 20:
                far.append([round(p.x), round(p.y), round(p.z), b])
        out[e['label'] + '/' + e['comp']] = dict(area=area, mesh=e['mesh'], box=e['box'], n=len(vs), hist=hist,
                                                 far=sorted(far, key=lambda q: -q[3])[:12])
json.dump(out, open('C:/Dev/BombingRun/Saved/collision_coverage.json', 'w'), indent=1)
