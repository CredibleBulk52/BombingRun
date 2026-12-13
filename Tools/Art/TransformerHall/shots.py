"""Before/after cameras for the L4-A Transformer Hall pass.

Run from execute_python (needs the async call_tool the MCP Python tool provides):

    import runpy
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/shots.py')
    await ns['capture'](call_tool, 'before', ['S20', 'P1'])

Images go to Docs/Induction/TransformerHall/<phase>/<name>.png. Overlays are off (game view, no UI).
Positions are world cm; eye height is 1.7 m above the +4 m floor (z 570).
"""
import asyncio
import base64
import os

import unreal as ue

OUT = 'C:/Dev/BombingRun/Docs/Induction/TransformerHall'

# name: (file stem, (x, y, z), (pitch, yaw))
SHOTS = {
    # existing survey cameras (Docs/Induction/InteriorSurvey/01, photo index)
    'S20': ('S20_L4A_from_gate01', (5450, 1400, 570), (0, 0)),
    'S21': ('S21_L4A_reverse_to_gate01', (8450, 1450, 570), (0, 180)),
    'S22': ('S22_L4B_north_link_west', (6000, 1100, 570), (0, 60)),  # survey camera, yaw as recorded
    # new player-height views
    'P1': ('P1_threshold_outside_gate01', (4950, 1400, 570), (0, 0)),
    'P2': ('P2_mid_hall_toward_arena_entrance', (7700, 1250, 570), (0, 180)),
    'P3': ('P3_west_end_toward_deeper_base', (5900, 1100, 570), (0, 15)),
    'P4': ('P4_east_end_turn_north', (8000, 1150, 570), (0, 60)),
    'P5': ('P5_from_north_link_back_into_hall', (6300, 2900, 570), (0, -90)),
    'P6': ('P6_look_up_ceiling', (6100, 1400, 570), (32, 10)),
    'P7': ('P7_east_link_into_hall', (8400, 2900, 570), (0, -110)),
    # fidelity-pass detail views, still from player standing positions on the hall floor
    'F1': ('F1_core_aperture', (7600, 1400, 570), (16, 0)),
    'F2': ('F2_core_aperture_oblique', (8150, 1000, 570), (14, 35)),
    'F3': ('F3_T1_recess', (6300, 1320, 570), (8, -90)),
    'F4': ('F4_T2_recess', (7725, 1320, 570), (8, -90)),
    'F5': ('F5_switchgear_recess', (7725, 1480, 570), (6, 90)),
    'F6': ('F6_T1_bushings_overhead', (6150, 1250, 570), (34, -70)),
}


async def capture(call_tool, phase, names=None, warm=1):
    les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    les.editor_set_game_view(True)
    folder = os.path.join(OUT, phase)
    os.makedirs(folder, exist_ok=True)
    done = []
    for key in names or list(SHOTS):
        stem, loc, (pitch, yaw) = SHOTS[key]
        args = dict(captureTransform={'translation': dict(x=loc[0], y=loc[1], z=loc[2]),
                                      'rotation': dict(pitch=pitch, yaw=yaw, roll=0)}, bShowUI=False)
        for _ in range(warm):
            await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
            await asyncio.sleep(0.2)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport', **args)
        path = os.path.join(folder, stem + '.png')
        with open(path, 'wb') as f:
            f.write(base64.b64decode(r['image']['data']))
        done.append(path)
    return done
