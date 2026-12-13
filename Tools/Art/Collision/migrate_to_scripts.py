"""One-off: move our collision from the COL_ twins (collision_pass.py) into the build scripts (2026-12-13).

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/migrate_to_scripts.py', init_globals={'STAGES': ['unproxy']})

Stages
  unproxy   remove the COL_ twins of our own art (TH_, PH_, CW_) and their SMC_ assets; Codex's Z3_ twins stay. The
            lifted PH and CW ceiling steel is dropped from collision_pass's record: the scripts now build it lifted.
            The zfight_fix.py nudges are dropped too (the rebuild makes those fixes in the geometry).
  cw_solid  the control wing is not rebuilt (Codex's Operations pass has built over most of it), so its solid pieces
            get exactly what control_wing.py now does at build time: solid.py's make_solid on the bay panels, frame
            beams and shaft cable risers.
After unproxy: run transformer_hall.py and pump_hall.py with STAGES ['build'].
"""
import json

import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
REC = 'C:/Dev/BombingRun/Tools/Art/Collision/record.json'
ZREC = 'C:/Dev/BombingRun/Tools/Art/Collision/zfight_fix_record.json'
OURS = ('TH_', 'PH_', 'CW_')
CW_SOLID = ['CW_Bay%s_%s' % (b, k) for b in 'DE' for k in ('00', '01', '02', '10', '11', '12')] + \
    ['CW_BeamBoundary', 'CW_BeamShaft'] + ['CW_ShaftCables%d_%d' % (x, i) for x in (6880, 7720) for i in range(3)]
S = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/solid.py')
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)


def own():
    lvl = les.get_current_level()
    out = {}
    for a in eas.get_all_level_actors():
        if a.get_level() == lvl and (a.get_actor_label() not in out or isinstance(a, ue.StaticMeshActor)):
            out[a.get_actor_label()] = a
    return out


def unproxy():
    full = json.load(open(REC))
    labels = own()
    gone, assets = [], []
    for label in [l for l in full.get('proxies', {}) if l.startswith(OURS)]:
        a = labels.get('COL_' + label)
        if a:
            eas.destroy_actor(a)
            gone.append(label)
        path = full['proxies'].pop(label)['asset']
        if db.does_asset_exist(path):
            db.delete_asset(path)
            assets.append(path)
    moved = full.get('raise', {}).get('moved', {})
    script_owned = [l for l in moved if l.startswith(('PH_', 'CW_'))]
    for l in script_owned:
        moved.pop(l)
    json.dump(full, open(REC, 'w'), indent=1)
    json.dump({}, open(ZREC, 'w'))
    return dict(twins_removed=len(gone), assets_deleted=len(assets), raise_now_in_scripts=script_owned,
                codex_twins_kept=sorted(full.get('proxies', {})))


def cw_solid():
    labels = own()
    done = {}
    for l in CW_SOLID:
        a = labels.get(l)
        if a:
            a.modify()
            done[l] = S['make_solid'](a).get_name()
    return done


STAGES = globals().get('STAGES', [])
if STAGES:
    assert les.get_current_level().get_outermost().get_name() == LEVEL and not les.is_in_play_in_editor()
    assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
    result = {s: dict(unproxy=unproxy, cw_solid=cw_solid)[s]() for s in STAGES}
    les.save_current_level()
