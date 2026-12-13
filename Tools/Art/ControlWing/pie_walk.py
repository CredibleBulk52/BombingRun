"""PIE walk test for the Z3 control wing. Needs PIE running and the async call_tool of the MCP Python tool:

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/pie_walk.py'); await ns['walk'](call_tool)

Places the pawn at each leg's start, faces it down the leg, holds W and reports where it ended. The D4 leg runs straight
at the automatic door from 9 m out, so a door that opened late (or collided) would stop it.
"""
import asyncio

import unreal as ue

LEGS = [
    # name, start (x, y, floor z), yaw, seconds of W, test: (axis, threshold)
    ('corridor_B_through_D4_into_L4D', (4300, -1200, 400), 0, 3.0, ('x', 5800)),
    ('L4D_back_out_through_D4', (6200, -1200, 400), 180, 3.0, ('x', -4800)),
    ('L4D_to_L4E_east_end', (5500, -1250, 400), 0, 4.8, ('x', 8000)),
    ('B_corner_cut_to_portal', (7300, -2000, 400), -14, 3.2, ('x', 8600)),
    ('jog_into_portal_and_beyond', (8000, -2000, 400), 0, 2.0, ('x', 8800)),
    ('L4E_south_into_pad_shaft', (7000, -1300, 400), -90, 2.0, ('y', -2400)),
    ('landing_west_through_hatch', (5800, -1730, 898), 180, 2.0, ('x', -5250)),
]


def pie():
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
    assert w, 'PIE is not running'
    return w, ue.GameplayStatics.get_player_pawn(w, 0), ue.GameplayStatics.get_player_controller(w, 0)


async def walk(call_tool):
    out = {}
    for name, (x, y, z), yaw, secs, (axis, thr) in LEGS:
        w, pawn, ctrl = pie()
        pawn.set_actor_location_and_rotation(ue.Vector(x, y, z + 98), ue.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
        ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=0, yaw=yaw))
        mv = pawn.get_component_by_class(ue.CharacterMovementComponent)
        mv.stop_movement_immediately()
        await asyncio.sleep(0.4)
        await call_tool('InputToolset.InputToolset.ApplyInput',
                        request={'entries': [{'key': {'keyName': 'W'}, 'value': {'x': 1, 'y': 0, 'z': 0}}],
                                 'durationSeconds': secs})
        await asyncio.sleep(0.2)
        w, pawn, ctrl = pie()
        p = pawn.get_actor_location()
        end = dict(x=round(p.x), y=round(p.y), z=round(p.z))
        val = end[axis]
        ok = val >= thr if thr > 0 else val <= -thr
        out[name] = dict(ok=ok, end=end, moved=round(((p.x - x) ** 2 + (p.y - y) ** 2) ** 0.5), speed=round(
            ((p.x - x) ** 2 + (p.y - y) ** 2) ** 0.5 / secs))
    return out
