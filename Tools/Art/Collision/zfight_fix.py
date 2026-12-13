"""Small transform nudges that stop the z-fighting and clipping zfight.py found in our areas. Each art actor moves with its
COL_ twin (collision_pass.py), so collision keeps matching. Recorded in zfight_fix_record.json; STAGES ['revert'] undoes.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/zfight_fix.py', init_globals={'STAGES': ['apply']})

  PH_Floor        +1.0 cm up: its top sat 0.1 cm from a BlueRouteDecks plate (floor flicker around 6350, 3800)
  TH_Clerestory   -0.8 cm down, and 0.1 % shorter in x about its centre: its soffit sat 0.33 cm under the vault at
                  z 1470, and its sill ends were flush with the wall pilasters at the ceiling line (x 5790..8190)
  TH_Switchgear   +0.5 cm into the wall: its plinth front was flush with the wall skirting at y 1896
  TH_T1Toolcase   +9 cm up: its base sat 9 cm into the T1 ledge (top at z 456)
  Door_CentrePortal  0.5 % narrower in y about the opening centre (2026-12-13): its jamb faces sat exactly on the
                  canyon walls at y +-300 and 0.5 cm from the SpatialArt door posts (y -259), so the jambs flickered
                  where they meet the dark wall panels. Jambs now stand 1.5 cm proud into the opening (no collision of
                  its own; the blockout keeps the opening size)
  Door_Gate01Portal  0.3 % narrower in y about the opening centre: jamb faces flush with Block_177 (y 900) and the
                  PH blockout (y 1900)
"""
import json

import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
RECORD = 'C:/Dev/BombingRun/Tools/Art/Collision/zfight_fix_record.json'
# label: (dx, dy, dz, scale or None): scale is (factor, x centre) for x, or ('y', factor, y centre)
FIXES = {
    'PH_Floor': (0, 0, 1.0, None),
    'TH_Clerestory': (0, 0, -0.8, (0.999, 7195.0)),
    'TH_Switchgear': (0, 0.5, 0, None),
    'TH_T1Toolcase': (0, 0, 9.0, None),
    'Door_CentrePortal': (0, 0, 0, ('y', 0.995, 0.0)),
    'Door_Gate01Portal': (0, 0, 0, ('y', 0.997, 1400.0)),
}
ONLY = globals().get('ONLY')          # optional list of labels to apply
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def own():
    lvl = les.get_current_level()
    out = {}
    for a in eas.get_all_level_actors():
        if a.get_level() == lvl:
            out.setdefault(a.get_actor_label(), a)
    return out


def apply():
    rec = {}
    try:
        rec = json.load(open(RECORD))
    except Exception:
        pass
    A = own()
    done = []
    for label, (dx, dy, dz, xs) in FIXES.items():
        if ONLY and label not in ONLY:
            continue
        for name in (label, 'COL_' + label):
            a = A.get(name)
            if not a or name in rec:
                continue
            l, s, r = a.get_actor_location(), a.get_actor_scale3d(), a.get_actor_rotation()
            rec[name] = dict(loc=[l.x, l.y, l.z], scale=[s.x, s.y, s.z])
            nx, ny = l.x, l.y
            if xs and xs[0] == 'y':
                _, f, cy = xs
                assert abs(r.pitch) < 0.01 and abs(r.roll) < 0.01 and min(abs(r.yaw) % 180, 180 - abs(r.yaw) % 180) < 0.01, name
                ny = cy - f * (cy - l.y)
                a.set_actor_scale3d(ue.Vector(s.x, s.y * f, s.z))
            elif xs:
                f, cx = xs
                assert abs(r.yaw) < 0.01 and abs(r.pitch) < 0.01 and abs(r.roll) < 0.01, name
                nx = cx - f * (cx - l.x)
                a.set_actor_scale3d(ue.Vector(s.x * f, s.y, s.z))
            a.modify()
            a.set_actor_location(ue.Vector(nx + dx, ny + dy, l.z + dz), False, False)
            done.append(name)
    json.dump(rec, open(RECORD, 'w'), indent=1)
    return done


def revert():
    rec = json.load(open(RECORD))
    A = own()
    for name, r in rec.items():
        a = A.get(name)
        if a:
            a.modify()
            a.set_actor_scale3d(ue.Vector(*r['scale']))
            a.set_actor_location(ue.Vector(*r['loc']), False, False)
    json.dump({}, open(RECORD, 'w'))
    return list(rec)


STAGES = globals().get('STAGES', [])
if STAGES:
    assert les.get_current_level().get_outermost().get_name() == LEVEL and not les.is_in_play_in_editor()
    result = {s: dict(apply=apply, revert=revert)[s]() for s in STAGES}
    les.save_current_level()
