"""PIE checks for the base effects: stand somewhere, look somewhere, grab a burst of game-viewport frames.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Effects/fx_pie.py')
    await ns['burst'](call_tool, 'arc_B', (1500, 0, 2000), (28, 0), 16, 0.2)
Frames go to Docs/Induction/Effects/<folder>/<stem>_NN.png. Start/stop PIE with Collision/pie_run.py.
"""
import asyncio
import base64
import os
import runpy

import unreal as ue

ROOT = 'C:/Dev/BombingRun/Docs/Induction/Effects'
PR = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_run.py')
PT = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_tests.py')


async def place(x, y, z, pitch, yaw):
    w, pawn = await PR['start']()
    ctrl = ue.GameplayStatics.get_player_controller(w, 0)
    fz = PT['floor_under'](w, x, y, z)
    pawn.set_actor_location_and_rotation(ue.Vector(x, y, (fz if fz is not None else z) + 98), ue.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
    ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=pitch, yaw=yaw))
    pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
    await asyncio.sleep(0.6)
    return fz


async def view(x, y, z, pitch, yaw, fov=90):
    """Look through a free camera in the PIE world (no pawn, weapon or floor needed)."""
    w, pawn = await PR['start']()
    ctrl = ue.GameplayStatics.get_player_controller(w, 0)
    cam = None
    for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.CameraActor):
        if a.get_actor_label() == 'FX_PieCam' or a.get_name().startswith('FX_PieCam'):
            cam = a
    assert cam, 'place a CameraActor labelled FX_PieCam in the level before starting PIE'
    cam.set_actor_location_and_rotation(ue.Vector(x, y, z), ue.Rotator(roll=0, pitch=pitch, yaw=yaw), False, True)
    cam.camera_component.set_editor_property('field_of_view', fov)
    ctrl.set_view_target_with_blend(cam, 0.0)
    await asyncio.sleep(0.5)
    return None


async def burst(call_tool, stem, xyz, py, n=12, gap=0.2, folder='pie', cam=False):
    fz = await (view(*xyz, *py) if cam else place(*xyz, *py))
    if cam:
        await asyncio.sleep(1.5)   # a fresh PIE respawns the pawn and resets the view, so set it again
        await view(*xyz, *py)
    out = os.path.join(ROOT, folder)
    os.makedirs(out, exist_ok=True)
    files = []
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(w['world'] for w in worlds if w['worldType'] == 'PIE')
    for i in range(n):
        if cam:   # respawns can steal the view back at any time, so re-aim before every frame
            await view(*xyz, *py)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world=world, maxResolution=1280)
        p = os.path.join(out, '%s_%02d.png' % (stem, i))
        with open(p, 'wb') as f:
            f.write(base64.b64decode(r['image']['data']))
        files.append(p)
        await asyncio.sleep(gap)
    return dict(floor=fz, files=files)
