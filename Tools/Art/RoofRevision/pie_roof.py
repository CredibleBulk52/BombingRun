"""Play-mode checks for the roof revision, on both roofs (red = blue turned 180 degrees).

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RoofRevision/pie_roof.py')
    res = await ns['run'](call_tool, 'B')      # or 'R'; starts PIE if needed, writes Saved/RoofRevision/pie_<side>.json
    await ns['stop'](call_tool)

Runs: the pawn holds W from a start spot (feet on the roof). Stack C's collider is r 375, the pawn capsule r 34, so a run
into it should stop 409 cm from its centre. Jumps: quad jump on the new paving. Balls: the match ball is placed and
pushed, then left 5 s; the rest point and floor under it are reported.
"""
import asyncio
import json
import math
import os
import runpy

import unreal as ue

COL = 'C:/Dev/BombingRun/Tools/Art/Collision/'
RUN = runpy.run_path(COL + 'pie_run.py')
QA = runpy.run_path(COL + 'pie_qa.py')
PT = runpy.run_path(COL + 'pie_tests.py')
OUT = 'C:/Dev/BombingRun/Saved/RoofRevision/'
ROOF = 2002
C = (8200, 4300)

RUNS = {   # name: (start x, y), yaw, seconds
    'into_stackC_from_court_side': ((7300, 4300), 0, 1.5),
    'into_stackC_along_trench': ((8200, 3300), 90, 1.5),
    'past_stackC_north_gap': ((7200, 4950), 0, 2.0),
    'past_stackC_south_side': ((7200, 3750), 0, 2.0),
    'across_old_stackC_spot': ((6500, 0), 0, 2.0),
    'across_front_paving': ((6000, -2800), 90, 2.5),
    'across_north_strip': ((9800, 5000), 180, 2.5),
}
JUMPS = {'beside_stackC': (7600, 3600), 'old_stackC_spot': (7400, 0), 'north_strip': (9500, 4800)}
BALLS = [
    ('throw_at_stackC', (7200, 4300, 2600), (1500, 0, 300)),
    ('roll_into_stackC', (7400, 4250, 2040), (900, 0, -60)),
    ('roll_across_old_spot', (6600, 0, 2040), (900, 0, -60)),
    ('drop_on_trench', (8200, 2500, 2400), (0, 0, 0)),
    ('drop_on_nozzle', (8200, 3900, 2400), (0, 0, 0)),
]


def _p(v, side):
    return v if side == 'B' else tuple([-v[0], -v[1]] + list(v[2:]))


def _ball_v(v, side):
    return v if side == 'B' else (-v[0], -v[1], v[2])


async def run(call_tool, side='B'):
    await RUN['start']()
    s = 1 if side == 'B' else -1
    out = {'runs': {}, 'jumps': {}, 'balls': {}}
    for name, ((x, y), yaw, secs) in RUNS.items():
        x, y = _p((x, y), side)
        yw = yaw if side == 'B' else yaw + 180
        w, pawn, ctrl = PT['pie']()
        QA['_start'](pawn, ctrl, x, y, ROOF, yw)
        await asyncio.sleep(0.5)
        await PT['hold'](call_tool, 'W', secs)
        await asyncio.sleep(0.3)
        p = PT['pie']()[1].get_actor_location()
        out['runs'][name] = dict(went=round(math.hypot(p.x - x, p.y - y)), end=[round(p.x), round(p.y), round(p.z)],
                                 from_stackC=round(math.hypot(p.x - s * C[0], p.y - s * C[1])),
                                 feet_z=round(p.z - 98))
    for name, (x, y) in JUMPS.items():
        x, y = _p((x, y), side)
        w, pawn, ctrl = PT['pie']()
        QA['_start'](pawn, ctrl, x, y, ROOF, 0)
        await asyncio.sleep(0.5)
        peak = 0
        for k in range(4):
            await PT['hold'](call_tool, 'SpaceBar', 0.08)
            for _ in range(12):
                await asyncio.sleep(0.1)
                peak = max(peak, PT['pie']()[1].get_actor_location().z)
        for _ in range(30):
            await asyncio.sleep(0.1)
        p = PT['pie']()[1].get_actor_location()
        mv = PT['pie']()[1].get_component_by_class(ue.CharacterMovementComponent)
        out['jumps'][name] = dict(feet_peak=round(peak - 98 - ROOF), landed=not mv.is_falling(), end_feet_z=round(p.z - 98),
                                  drift=round(math.hypot(p.x - x, p.y - y)))
    w, pawn, ctrl = PT['pie']()
    pawn.set_actor_location(ue.Vector(0, -6000, 3000), False, True)
    ball = next(a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name().startswith('BRBall'))
    mv = ball.get_component_by_class(ue.ProjectileMovementComponent)
    for name, start, vel in BALLS:
        start, vel = _p(start, side), _ball_v(vel, side)
        ball.set_actor_location(ue.Vector(*start), False, True)
        vel = (vel[0], vel[1], vel[2] or -60)
        mv.set_updated_component(ball.root_component)
        mv.set_editor_property('velocity', ue.Vector(*vel))
        mv.activate(True)
        path = []
        for i in range(25):
            await asyncio.sleep(0.2)
            l = ball.get_actor_location()
            path.append((round(l.x), round(l.y), round(l.z)))
        l = ball.get_actor_location()
        f = PT['floor_under'](w, l.x, l.y, l.z + 5)
        out['balls'][name] = dict(rest=[round(l.x), round(l.y), round(l.z)], floor_below=f,
                                  above_floor=None if f is None else round(l.z - 28 - f),
                                  min_x_reached=min(p[0] * s for p in path) * s, max_x_reached=max(p[0] * s for p in path) * s)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(OUT + 'pie_%s.json' % side, 'w'), indent=1)
    return out


async def stop(call_tool):
    return await RUN['step'](call_tool, 'stop')
