"""Energy ball audition: shows each ball effect from the Energy Balls pack, one photo per ball, in Play mode.

Runs in a PIE world only, so nothing is placed in or saved to any map. From execute_python:
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Ball/ball_audition.py')
    await ns['shoot'](call_tool, names)      # names: list of NS_ asset names, or None for all
Photos go to Docs/Induction/Ball/audition/<name>.png.
"""
import asyncio
import base64
import os
import runpy

import unreal as ue

PACK = '/Game/EnergyBalls/VFX/'
BALLS = ['NS_EnergyBall_%d' % i for i in range(1, 12)] + ['NS_ElectricBall_1', 'NS_ElectricBall_2', 'NS_ElectricBall_3',
         'NS_FireBall', 'NS_FireBall_2', 'NS_FireBall_3', 'NS_BurningBall', 'NS_MagicalBall', 'NS_MagicalBall_2',
         'NS_MagicalBall_3', 'NS_PoisonBall', 'NS_Energy_Aura_1', 'NS_Energy_Aura_2']
OUT = 'C:/Dev/BombingRun/Docs/Induction/Ball/audition'
PR = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_run.py')

# a spot in the air over the midfield, looking across the court; the camera sits CAM_DIST in front of the effect
SPOT = ue.Vector(0.0, 0.0, 700.0)
CAM_DIST = 260.0
SCALE = 1.0


async def shoot(call_tool, names=None, scale=SCALE, cam_dist=CAM_DIST, warm=1.5):
    w, pawn = await PR['start']()
    pawn.set_actor_location(ue.Vector(0, -3000, 400), False, True)   # keep the player out of frame
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(x['world'] for x in worlds if x['worldType'] == 'PIE')
    cam = dict(location=dict(x=SPOT.x - cam_dist, y=SPOT.y, z=SPOT.z + cam_dist * 0.25),
               rotation=dict(pitch=-14.0, yaw=0.0, roll=0.0), projectionMode='Perspective', fOV=50.0)
    os.makedirs(OUT, exist_ok=True)
    done = []
    for n in names or BALLS:
        sys = ue.load_asset(PACK + n)
        comp = ue.NiagaraFunctionLibrary.spawn_system_at_location(w, sys, SPOT, ue.Rotator(), ue.Vector(scale, scale, scale), True, True)
        await asyncio.sleep(warm)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world=world, camera=cam, mode='Lit',
                            options=dict(width=900, height=700, screenPercentage=1.0))
        img = r['image']
        data = img.get('data') if isinstance(img, dict) else None
        if data:
            open(os.path.join(OUT, n + '.png'), 'wb').write(base64.b64decode(data))
        done.append((n, bool(data)))
        comp.destroy_component(comp)
        await asyncio.sleep(0.2)
    return done


async def tint_test(call_tool, path, tints, scale=0.3, cam_dist=300.0, warm=2.5, stem='tint'):
    """Spawn one effect per tint (User.TeamTint), photograph each. tints: {label: (r, g, b) or None}."""
    w, pawn = await PR['start']()
    pawn.set_actor_location(ue.Vector(0, -3000, 400), False, True)
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(x['world'] for x in worlds if x['worldType'] == 'PIE')
    cam = dict(location=dict(x=SPOT.x - cam_dist, y=SPOT.y, z=SPOT.z + cam_dist * 0.25),
               rotation=dict(pitch=-14.0, yaw=0.0, roll=0.0), projectionMode='Perspective', fOV=50.0)
    sys = ue.load_asset(path)
    out = []
    for label, tint in tints.items():
        comp = ue.NiagaraFunctionLibrary.spawn_system_at_location(w, sys, SPOT, ue.Rotator(), ue.Vector(scale, scale, scale), True, True)
        if tint:
            comp.set_variable_linear_color('TeamTint', ue.LinearColor(*tint, 1.0))
        await asyncio.sleep(warm)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world=world, camera=cam, mode='Lit',
                            options=dict(width=900, height=700, screenPercentage=1.0))
        p = os.path.join(OUT, '%s_%s.png' % (stem, label))
        open(p, 'wb').write(base64.b64decode(r['image']['data']))
        out.append(p)
        comp.destroy_component(comp)
        await asyncio.sleep(0.2)
    return out
