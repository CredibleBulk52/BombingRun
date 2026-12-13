"""Player-height views for the wayfinding audit (Docs/Induction/Wayfinding/shots). Read-only: it records the
editor camera and game-view flag first and puts both back afterwards. The committed copies were shrunk to
1747 px JPEGs (PowerShell System.Drawing) to keep the repository small.

    import runpy
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Wayfinding/shots.py')
    await ns['capture'](call_tool)
"""
import asyncio
import base64
import os

import unreal as ue

OUT = 'C:/Dev/BombingRun/Docs/Induction/Wayfinding/shots'

# name: (file stem, (x, y, z), (pitch, yaw)); eye 1.7 m above the floor
SHOTS = {
    'W01': ('W01_TH_east_end_floor_arrow', (7750, 1400, 570), (-14, 0)),
    'W02': ('W02_PH_end_wall_chevrons', (9500, 4000, 570), (0, 0)),
    'W03': ('W03_PH_core_access_sign', (9900, 3900, 570), (4, -140)),
    'W04': ('W04_CX_T_junction', (6950, 0, 170), (0, 0)),
    'W05': ('W05_Z3_switchback_west_end', (4350, -1900, 570), (0, 180)),
    'W06': ('W06_Z3_switchback_divider_end', (3990, -1650, 570), (0, 30)),
    'W07': ('W07_Z3_D4_inside', (5750, -1230, 570), (4, 180)),
    'W08': ('W08_Z3_GW1_core_gallery_portal', (7900, -2000, 570), (4, 0)),
    'W09': ('W09_Z3_L9_service_sign', (7400, -2000, 570), (0, 180)),
    'W10': ('W10_D3_side_door_inbound', (5450, 4000, 570), (0, 0)),
    'W11': ('W11_spine_south_drop', (7500, -2500, 170), (0, -70)),
    'W12': ('W12_D1_foyer_inbound', (5500, 0, 170), (0, 0)),
}


async def capture(call_tool, names=None, warm=1):
    ues = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    loc, rot = ues.get_level_viewport_camera_info()
    game_view = les.editor_get_game_view()
    les.editor_set_game_view(True)
    os.makedirs(OUT, exist_ok=True)
    done = []
    try:
        for key in names or list(SHOTS):
            stem, p, (pitch, yaw) = SHOTS[key]
            args = dict(captureTransform={'translation': dict(x=p[0], y=p[1], z=p[2]),
                                          'rotation': dict(pitch=pitch, yaw=yaw, roll=0)}, bShowUI=False)
            for _ in range(warm):
                await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
                await asyncio.sleep(0.2)
            r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
            path = os.path.join(OUT, stem + '.png')
            with open(path, 'wb') as f:
                f.write(base64.b64decode(r['image']['data']))
            done.append(path)
    finally:
        les.editor_set_game_view(game_view)
        ues.set_level_viewport_camera_info(loc, rot)
    return done


# after placement: one view per new sign or chevron set
AFTER = {
    'A01': ('A01_D1_inbound', (5600, 0, 170), (0, 0)),
    'A02': ('A02_Gate01_inbound', (5450, 1300, 570), (0, 60)),
    'A03': ('A03_TH_east_end', (7750, 1400, 570), (-14, 15)),
    'A04': ('A04_D3_inbound', (5450, 4000, 570), (0, 35)),
    'A05': ('A05_PH_side_entry', (8600, 4100, 570), (-8, -10)),
    'A06': ('A06_PH_end_wall', (9500, 4000, 570), (0, 0)),
    'A07': ('A07_Z3_D4_inbound', (5350, -1200, 570), (0, 50)),
    'A08': ('A08_Z3_switchback', (4400, -1850, 570), (0, 175)),
    'A09': ('A09_L4E_to_GW1', (7600, -1700, 570), (-6, 0)),
    'A10': ('A10_PH_L0_top', (7550, 3550, 570), (-15, 40)),
    'A11': ('A11_bridge', (14150, 300, 570), (-20, 200)),
    'A12': ('A12_sump_header', (8300, -2925, -30), (0, 0)),
    'A13': ('A13_sump_race', (8473, -1500, -360), (0, 90)),
}
SHOTS.update(AFTER)
