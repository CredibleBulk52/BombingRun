"""PIE walk test for the L4-A Transformer Hall. Needs PIE running and the async call_tool of the MCP Python tool:

    import runpy; ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/pie_walk.py')
    await ns['walk'](call_tool)

Places the player pawn at each leg's start, faces it down the leg, holds W (forward) and reports where it ended.
"""
import asyncio

import unreal as ue

LEGS = [
    # name, start (x, y), yaw, seconds of W, test: (axis, threshold) the end point must pass
    ('gate01_into_hall_to_core_wall', (4950, 1400), 0, 6.0, ('x', 8300)),
    ('hall_into_west_link', (6300, 1300), 90, 2.5, ('y', 2400)),
    ('hall_into_east_link', (8400, 1300), 90, 2.5, ('y', 2400)),
    ('west_link_back_into_hall', (6300, 2800), -90, 2.5, ('y', -1200)),
    ('core_wall_back_out_through_gate01', (8400, 1400), 180, 6.0, ('x', -5200)),
    ('south_aisle_past_T1_T2', (5450, 1000), 0, 5.0, ('x', 8200)),
    ('north_aisle_past_switchgear', (5450, 1800), 0, 5.0, ('x', 8200)),
    ('east_wall_past_core_aperture', (8466, 1000), 90, 3.0, ('y', 1900)),
]


def pie():
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
    assert w, 'PIE is not running'
    pawn = ue.GameplayStatics.get_player_pawn(w, 0)
    ctrl = ue.GameplayStatics.get_player_controller(w, 0)
    return w, pawn, ctrl


async def walk(call_tool):
    out = {}
    for name, (x, y), yaw, secs, (axis, thr) in LEGS:
        w, pawn, ctrl = pie()
        if not pawn:
            out[name] = 'no pawn'
            continue
        pawn.set_actor_location_and_rotation(ue.Vector(x, y, 400 + 98), ue.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
        ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=0, yaw=yaw))
        mv = pawn.get_component_by_class(ue.CharacterMovementComponent)
        if mv:
            mv.stop_movement_immediately()
        await asyncio.sleep(0.3)
        await call_tool('InputToolset.InputToolset.ApplyInput',
                        request={'entries': [{'key': {'keyName': 'W'}, 'value': {'x': 1, 'y': 0, 'z': 0}}],
                                 'durationSeconds': secs})
        await asyncio.sleep(0.2)
        w, pawn, ctrl = pie()
        p = pawn.get_actor_location()
        end = dict(x=round(p.x), y=round(p.y), z=round(p.z))
        val = end[axis]
        ok = val >= thr if thr > 0 else val <= -thr
        out[name] = dict(ok=ok, end=end, moved=round(((p.x - x) ** 2 + (p.y - y) ** 2) ** 0.5),
                         mode=str(mv.movement_mode) if mv else None)
    return out


async def jump_probe(call_tool, x=7000, y=1400, presses=4):
    """Quad jump in the open hall; samples the pawn's height every 0.1 s and returns the highest feet height."""
    w, pawn, ctrl = pie()
    pawn.set_actor_location_and_rotation(ue.Vector(x, y, 498), ue.Rotator(roll=0, pitch=0, yaw=0), False, True)
    await asyncio.sleep(0.4)
    top = 0
    for i in range(presses):
        await call_tool('InputToolset.InputToolset.ApplyInput',
                        request={'entries': [{'key': {'keyName': 'SpaceBar'}, 'value': {'x': 1, 'y': 0, 'z': 0}}],
                                 'durationSeconds': 0.1})
        for _ in range(12):
            await asyncio.sleep(0.1)
            top = max(top, pie()[1].get_actor_location().z)
    for _ in range(60):
        await asyncio.sleep(0.1)
        top = max(top, pie()[1].get_actor_location().z)
        if pie()[1].get_movement_component().is_moving_on_ground():
            break
    return dict(feet_rise_cm=round(top - 96 - 400), landed=pie()[1].get_movement_component().is_moving_on_ground())
