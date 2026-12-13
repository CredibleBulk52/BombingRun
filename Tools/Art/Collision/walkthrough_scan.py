"""Find visible decorations a player can walk through: no collision of their own and nothing else solid in their place.

Editor world, read-only:
    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/walkthrough_scan.py')
For each visible static mesh component without pawn collision and at least MIN cm in two dimensions, the box
inside its bounds (shrunk 15 % and lifted 10 cm off its base) is tested at a grid of points with a short
pawn-profile sweep. A sample is "empty" when nothing blocks the pawn there. A piece is reported when most of its
samples are empty and a floor a player can stand on lies within REACH cm below it.
Writes Saved/walkthrough_scan.json.
"""
import json

import unreal as ue

MIN = globals().get('MIN', 40.0)
REACH = globals().get('REACH', 250.0)
OUT = globals().get('OUT', 'C:/Dev/BombingRun/Saved/walkthrough_scan.json')

W = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
SKIP = ('Induction_OrbitalSky', 'Induction_Escarpment', 'Induction_DistrictTower', 'Skyline', 'Sky')


def blocks_pawn(c):
    if c.get_collision_enabled() in (ue.CollisionEnabled.NO_COLLISION, ue.CollisionEnabled.PROBE_ONLY):
        return False
    return c.get_collision_response_to_channel(ue.CollisionChannel.ECC_PAWN) == ue.CollisionResponseType.ECR_BLOCK


def hit(p, q):
    h = ue.SystemLibrary.line_trace_single_by_profile(W, p, q, 'Pawn', False, [], ue.DrawDebugTrace.NONE, True)
    return bool(h and h.to_tuple()[0])


res = []
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith(SKIP) or a.get_editor_property('hidden'):
        continue
    if 'SpatialArt' in a.get_outer().get_outermost().get_name():
        continue
    for c in a.get_components_by_class(ue.StaticMeshComponent):
        if not c.is_visible() or c.get_editor_property('hidden_in_game') or blocks_pawn(c):
            continue
        o, e, _ = ue.SystemLibrary.get_component_bounds(c)
        dims = sorted([e.x * 2, e.y * 2, e.z * 2])
        if dims[1] < MIN or dims[0] < 15 or dims[2] > 3000:
            continue
        lo = [o.x - e.x * .85, o.y - e.y * .85, o.z - e.z + 10]
        hi = [o.x + e.x * .85, o.y + e.y * .85, o.z + e.z * .85]
        if hi[2] <= lo[2]:
            continue
        # a floor within reach below the piece (or the piece starting at floor height)
        if not hit(ue.Vector(o.x, o.y, o.z - e.z + 5), ue.Vector(o.x, o.y, o.z - e.z - REACH)):
            continue
        n = empty = 0
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    p = [lo[d] + (hi[d] - lo[d]) * (t + .5) / 3 for d, t in zip(range(3), (i, j, k))]
                    n += 1
                    # cross the sample along x and y; a solid there stops at least one of the two short traces
                    P = ue.Vector(*p)
                    if not (hit(P - ue.Vector(8, 0, 0), P + ue.Vector(8, 0, 0)) or
                            hit(P - ue.Vector(0, 8, 0), P + ue.Vector(0, 8, 0)) or
                            hit(P + ue.Vector(0, 0, 8), P - ue.Vector(0, 0, 8))):
                        empty += 1
        if empty >= n * .6:
            m = c.static_mesh.get_name() if c.static_mesh else None
            res.append(dict(label=l, comp=c.get_name(), mesh=m, folder=str(a.get_folder_path()),
                            box=[round(v) for v in (o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z)],
                            empty=empty, of=n))
json.dump(res, open(OUT, 'w'), indent=1)
result = len(res)
