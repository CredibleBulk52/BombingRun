"""Play-mode collision tests for the collision pass. Needs PIE running and the MCP's async call_tool:

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_tests.py')
    res = await ns['bays'](call_tool)       # walk into every opened bay and back out
    res = await ns['balls']()               # drop and throw the match ball at machinery, haunches and bays

bays: the pawn is placed in front of each bay facing in, holds W, then holds S. A bay that keeps the pawn (it comes
back less than 60 % of the way it went in) is a trap; a forward run that stops far short of the back is a snag.
balls: the match ball is moved (player parked far away), given a velocity and left to settle for 5 s; the rest
point is reported with the floor height under it, so balls stuck above the floor or wedged in gaps show up.
"""
import asyncio
import math

import unreal as ue

# name: (start x, y, floor z), yaw into the bay, seconds in
BAYS = {
    'TH_T1': ((6300, 1150, 400), -90, 1.6), 'TH_T2': ((7725, 1150, 400), -90, 1.8),
    'TH_switchgear': ((7725, 1650, 400), 90, 1.4), 'TH_door_niche': ((7080, 1650, 400), 90, 1.4),
    'PH_C1': ((6500, 4150, 400), 90, 1.6), 'PH_C2': ((8075, 4150, 400), 90, 1.6), 'PH_C3': ((9600, 4150, 400), 90, 1.6),
    'PH_niche_S1': ((7050, 3850, 400), -90, 1.4), 'PH_niche_S2': ((8000, 3850, 400), -90, 1.4),
    'PH_niche_S3': ((9800, 3850, 400), -90, 1.4),
    'Link_W_west_bays': ((6200, 2720, 400), 180, 1.4), 'Link_W_east_bays': ((6400, 3040, 400), 0, 1.4),
    'Link_E_west_bay': ((8400, 2950, 400), 180, 1.0), 'Link_E_east_bay': ((8400, 2720, 400), 0, 1.0),
    'CW_R1': ((6100, -1250, 400), 90, 1.4), 'CW_R2': ((7550, -1250, 400), 90, 1.4), 'CW_R3': ((7900, -1200, 400), 0, 1.4),
    'Ramp_down': ((7550, 3700, 400), -90, 3.2), 'Ramp_up': ((7550, 2300, 0), 90, 3.2),
    'D4_east': ((4300, -1200, 400), 0, 3.0), 'D4_west': ((6200, -1200, 400), 180, 3.0),
    'Hatch_west': ((5800, -1730, 898), 180, 2.0),
}

# ball tests: name, start, velocity (cm/s)
BALL_SHOTS = [
    ('drop_T1_top', (6300, 760, 1150), (0, 0, 0)), ('drop_T1_front', (6100, 860, 1000), (0, 150, 0)),
    ('drop_T2_top', (7725, 650, 1150), (0, 0, 0)), ('drop_T2_side', (7450, 700, 1000), (100, 0, 0)),
    ('drop_switchgear', (7725, 1980, 860), (0, 0, 0)),
    ('drop_C1_pumps', (6300, 4650, 950), (0, 0, 0)), ('drop_C1_pumps2', (6800, 4600, 950), (0, -100, 0)),
    ('drop_C2_exchanger', (8000, 4620, 950), (0, 0, 0)), ('drop_C3_valves', (9600, 4620, 950), (0, 0, 0)),
    ('drop_rack', (7000, 4420, 1150), (0, 0, 0)),
    ('drop_link_tray_W', (5950, 2700, 1150), (0, 0, 0)), ('drop_link_tray_E', (8490, 2700, 1150), (0, 0, 0)),
    ('drop_R1_desk', (6000, -820, 900), (0, 0, 0)), ('drop_R2_desk', (7550, -830, 900), (0, 0, 0)),
    ('drop_R3', (8370, -1200, 900), (0, 0, 0)),
    ('throw_at_link_haunch', (6300, 2700, 700), (-900, 0, 700)), ('throw_at_hall_haunch', (7600, 4000, 700), (0, 900, 700)),
    ('throw_at_T1_bay', (6300, 1500, 600), (0, -1500, 200)), ('throw_at_C2_bay', (8000, 3800, 600), (0, 1500, 200)),
    ('throw_through_D4_closed', (4700, -1200, 550), (1600, 0, 100)),
    ('throw_at_ramp_lintel', (7550, 3300, 500), (0, -1400, 300)),
]


def pie():
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
    assert w, 'PIE is not running'
    return w, ue.GameplayStatics.get_player_pawn(w, 0), ue.GameplayStatics.get_player_controller(w, 0)


def floor_under(w, x, y, z):
    h = ue.SystemLibrary.line_trace_single_by_profile(w, ue.Vector(x, y, z), ue.Vector(x, y, z - 3000), 'Pawn', False,
                                                      [], ue.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return round(t[5].z) if t and t[0] else None


async def hold(call_tool, key, secs):
    await call_tool('InputToolset.InputToolset.ApplyInput',
                    request={'entries': [{'key': {'keyName': key}, 'value': {'x': 1, 'y': 0, 'z': 0}}], 'durationSeconds': secs})


async def bays(call_tool, only=None):
    out = {}
    for name, ((x, y, z), yaw, secs) in BAYS.items():
        if only and name not in only:
            continue
        w, pawn, ctrl = pie()
        pawn.set_actor_location_and_rotation(ue.Vector(x, y, z + 98), ue.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
        ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=0, yaw=yaw))
        pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
        await asyncio.sleep(0.4)
        await hold(call_tool, 'W', secs)
        await asyncio.sleep(0.3)
        p1 = pie()[1].get_actor_location()
        await hold(call_tool, 'S', secs + 0.4)
        await asyncio.sleep(0.3)
        p2 = pie()[1].get_actor_location()
        went = math.hypot(p1.x - x, p1.y - y)
        back = math.hypot(p2.x - p1.x, p2.y - p1.y)
        out[name] = dict(went=round(went), back=round(back), trapped=back < 0.6 * went and went > 60,
                         end_in=[round(p1.x), round(p1.y), round(p1.z)], end_out=[round(p2.x), round(p2.y), round(p2.z)],
                         speed_in=round(went / secs))
    return out


async def balls(only=None):
    w, pawn, ctrl = pie()
    ball = next(a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name().startswith('BRBall'))
    pawn.set_actor_location(ue.Vector(0, -6000, 3000), False, True)          # park the player well away
    mv = ball.get_component_by_class(ue.ProjectileMovementComponent)
    out = {}
    for name, start, vel in BALL_SHOTS:
        if only and name not in only:
            continue
        ball.set_actor_location(ue.Vector(*start), False, True)
        vel = (vel[0], vel[1], vel[2] or -60)        # a resting ball's movement stops simulating; restart it
        mv.set_updated_component(ball.root_component)
        mv.set_editor_property('velocity', ue.Vector(*vel))
        mv.activate(True)
        path = []
        for i in range(25):
            await asyncio.sleep(0.2)
            l = ball.get_actor_location()
            path.append((round(l.x), round(l.y), round(l.z)))
        l = ball.get_actor_location()
        f = floor_under(w, l.x, l.y, l.z + 5)
        moving = math.dist(path[-1], path[-4]) > 5
        out[name] = dict(rest=[round(l.x), round(l.y), round(l.z)], floor_below=f,
                         above_floor=None if f is None else round(l.z - 28 - f), still_moving=moving)
    return out
