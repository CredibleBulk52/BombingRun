"""Stop old blockout faces flickering against the goal-chamber art, without touching gameplay collision.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/core_overlap_fix.py')            # apply and save
    runpy.run_path(..., init_globals={'UNDO': True})                                         # put it back

Each block in FIX keeps its collision exactly but stops drawing; a visual-only twin (VIS_<block>, NoCollision,
same mesh and materials) draws in its place, pulled back GAP cm from the faces listed, so those faces sit just
behind the art they used to share a plane with. Re-run after a rebuild of the goal chamber: it replaces its own
twins and is idempotent.

Found by zfight.py (Saved/zfight_lc_codex.json); the pair existed before the 2026-12 long-core expansion:
  Block_244 (gallery header over CORE / 02, x 9400..9600, z 1100..2300) bottom face z 1100
      coplanar with the Z1_Observation gallery soffit -> sawtooth flicker on the soffit and beam underside.
"""
import json

import unreal as ue

GAP = 2.0
FIX = {'Block_244': {'z-': GAP}}          # block label -> {face: cm to pull back}
FOLDER = 'Induction/Collision/Visual'
REC = 'C:/Dev/BombingRun/Tools/Art/Collision/core_overlap_record.json'
UNDO = globals().get('UNDO', False)

U = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
assert not les.is_in_play_in_editor(), 'stop Play first'
assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid, 'leave the Multi-User session first'
W = U.get_editor_world()
assert W.get_name() == 'Lvl_BRInduction_BlueFidelity', W.get_name()

actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for l, a in list(actors.items()):
    if l.startswith('VIS_') and l[4:] in FIX:
        eas.destroy_actor(a)

done = []
for label, faces in FIX.items():
    a = actors[label]
    c = a.static_mesh_component
    if UNDO:
        c.set_visibility(True, True)
        done.append(label)
        continue
    assert abs(a.get_actor_rotation().yaw) < .01 and c.static_mesh.get_name() == 'Cube'
    l, s = a.get_actor_location(), a.get_actor_scale3d()
    lo = [l.x - 50 * s.x, l.y - 50 * s.y, l.z - 50 * s.z]
    hi = [l.x + 50 * s.x, l.y + 50 * s.y, l.z + 50 * s.z]
    for f, d in faces.items():
        ax = 'xyz'.index(f[0])
        if f[1] == '-':
            lo[ax] += d
        else:
            hi[ax] -= d
    loc = ue.Vector(*[(p + q) / 2 for p, q in zip(lo, hi)])
    t = eas.spawn_actor_from_object(c.static_mesh, loc, a.get_actor_rotation())
    t.set_actor_label('VIS_' + label)
    t.set_folder_path(FOLDER)
    t.set_actor_scale3d(ue.Vector(*[(q - p) / 100 for p, q in zip(lo, hi)]))
    tc = t.static_mesh_component
    for i in range(c.get_num_materials()):
        tc.set_material(i, c.get_material(i))
    tc.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    tc.set_collision_profile_name('NoCollision')
    tc.set_editor_property('cast_shadow', c.get_editor_property('cast_shadow'))
    c.set_visibility(False, True)          # collision unchanged
    done.append([label, [round(v, 1) for v in lo + hi]])

json.dump(dict(undo=UNDO, fixed=done), open(REC, 'w'), indent=1)
assert les.save_current_level()
result = done
