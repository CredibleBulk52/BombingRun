"""Induction material and surface fidelity pass, under the adopted Hybrid lighting.

Works on the working arena level Lvl_BRInduction_BlueFidelity. Before the first run, a copy is kept as
Lvl_BRInduction_Milestone_PreHybrid (lighting and materials as they were). Shared source assets
(marketplace packs, the SpatialArt level) are never edited: new materials live in
/Game/BombingRun/Induction/Materials and are applied as overrides on this level's actors.

    runpy.run_path('Tools/Art/material_pass.py', init_globals={'STAGES': ['backup', 'lighting']})
"""
import json
import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
BACKUP = '/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreHybrid'
OUT = 'C:/Dev/BombingRun/Saved/proto_probe.txt'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
LOG = []

# Sun for the working arena: the Hybrid look, turned so it travels sideways across the arena (+Y).
# Induction is point-mirrored, so a sun along the team axis front-lights one base and backlights the
# other. Travelling along Y it rakes both base fronts at the same angle and neither attacking team
# looks into it.
SUN_YAW = 90.0
SUN_PITCH = -28.0


def ensure_level():
    cur = les.get_current_level().get_outermost().get_name()
    if not cur.endswith(LEVEL.split('/')[-1]):
        assert les.load_level(LEVEL)


def stage_backup():
    if db.does_asset_exist(BACKUP):
        return 'exists'
    if les.get_current_level().get_outermost().get_name().endswith('BlueFidelity'):
        les.save_current_level()
    assert db.duplicate_asset(LEVEL, BACKUP), 'duplicate failed'
    db.save_asset(BACKUP, only_if_is_dirty=False)
    return 'made'


def stage_lighting():
    ensure_level()
    import runpy
    g = runpy.run_path('C:/Dev/BombingRun/Tools/Art/lighting_study.py', init_globals={})
    g['apply']('Hybrid')
    sun = [a for a in eas.get_all_level_actors()
           if isinstance(a, ue.DirectionalLight) and a.get_level() == les.get_current_level()][0]
    sun.set_actor_rotation(ue.Rotator(roll=0.0, pitch=SUN_PITCH, yaw=SUN_YAW), False)
    for a in eas.get_all_level_actors():
        if isinstance(a, ue.SkyLight) and a.get_level() == les.get_current_level():
            a.light_component.recapture_sky()
    les.save_current_level()
    return 'hybrid, sun pitch %s yaw %s' % (SUN_PITCH, SUN_YAW)


REGION_X_MIN = -4000.0     # blue exterior and the whole midfield court; stops short of the red base front (about x -4300)
SURF = '/Game/BombingRun/Induction/Surfaces2/'
RECORD = 'C:/Dev/BombingRun/Tools/Art/material_pass_record.json'   # original material of every changed slot


def stage_materials():
    """Swap old surface materials for the new layered ones, as overrides on this level's actors only."""
    ensure_level()
    import runpy
    lib = runpy.run_path('C:/Dev/BombingRun/Tools/Art/surface_materials.py', init_globals={})
    remap = dict(lib['REMAP'])
    only = globals().get('ONLY_REMAP')
    if only:
        remap = {k: v for k, v in remap.items() if k in only}
    new = {k: ue.load_asset(SURF + v) for k, v in remap.items()}
    twin = {k: ue.load_asset(SURF + lib['GRID_FREE'][v]) for k, v in remap.items() if v in lib['GRID_FREE']}
    grid_meshes = lib['GRID_MESHES']
    cur = les.get_current_level()
    n = 0
    hits = {}
    record = []
    for a in eas.get_all_level_actors():
        if a.get_level() != cur:
            continue
        o, e = a.get_actor_bounds(False)
        if o.x < REGION_X_MIN or abs(o.y) > 12000 or a.get_actor_label().startswith('Induction_OrbitalSky'):
            continue
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m and m.get_name() in new:
                    record.append([a.get_path_name(), c.get_name(), i, m.get_path_name()])
                    mesh = c.static_mesh.get_name() if c.static_mesh else ''
                    pick = twin.get(m.get_name()) if mesh not in grid_meshes else None
                    c.set_material(i, pick or new[m.get_name()])
                    hits[m.get_name()] = hits.get(m.get_name(), 0) + 1
                    n += 1
    les.save_current_level()
    import os
    prev = json.load(open(RECORD)) if os.path.exists(RECORD) else []
    open(RECORD, 'w').write(json.dumps(prev + record, indent=0))
    return {'slots': n, 'by_material': hits}


def stage_revert_materials():
    """Undo stage_materials exactly, from the record of every slot it changed."""
    ensure_level()
    import os
    if not os.path.exists(RECORD):
        return 0
    rec = json.load(open(RECORD))
    by_actor = {a.get_path_name(): a for a in eas.get_all_level_actors()}
    n = 0
    for apath, cname, i, mpath in reversed(rec):
        a = by_actor.get(apath)
        if not a:
            continue
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            if c.get_name() == cname:
                c.set_material(i, ue.load_asset(mpath.split('.')[0]))
                n += 1
    les.save_current_level()
    os.remove(RECORD)
    return n


STAGE_FNS = {'backup': stage_backup, 'lighting': stage_lighting, 'materials': stage_materials,
             'revert_materials': stage_revert_materials}

if __name__ == '__main__' or True:
    try:
        res = {}
        for s in globals().get('STAGES', []):
            res[s] = STAGE_FNS[s]()
        open(OUT, 'w').write('ok ' + json.dumps(res, default=str) + '\n' + '\n'.join(LOG))
    except Exception:
        import traceback
        open(OUT, 'w').write(traceback.format_exc() + '\n' + '\n'.join(LOG))
