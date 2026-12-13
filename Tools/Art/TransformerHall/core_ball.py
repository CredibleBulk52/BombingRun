"""Core feed 02 energy ball (test, 2026-12-13): a looping amber energy ball in front of the aperture's plasma swirl.

The effect is NS_CF_CoreBall, our own copy of the Free Stylized Laser Beam VFX pack's NS_Hit_02 (its emitters already
loop), so the pack itself is never edited. Run inside Unreal Editor with the blue fidelity map open:
    STAGES = ['build']   places (or re-places) TH_CoreBall
    STAGES = ['clear']   removes it, back to the plasma discs alone
"""
import json
import traceback

import unreal as ue

MAP = 'Lvl_BRInduction_BlueFidelity'
FX = '/Game/BombingRun/Art/FX/CoreFeed/NS_CF_CoreBall'
SOURCE = '/Game/FreeStylizedLaserBeamVFX/VFX/Hit/NS_Hit_02'
LABEL = 'TH_CoreBall'
FOLDER = 'Induction/TransformerHall/FX'
XE = 8600.0                                   # east (core) wall, as transformer_hall.py
CENTRE = (XE - 4 - 52, 1400.0, 930.0)         # 10 cm in front of the front plasma veil (depth 42)
SCALE = 2.2                                   # the pack's ball is about 1.3 m across; the plasma disc is 6 m
OUT = 'C:/Dev/BombingRun/Saved/core_ball.txt'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def ensure_level():
    assert not les.is_in_play_in_editor()
    assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
    assert les.get_current_level().get_outer().get_name() == MAP


def ensure_fx():
    if not ue.EditorAssetLibrary.does_asset_exist(FX):
        assert ue.EditorAssetLibrary.duplicate_asset(SOURCE, FX), FX
    return ue.load_asset(FX)


def stage_clear():
    ensure_level()
    gone = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            eas.destroy_actor(a)
    les.save_current_level()
    return gone


def stage_build():
    ensure_level()
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            eas.destroy_actor(a)
    a = eas.spawn_actor_from_object(ensure_fx(), ue.Vector(*CENTRE), ue.Rotator(0, 0, 180))   # faces out of the wall
    a.set_actor_label(LABEL)
    a.set_folder_path(FOLDER)
    a.set_actor_scale3d(ue.Vector(SCALE, SCALE, SCALE))
    a.set_actor_enable_collision(False)
    les.save_current_level()
    return a.get_actor_label()


if __name__ == '__main__' or True:
    result = {}
    try:
        for s in globals().get('STAGES', []):
            result[s] = globals()['stage_' + s]()
        open(OUT, 'w').write('ok ' + json.dumps(result))
    except Exception:
        open(OUT, 'w').write(traceback.format_exc())
