"""Play-mode checks for the roof defence pass, on both roofs (red = blue turned 180 degrees).

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RoofRevision/pie_cover.py')
    res = await ns['run'](call_tool, 'B')      # or 'R'; writes Saved/RoofRevision/pie_cover_<side>.json
    await ns['stop'](call_tool)

Capsule radius 34, half height 98. Expected stops are listed in the results next to what happened.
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

# name: (start x, y, floor z), yaw, seconds, what should happen
RUNS = {
    'walk_under_gallery': ((12300, 2200, 2002), 0, 2.5, 'passes under the deck (clearance 242 cm)'),
    'climb_gallery_stair': ((12250, 3045, 2002), 0, 3.0, 'ends on the stair/landing at deck height 2300'),
    'deck_into_parapet': ((13200, 2200, 2300), 180, 1.5, 'stops at x 12496 (parapet 12462 + 34)'),
    'into_transformer_skid': ((10150, 1825, 2002), 0, 1.0, 'stops at x 10416'),
    'into_blast_wall': ((10900, 3200, 2002), 0, 1.0, 'stops at x 11116'),
    'into_edge_rack': ((11000, 4600, 2002), 90, 1.0, 'stops at y 5070'),
    'through_rack_gap': ((11850, 4700, 2002), 90, 0.9, 'passes the rack line (y > 5296)'),
    'centre_lane_between_vents': ((11000, 0, 2002), 0, 1.2, 'runs between the vents untouched'),
}
JUMPS = {'on_gallery_deck': (13100, 2200, 2300), 'beside_skid': (10200, 1200, 2002)}
BALLS = [
    ('roll_into_vent', (11250, 775, 2040), (900, 0, -60), 'sent home'),
    ('roll_toward_edge_rack', (11000, 4700, 2040), (0, 900, -60), 'stays on the roof (y < 5110)'),
    ('throw_at_gallery_parapet', (11600, 2200, 2400), (1500, 0, 200), 'rebounds toward the court'),
    ('drop_on_gallery_deck', (13000, 2200, 2700), (0, 0, 0), 'rests on the deck (z 2328)'),
    ('drop_on_skid', (10750, 1825, 2600), (0, 0, 0), 'rests on the tank top (z 2240)'),
    ('drop_on_rack', (11000, 5200, 2600), (0, 0, 0), 'rests on the rack (z ~2180)'),
]


def _m(p, side):
    return p if side == 'B' else (-p[0], -p[1]) + tuple(p[2:])


async def run(call_tool, side='B'):
    await RUN['start']()
    out = {'runs': {}, 'jumps': {}, 'balls': {}, 'vent': {}}
    for name, (st, yaw, secs, expect) in RUNS.items():
        x, y, z = _m(st, side)
        yw = yaw if side == 'B' else yaw + 180
        w, pawn, ctrl = PT['pie']()
        QA['_start'](pawn, ctrl, x, y, z, yw)
        await asyncio.sleep(0.5)
        await PT['hold'](call_tool, 'W', secs)
        await asyncio.sleep(0.4)
        p = PT['pie']()[1].get_actor_location()
        out['runs'][name] = dict(end=[round(p.x), round(p.y), round(p.z - 98)], went=round(math.hypot(p.x - x, p.y - y)),
                                 expect=expect)
    for name, st in JUMPS.items():
        x, y, z = _m(st, side)
        w, pawn, ctrl = PT['pie']()
        QA['_start'](pawn, ctrl, x, y, z, 0)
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
        out['jumps'][name] = dict(feet_peak=round(peak - 98 - z), landed=not mv.is_falling(), end_feet_z=round(p.z - 98),
                                  drift=round(math.hypot(p.x - x, p.y - y)))
    w, pawn, ctrl = PT['pie']()
    pawn.set_actor_location(ue.Vector(0, -6000, 3000), False, True)
    ball = next(a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name().startswith('BRBall'))
    mv = ball.get_component_by_class(ue.ProjectileMovementComponent)
    for name, start, vel, expect in BALLS:
        start, vel = _m(start, side), (vel if side == 'B' else (-vel[0], -vel[1], vel[2]))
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
                                  above_floor=None if f is None else round(l.z - 28 - f), expect=expect,
                                  path_x=[path[0][0], min(p[0] for p in path), max(p[0] for p in path)])
    # last: walk into a vent (lethal). The pawn should die and be replaced.
    x, y, z = _m((11250, 775, 2002), side)
    w, pawn, ctrl = PT['pie']()
    QA['_start'](pawn, ctrl, x, y, z, 0 if side == 'B' else 180)
    await asyncio.sleep(0.5)
    before = pawn
    await PT['hold'](call_tool, 'W', 1.2)
    await asyncio.sleep(0.5)
    dead = None
    try:
        dead = bool(before.call_method('IsDead')) if hasattr(before, 'call_method') else None
    except Exception:
        dead = None
    now = PT['pie']()[1]
    out['vent'] = dict(is_dead=dead, pawn_replaced=(now != before),
                       health=before.get_editor_property('current_hp') if hasattr(before, 'current_hp') else None,
                       pawn_at=None if now is None else [round(v) for v in now.get_actor_location().to_tuple()])
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(OUT + 'pie_cover_%s.json' % side, 'w'), indent=1)
    return out


async def stop(call_tool):
    return await RUN['step'](call_tool, 'stop')
