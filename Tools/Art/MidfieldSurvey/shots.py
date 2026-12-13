"""Midfield photos for Docs/Induction/MidfieldSurvey/photos. Offscreen scene capture: the editor viewport camera,
selection and level are not touched, and nothing is saved.

    import runpy
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/MidfieldSurvey/shots.py')
    await ns['capture'](call_tool)
"""
import base64
import os

OUT = 'C:/Dev/BombingRun/Docs/Induction/MidfieldSurvey/photos'

# stem: (location cm, (pitch, yaw), fov or None, ortho width or None, (w, h))
SHOTS = {
    'M01_overhead_ortho': ((0, 0, 30000), (-90, -90), None, 12000, (1920, 1720)),
    'M02_elevated_three_quarter': ((0, -17000, 11000), (-32, 90), 75, None, (1920, 1080)),
    'M03_eye_toward_blue': ((1200, -1500, 170), (2, 0), 90, None, (1920, 1080)),
    'M04_eye_toward_red': ((-1200, 1500, 170), (2, 180), 90, None, (1920, 1080)),
    'M05_side_elevation_from_south': ((0, -20000, 900), (0, 90), None, 13000, (1920, 800)),
    'M06_blue_relay_deck_to_ball': ((2400, -2500, 1070), (-8, 165), 90, None, (1920, 1080)),
    'M07_north_stone_across_court': ((0, 4000, 170), (0, -90), 90, None, (1920, 1080)),
    'M08_relay_deck_slot': ((2050, -2500, 2600), (-90, 0), 60, None, (1920, 1080)),
}


async def capture(call_tool, names=None, mode='Lit'):
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(w['world'] for w in worlds if w['worldType'] == 'Editor')
    os.makedirs(OUT, exist_ok=True)
    done = []
    for stem in names or list(SHOTS):
        (x, y, z), (pitch, yaw), fov, ortho, (w, h) = SHOTS[stem]
        cam = dict(location=dict(x=x, y=y, z=z), rotation=dict(pitch=pitch, yaw=yaw, roll=0))
        if ortho:
            cam.update(projectionMode='Orthographic', orthoWidth=ortho)
        else:
            cam.update(projectionMode='Perspective', fOV=fov)
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world=world, camera=cam, mode=mode,
                            options=dict(width=w, height=h, screenPercentage=1))
        path = os.path.join(OUT, stem + '.png')
        with open(path, 'wb') as f:
            f.write(base64.b64decode(r['image']['data']))
        done.append((path, r['width'], r['height'], r.get('warnings', [])))
    return done
