"""Records the pad shaft launch in PIE (needs PIE running and the async call_tool of the MCP Python tool):

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/pad_record.py')
    res = await ns['record'](call_tool, 'before')

Drops the pawn onto Blue_Pad_ShaftToRoof from three start points (pad centre, its east and west edges), samples the
pawn every 50 ms for 5.5 s and writes Saved/cw_pad_<tag>.json. compare() reports the largest difference between two runs.
"""
import asyncio
import json

import unreal as ue

STARTS = {'centre': (7300, -2600), 'east_edge': (7440, -2600), 'west_edge': (7180, -2600)}
OUT = 'C:/Dev/BombingRun/Saved/cw_pad_%s.json'


def pie():
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
    assert w, 'PIE is not running'
    return w, ue.GameplayStatics.get_player_pawn(w, 0)


async def record(call_tool, tag):
    out = {}
    for name, (x, y) in STARTS.items():
        w, pawn = pie()
        mv = pawn.get_component_by_class(ue.CharacterMovementComponent)
        # park away from the pad first so the trigger sees a fresh overlap
        pawn.set_actor_location(ue.Vector(7300, -1500, 520), False, True)
        mv.stop_movement_immediately()
        await asyncio.sleep(0.6)
        pawn.set_actor_location(ue.Vector(x, y, 400 + 98), False, True)
        mv.stop_movement_immediately()
        t0 = ue.GameplayStatics.get_time_seconds(w)
        pts = []
        for _ in range(110):
            await asyncio.sleep(0.05)
            w, pawn = pie()
            p = pawn.get_actor_location()
            pts.append((round(ue.GameplayStatics.get_time_seconds(w) - t0, 3), round(p.x, 1), round(p.y, 1), round(p.z, 1)))
        apex = max(pts, key=lambda q: q[3])
        landed = pts[-1]
        out[name] = dict(apex=apex, end=landed, path=pts)
    json.dump(out, open(OUT % tag, 'w'))
    return {k: dict(apex=v['apex'], end=v['end']) for k, v in out.items()}


def compare(a='before', b='after'):
    A, B = json.load(open(OUT % a)), json.load(open(OUT % b))
    res = {}
    for k in A:
        # compare the paths as curves: for each sample of A, nearest point of B in x (the path is monotonic in x)
        worst = 0.0
        bp = [q for q in B[k]['path']]
        for t, x, y, z in A[k]['path']:
            near = min(bp, key=lambda q: abs(q[1] - x) + abs(q[3] - z) * .01)
            worst = max(worst, abs(near[3] - z) if abs(near[1] - x) < 15 else 0)
        res[k] = dict(apex_a=A[k]['apex'], apex_b=B[k]['apex'], end_a=A[k]['end'], end_b=B[k]['end'], worst_dz=round(worst, 1))
    return res
