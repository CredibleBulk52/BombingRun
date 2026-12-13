"""Debug captures for the collision pass: each view as lit, then in the Player Collision view mode (what the pawn hits).

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/col_shots.py')
    await ns['capture'](call_tool)        -> Docs/Induction/Collision/shots/<name>_lit.png and <name>_collision.png
"""
import asyncio
import base64
import os

import unreal as ue

OUT = 'C:/Dev/BombingRun/Docs/Induction/Collision/shots'
SHOTS = {
    'TH_T1_bay': ((6300, 1750, 760), (-14, -90)),
    'TH_T2_switchgear': ((7300, 1250, 760), (-10, 20)),
    'PH_C2_bay_and_beams': ((8050, 3600, 760), (8, 90)),
    'PH_C1_coffers_rack': ((6100, 3650, 700), (14, 60)),
    'Link_W_wall_bays': ((6300, 3300, 700), (-6, -120)),
    'Ramp_shaft': ((7550, 3900, 700), (-18, -90)),
    'CW_R1_recess_Z3': ((6100, -1700, 700), (-6, 90)),
    'CW_L4E_jog': ((7300, -1500, 700), (-4, -20)),
    'CW_D4_door': ((4500, -1200, 600), (0, 0)),
}


def console(cmd):
    ue.SystemLibrary.execute_console_command(ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world(), cmd)


async def capture(call_tool, names=None):
    les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    les.editor_set_game_view(True)
    os.makedirs(OUT, exist_ok=True)
    done = []
    for mode, cmd in (('lit', 'viewmode lit'), ('collision', 'viewmode collisionpawn')):
        console(cmd)
        await asyncio.sleep(0.5)
        for key in names or list(SHOTS):
            loc, (pitch, yaw) = SHOTS[key]
            args = dict(captureTransform={'translation': dict(x=loc[0], y=loc[1], z=loc[2]),
                                          'rotation': dict(pitch=pitch, yaw=yaw, roll=0)}, bShowUI=False)
            for _ in range(2):
                await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
                await asyncio.sleep(0.2)
            r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
            path = os.path.join(OUT, '%s_%s.png' % (key, mode))
            with open(path, 'wb') as f:
                f.write(base64.b64decode(r['image']['data']))
            done.append(path)
    console('viewmode lit')
    return done
