"""Second material pass on Induction: right-hand tower, structural metalwork, contrast between materials.

Works on Lvl_BRInduction_BlueFidelity. Before the first run a copy of the level is kept as
Lvl_BRInduction_Milestone_MaterialPass1 (the state after the first material pass).

    runpy.run_path('Tools/Art/material_pass2.py', init_globals={'STAGES': ['backup', 'tower_blocks']})

Stages
  backup               copy the working level to the milestone (once)
  tower_blocks         hide the render of gameplay blocks that poke through the tower art; collision stays
  revert_tower_blocks  show them again, from the record file
  materials            swap the older Foundry trim and cladding on hand-built meshes (x >= -4000) for the
                       MI_S2_Structural and MI_S2_Cladding instances; Cube gameplay blocks are left alone
  revert_materials     put the original materials back, from the record file
Material tuning itself lives in surface_materials.py (the MI_S2_* instances); rebuild instances to apply.
"""
import json
import os
import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
BACKUP = '/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_MaterialPass1'
OUT = 'C:/Dev/BombingRun/Saved/proto_probe.txt'
RECORD = 'C:/Dev/BombingRun/Tools/Art/material_pass2_record.json'
MAT_RECORD = 'C:/Dev/BombingRun/Tools/Art/material_pass2_materials.json'
SURF = '/Game/BombingRun/Induction/Surfaces2/'
REGION_X_MIN = -4000.0

# Gameplay blocks whose faces stand proud of the hand-made tower art.
# Block_92 is the north (right-hand, +Y) tower's collision volume: its -Y face sits at y 2100 while the
# tower's concrete pilaster is at y 2123, and its +Y face at 3300 against the pilaster's 3277. So 23 cm of
# flat ribbed cladding covered the tower's inner face up to z 3000. The south tower's matching blocks sit
# inside the art, which is why the left tower read as finished and the right one did not.
PROUD_BLOCKS = ['Block_92']

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)


def ensure_level():
    cur = les.get_current_level().get_outermost().get_name()
    if not cur.endswith(LEVEL.split('/')[-1]):
        assert les.load_level(LEVEL)


def own_actors():
    lvl = les.get_current_level()
    return [a for a in eas.get_all_level_actors() if a.get_level() == lvl]


def stage_backup():
    if db.does_asset_exist(BACKUP):
        return 'exists'
    ensure_level()
    les.save_current_level()
    assert db.duplicate_asset(LEVEL, BACKUP), 'duplicate failed'
    db.save_asset(BACKUP, only_if_is_dirty=False)
    return 'made'


def stage_tower_blocks():
    ensure_level()
    rec = json.load(open(RECORD)) if os.path.exists(RECORD) else {}
    done = []
    for a in own_actors():
        if a.get_actor_label() not in PROUD_BLOCKS or not isinstance(a, ue.StaticMeshActor):
            continue
        c = a.static_mesh_component
        rec.setdefault(a.get_actor_label(), dict(visible=c.is_visible(), hidden_in_game=a.hidden))
        a.modify()
        c.modify()
        c.set_visibility(False)
        a.set_actor_hidden_in_game(True)
        assert c.get_collision_enabled() != ue.CollisionEnabled.NO_COLLISION
        done.append(a.get_actor_label())
    json.dump(rec, open(RECORD, 'w'), indent=1)
    les.save_current_level()
    return done


def stage_revert_tower_blocks():
    ensure_level()
    if not os.path.exists(RECORD):
        return 'no record'
    rec = json.load(open(RECORD))
    done = []
    for a in own_actors():
        r = rec.get(a.get_actor_label())
        if not r:
            continue
        a.modify()
        a.static_mesh_component.modify()
        a.static_mesh_component.set_visibility(r['visible'])
        a.set_actor_hidden_in_game(r['hidden_in_game'])
        done.append(a.get_actor_label())
    os.remove(RECORD)
    les.save_current_level()
    return done


def stage_materials():
    import runpy
    ensure_level()
    lib = runpy.run_path('C:/Dev/BombingRun/Tools/Art/surface_materials.py', init_globals={'BUILD': []})
    remap = {k: ue.load_asset(SURF + v) for k, v in lib['REMAP2'].items()}
    rec = json.load(open(MAT_RECORD)) if os.path.exists(MAT_RECORD) else []
    seen = {(r[0], r[1], r[2]) for r in rec}
    n = 0
    for a in own_actors():
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            if not c.static_mesh or c.static_mesh.get_name() in lib['GRID_MESHES']:
                continue
            o, e, _ = ue.SystemLibrary.get_component_bounds(c)
            if o.x < REGION_X_MIN or e.x > 20000:
                continue
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m and m.get_name() in remap:
                    key = (a.get_path_name(), c.get_name(), i)
                    if key not in seen:
                        rec.append([key[0], key[1], i, m.get_path_name()])
                    c.modify()
                    c.set_material(i, remap[m.get_name()])
                    n += 1
    json.dump(rec, open(MAT_RECORD, 'w'), indent=0)
    les.save_current_level()
    return n


def stage_revert_materials():
    ensure_level()
    if not os.path.exists(MAT_RECORD):
        return 'no record'
    rec = json.load(open(MAT_RECORD))
    by_actor = {}
    for path, comp, slot, mat in rec:
        by_actor.setdefault(path, []).append((comp, slot, mat))
    n = 0
    for a in own_actors():
        for comp, slot, mat in by_actor.get(a.get_path_name(), []):
            for c in a.get_components_by_class(ue.StaticMeshComponent):
                if c.get_name() == comp:
                    c.modify()
                    c.set_material(slot, ue.load_asset(mat))
                    n += 1
    os.remove(MAT_RECORD)
    les.save_current_level()
    return n


if __name__ == '__main__' or True:
    result = {}
    for s in globals().get('STAGES', []):
        result[s] = globals()['stage_' + s]()
    open(OUT, 'w').write('ok ' + json.dumps(result))
