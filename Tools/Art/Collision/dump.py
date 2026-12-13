"""Dump every primitive in the working level (and, read-only, the SpatialArt sublevel) with how it looks and how it
collides, for the collision audit. Editor world, no PIE.

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/dump.py')
Writes Saved/collision_dump.json.
"""
import json

import unreal as ue

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
sms = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
CH = ue.CollisionChannel
mesh_cache = {}


def mesh_info(m):
    p = m.get_path_name()
    if p not in mesh_cache:
        try:
            simple = sms.get_simple_collision_count(m)
        except Exception:
            simple = None
        try:
            cx = str(sms.get_collision_complexity(m)).split('.')[-1]
        except Exception:
            cx = None
        mesh_cache[p] = dict(simple=simple, complexity=cx)
    return mesh_cache[p]


def aabb(c):
    try:
        lo, hi = c.get_local_bounds()
    except Exception:
        return None
    t = c.get_world_transform()
    pts = []
    for x in (lo.x, hi.x):
        for y in (lo.y, hi.y):
            for z in (lo.z, hi.z):
                q = t.transform_location(ue.Vector(x, y, z))
                pts.append((q.x, q.y, q.z))
    return [round(min(p[i] for p in pts)) for i in range(3)] + [round(max(p[i] for p in pts)) for i in range(3)]


def resp(c, ch):
    try:
        return str(c.get_collision_response_to_channel(ch)).split('.')[-1].replace('ECR_', '')[:3]
    except Exception:
        return None


rows = []
for a in eas.get_all_level_actors():
    try:
        lvl = a.get_level().get_outermost().get_name().split('/')[-1]
    except Exception:
        lvl = '?'
    ahidden = a.is_hidden_ed() or bool(a.get_editor_property('hidden'))
    acoll = a.get_actor_enable_collision()
    for c in a.get_components_by_class(ue.PrimitiveComponent):
        if isinstance(c, (ue.LightComponentBase,)) if hasattr(ue, 'LightComponentBase') else False:
            continue
        cls = c.get_class().get_name()
        if cls in ('BillboardComponent', 'ArrowComponent', 'DrawFrustumComponent', 'LineBatchComponent'):
            continue
        r = dict(label=a.get_actor_label(), folder=str(a.get_folder_path()), lvl=lvl, acls=a.get_class().get_name(),
                 comp=c.get_name(), cls=cls, box=aabb(c), aco=acoll,
                 ce=str(c.get_collision_enabled()).split('.')[-1], prof=str(c.get_collision_profile_name()),
                 vis=(not ahidden) and c.is_visible() and not bool(c.get_editor_property('hidden_in_game')),
                 pawn=resp(c, CH.ECC_PAWN), proj=resp(c, CH.ECC_PROJECTILE), wd=resp(c, CH.ECC_WORLD_DYNAMIC))
        if isinstance(c, ue.StaticMeshComponent):
            m = c.static_mesh
            if m:
                r['mesh'] = m.get_path_name().split('.')[0]
                r.update(mesh_info(m))
            try:
                r['mats'] = [mm.get_name() for mm in c.get_materials() if mm][:4]
            except Exception:
                pass
        rows.append(r)

json.dump(rows, open('C:/Dev/BombingRun/Saved/collision_dump.json', 'w'))
