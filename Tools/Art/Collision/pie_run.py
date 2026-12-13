"""One Play-mode QA step per call (keeps each editor call small). From execute_python (top-level await works):

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_run.py')
    res = await ns['step'](call_tool, 'runs')       # or bays / balls / jumps / clearance / beams / discs / stop
Each step starts PIE if needed (quad jump: JumpMaxCount 4), runs, writes Saved/pie_qa_<step>.json.
"""
import asyncio
import json
import runpy

import unreal as ue

les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ues = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)


async def start():
    if not les.is_in_play_in_editor():
        assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
        les.editor_request_begin_play()
    for _ in range(80):
        await asyncio.sleep(0.5)
        w = ues.get_game_world()
        if w and ue.GameplayStatics.get_player_pawn(w, 0):
            break
    await asyncio.sleep(1.0)
    w = ues.get_game_world()
    pawn = ue.GameplayStatics.get_player_pawn(w, 0)
    pawn.set_editor_property('jump_max_count', 4)
    return w, pawn


async def step(call_tool, name, only=None):
    if name == 'stop':
        if les.is_in_play_in_editor():
            les.editor_request_end_play()
        for _ in range(40):
            await asyncio.sleep(0.25)
            if not les.is_in_play_in_editor():
                break
        return dict(stopped=not les.is_in_play_in_editor())
    await start()
    if name in ('bays', 'balls'):
        ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_tests.py')
        res = await (ns['bays'](call_tool, only) if name == 'bays' else ns['balls'](only))
    else:
        ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_qa.py')
        f = ns[name]
        if name in ('runs', 'jumps'):
            res = await f(call_tool, only)
        elif name == 'discs':
            res = await f(only)
        else:
            res = f()
    json.dump(res, open('C:/Dev/BombingRun/Saved/pie_qa_%s.json' % name, 'w'), indent=1)
    return res
