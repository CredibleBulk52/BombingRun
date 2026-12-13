"""Offscreen captures for Docs/Induction/RedBase (editor world; viewport, selection and level untouched).

    import runpy
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/shots.py')
    await ns['capture'](call_tool, ns['SETS']['before'], 'before')

A shot is stem: ((x, y, z), (pitch, yaw), fov or None, ortho width or None, (w, h)).
`mirror(shots)` turns blue-side shots into their red twins (180 degrees about the arena centre).
"""
import base64
import os

ROOT = 'C:/Dev/BombingRun/Docs/Induction/RedBase'


def mirror(shots, tag='R'):
    out = {}
    for stem, ((x, y, z), (p, yaw), fov, ortho, wh) in shots.items():
        out[stem.replace('B_', tag + '_', 1)] = ((-x, -y, z), (p, yaw + 180), fov, ortho, wh)
    return out


OVER = {
    'A0_arena_overhead': ((0, 0, 40000), (-90, -90), None, 32000, (2400, 1500)),
    'A1_blue_overhead': ((10000, 0, 30000), (-90, -90), None, 12000, (1600, 1300)),
    'A2_red_overhead': ((-10000, 0, 30000), (-90, 90), None, 12000, (1600, 1300)),
}


V = (1280, 720)
ROOMS_B = {
    'R01_B_transformer_hall': ((5450, 1400, 570), (0, 0), 90, None, V),
    'R02_B_core_aperture': ((7600, 1400, 570), (16, 0), 90, None, V),
    'R03_B_pump_hall': ((8600, 4100, 570), (-8, -10), 90, None, V),
    'R04_B_control_wing': ((7600, -1700, 570), (-6, 0), 90, None, V),
    'R05_B_switchback': ((4400, -1850, 570), (0, 175), 90, None, V),
    'R06_B_coolant_exchange': ((6950, 0, 170), (0, 0), 90, None, V),
    'R07_B_sump_race': ((8473, -1500, -360), (0, 90), 90, None, V),
    'R08_B_goal_chamber': ((10400, 0, 1200), (-3, 0), 90, None, V),
    'R09_B_receiver_bridge': ((14150, 300, 570), (-20, 200), 90, None, V),
    'R10_B_roof': ((9000, -3000, 3200), (-25, 30), 90, None, V),
    'R11_B_shaft_pad': ((7300, -1800, 700), (-20, -90), 90, None, V),
    'R12_B_exterior': ((1500, 3500, 1800), (-12, -20), 90, None, V),
}


async def capture(call_tool, shots, sub, mode='Lit'):
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(w['world'] for w in worlds if w['worldType'] == 'Editor')
    out = os.path.join(ROOT, sub)
    os.makedirs(out, exist_ok=True)
    done = []
    for stem, ((x, y, z), (pitch, yaw), fov, ortho, (w, h)) in shots.items():
        cam = dict(location=dict(x=x, y=y, z=z), rotation=dict(pitch=pitch, yaw=yaw, roll=0))
        if ortho:
            cam.update(projectionMode='Orthographic', orthoWidth=ortho)
        else:
            cam.update(projectionMode='Perspective', fOV=fov)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world=world, camera=cam, mode=mode,
                            options=dict(width=w, height=h, screenPercentage=1))
        path = os.path.join(out, stem + '.png')
        with open(path, 'wb') as f:
            f.write(base64.b64decode(r['image']['data']))
        done.append([stem, r['width'], r['height'], r.get('warnings', [])])
    return done
