"""Find see-through holes left where a blockout cube was hidden and nothing visible took its place.

Runs in the editor world, or in the Play world while a game is running (read-only either way):
    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/hole_scan.py')
For every hidden cube block (Block_*, CW_/PH_/TH_Block_*, COL_Slot_*) each face is sampled on a grid. A sample
counts as a hole when the point 20 cm outside the face is open (a trace from 200 cm further out reaches it),
and a trace from there 60 cm into the block hits no visible surface. Invisible actors are ignored by the traces.
Writes Saved/hole_scan.json: per block, the faces with holes and their sample counts and extents.
"""
import json
import re

import unreal as ue

STEP = globals().get('STEP', 100.0)
OUT = globals().get('OUT', 'C:/Dev/BombingRun/Saved/hole_scan.json')
NAME = re.compile(r'^(Block_\d+|(CW|PH|TH)_Block_.*|COL_Slot_.*)$')

U = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
W = U.get_game_world() or U.get_editor_world()
actors = [a for a in ue.GameplayStatics.get_all_actors_of_class(W, ue.Actor)
          if 'SpatialArt' not in a.get_outer().get_outermost().get_name()]


def shown(a):
    if a.get_editor_property('hidden'):
        return False
    cs = a.get_components_by_class(ue.PrimitiveComponent)
    return any(c.is_visible() and not c.get_editor_property('hidden_in_game') for c in cs)


hidden = [a for a in actors if not shown(a)]
blocks = [a for a in hidden if NAME.match(a.get_actor_label()) and isinstance(a, ue.StaticMeshActor)
          and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'Cube'
          and abs(a.get_actor_rotation().yaw) < .01]


def trace(p, q):
    h = ue.SystemLibrary.line_trace_single(W, p, q, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, True, hidden,
                                           ue.DrawDebugTrace.NONE, True)
    if not h:
        return None
    t = h.to_tuple()
    return t if t[0] else None


def frange(a, b):
    n = max(1, int((b - a) // STEP))
    return [a + (b - a) * (i + .5) / n for i in range(n)]


res = {}
for a in blocks:
    l, s = a.get_actor_location(), a.get_actor_scale3d()
    lo = [l.x - 50 * s.x, l.y - 50 * s.y, l.z - 50 * s.z]
    hi = [l.x + 50 * s.x, l.y + 50 * s.y, l.z + 50 * s.z]
    faces = {}
    for ax in range(3):
        u_, v_ = [i for i in range(3) if i != ax]
        for sign, base in ((-1, lo[ax]), (1, hi[ax])):
            holes, n = [], 0
            for u in frange(lo[u_], hi[u_]):
                for v in frange(lo[v_], hi[v_]):
                    p = [0, 0, 0]
                    p[ax], p[u_], p[v_] = base, u, v
                    def at(d):
                        q = list(p); q[ax] += sign * d
                        return ue.Vector(*q)
                    n += 1
                    if trace(at(200), at(20)):
                        continue                      # the outside point is behind something: not open
                    if trace(at(20), at(-40)):
                        continue                      # a visible surface closes the face
                    holes.append([round(u), round(v)])
            if holes:
                key = 'xyz'[ax] + ('-' if sign < 0 else '+')
                us, vs = [h[0] for h in holes], [h[1] for h in holes]
                faces[key] = dict(plane=round(base), holes=len(holes), of=n,
                                  span={'xyz'[u_]: [min(us), max(us)], 'xyz'[v_]: [min(vs), max(vs)]})
    if faces:
        res[a.get_actor_label()] = faces

json.dump(dict(world=W.get_name(), blocks=len(blocks), result=res), open(OUT, 'w'), indent=1)
result = '%d hidden blocks, %d with holes' % (len(blocks), len(res))
