"""Play-mode checks that the red base plays like the blue one. Each call runs one step on one side and writes
Saved/RedBase/pie_<step>_<side>.json. From execute_python (top-level await works):

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/pie_mirror.py')
    res = await ns['step'](call_tool, 'runs', 'R')     # runs / bays / jumps / balls / discs / pads / spawns / goals
    res = await ns['step'](call_tool, 'stop')

Side 'B' runs the blue-base tests of Tools/Art/Collision (pie_qa.py, pie_tests.py) as written; side 'R' runs the same
tests turned 180 degrees about the arena centre: (x, y, z) -> (-x, -y, z), yaw + 180, velocity (-vx, -vy, vz).
`compare(step)` lines the two result files up and lists the entries that differ.
"""
import asyncio
import json
import math
import os
import runpy

import unreal as ue

COL = 'C:/Dev/BombingRun/Tools/Art/Collision/'
OUT = 'C:/Dev/BombingRun/Saved/RedBase/'
RUN = runpy.run_path(COL + 'pie_run.py')
QA = runpy.run_path(COL + 'pie_qa.py')
PT = runpy.run_path(COL + 'pie_tests.py')


def _p(v):
    return (-v[0], -v[1], v[2])


def _turn_tables():
    """Mirrored copies of the test tables (same keys)."""
    return dict(
        RUNS={k: (_p(s), yaw + 180, t) for k, (s, yaw, t) in QA['RUNS'].items()},
        JUMPS={k: _p(s) for k, s in QA['JUMPS'].items()},
        DISCS={k: (_p(s), _p(v)) for k, (s, v) in QA['DISCS'].items()},
        BAYS={k: (_p(s), yaw + 180, t) for k, (s, yaw, t) in PT['BAYS'].items()},
        BALL_SHOTS=[(k, _p(s), _p(v)) for k, s, v in PT['BALL_SHOTS']],
    )


def _set_side(side):
    t = _turn_tables() if side == 'R' else dict(RUNS=QA['RUNS'], JUMPS=QA['JUMPS'], DISCS=QA['DISCS'],
                                                 BAYS=PT['BAYS'], BALL_SHOTS=PT['BALL_SHOTS'])
    for f, keys in ((QA['runs'], ('RUNS', 'JUMPS', 'DISCS')), (PT['bays'], ('BAYS', 'BALL_SHOTS'))):
        for k in keys:
            f.__globals__[k] = t[k]


def _actors(w, cls_name):
    return [a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name() == cls_name]


def _team_label(a):
    return a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name()


async def pads(side):
    """Stand on each pad of the side; record peak and landing (pad-local frame so blue and red compare directly)."""
    w, pawn, ctrl = PT['pie']()
    out = {}
    sign = 1 if side == 'B' else -1
    for pad in _actors(w, 'BRJumpPad'):
        l = pad.get_actor_location()
        if l.x * sign <= 0:
            continue
        pawn = PT['pie']()[1]
        pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
        pawn.set_actor_location(ue.Vector(l.x, l.y, l.z + 150), False, True)
        peak, path = -1e9, []
        mv = PT['pie']()[1].get_component_by_class(ue.CharacterMovementComponent)
        for i in range(150):
            await asyncio.sleep(0.1)
            p = PT['pie']()[1].get_actor_location()
            peak = max(peak, p.z)
            path.append(p)
            if i > 10 and not mv.is_falling():
                break
        p = path[-1]
        dx, dy = (p.x - l.x) * sign, (p.y - l.y) * sign
        out[pad.get_name()] = dict(pad=[round(l.x), round(l.y), round(l.z)], land_rel=[round(dx), round(dy), round(p.z - l.z)],
                                  peak_rel=round(peak - l.z), landed=not mv.is_falling(), secs=round(len(path) * 0.1, 1))
    return out


def spawns(side):
    """Floor under each team start and whether the standing capsule fits there."""
    w, pawn, ctrl = PT['pie']()
    tag = 'Blue' if side == 'B' else 'Red'
    out = {}
    for s in ue.GameplayStatics.get_all_actors_of_class(w, ue.PlayerStart):
        if str(s.get_editor_property('player_start_tag')) != tag:
            continue
        l = s.get_actor_location()
        f = PT['floor_under'](w, l.x, l.y, l.z)
        hit = ue.SystemLibrary.capsule_trace_single_by_profile(w, ue.Vector(l.x, l.y, l.z + 2), ue.Vector(l.x, l.y, l.z + 3),
                                                              40, 90, 'Pawn', False, [], ue.DrawDebugTrace.NONE, True)
        blocked = bool(hit and hit.to_tuple()[0])
        yaw = s.get_actor_rotation().yaw
        key = '%d,%d,%d' % (round(l.x) * (1 if side == 'B' else -1), round(l.y) * (1 if side == 'B' else -1), round(l.z))
        out[key] = dict(floor=f, capsule_blocked=blocked,
                        yaw=round(((yaw if side == 'B' else yaw - 180) + 540) % 360 - 180))
    return out


async def goals(side):
    """Carry the ball into the side's goal. Only a player whose team differs from the goal's defending team scores."""
    w, pawn, ctrl = PT['pie']()
    goal = next(g for g in _actors(w, 'BRGoal') if (g.get_actor_location().x > 0) == (side == 'B'))
    gs = ue.GameplayStatics.get_game_state(w)
    team = ctrl.get_editor_property('player_state').get_editor_property('team_index')
    before = list(gs.get_editor_property('team_scores'))
    ball = next(a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name().startswith('BRBall'))
    g = goal.get_actor_location()
    # stand a few metres in front of the goal (towards the arena centre), take the ball, walk in
    s = -1 if g.x > 0 else 1
    start = ue.Vector(g.x + s * 500, g.y, g.z)
    pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
    pawn.set_actor_location(start, False, True)
    await asyncio.sleep(0.3)
    ball.set_actor_location(pawn.get_actor_location(), False, True)
    await asyncio.sleep(0.5)
    bl, pl = ball.get_actor_location(), pawn.get_actor_location()
    carried = round(math.dist((bl.x, bl.y, bl.z), (pl.x, pl.y, pl.z)))
    pawn.set_actor_location(ue.Vector(g.x, g.y, g.z), True, True)
    pawn.set_actor_location(ue.Vector(g.x, g.y, g.z), False, True)
    await asyncio.sleep(0.6)
    after = list(gs.get_editor_property('team_scores'))
    return dict(goal=goal.get_name(), defending=goal.get_editor_property('defending_team'), player_team=team,
                before=before, after=after, scored=after != before, ball_to_pawn_cm=carried)


async def step(call_tool, name, side='B'):
    if name == 'stop':
        return await RUN['step'](call_tool, 'stop')
    await RUN['start']()
    _set_side(side)
    if name == 'runs':
        res = await QA['runs'](call_tool)
    elif name == 'jumps':
        res = await QA['jumps'](call_tool)
    elif name == 'discs':
        res = await QA['discs']()
    elif name == 'bays':
        res = await PT['bays'](call_tool)
    elif name == 'balls':
        res = await PT['balls']()
    elif name == 'pads':
        res = await pads(side)
    elif name == 'spawns':
        res = spawns(side)
    elif name == 'goals':
        res = await goals(side)
    else:
        raise ValueError(name)
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(OUT + 'pie_%s_%s.json' % (name, side), 'w'), indent=1)
    return res


def _num_diff(a, b, tol):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) > tol
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return any(_num_diff(x, y, tol) for x, y in zip(a, b))
    return a != b


MIRRORED_POINTS = ('end', 'end_in', 'end_out', 'rest')


def compare(name, tol=25):
    """Entries whose blue and red results differ by more than tol (cm), with end points turned back to blue frame."""
    b = json.load(open(OUT + 'pie_%s_B.json' % name))
    r = json.load(open(OUT + 'pie_%s_R.json' % name))
    if name == 'pads':
        b = {tuple(v['land_rel']) and k: v for k, v in b.items()}
        bl = sorted(b.values(), key=lambda v: v['pad'][0])
        rl = sorted(r.values(), key=lambda v: -v['pad'][0])
        return [(x, y) for x, y in zip(bl, rl)
                if _num_diff(x['land_rel'], y['land_rel'], tol) or _num_diff(x['peak_rel'], y['peak_rel'], tol)]
    if name == 'goals':
        return dict(blue=b, red=r)
    diffs = {}
    for k in sorted(set(b) | set(r)):
        x, y = b.get(k), r.get(k)
        if x is None or y is None:
            diffs[k] = (x, y)
            continue
        y2 = dict(y)
        for p in MIRRORED_POINTS:
            if p in y2 and isinstance(y2[p], list):
                y2[p] = [-y2[p][0], -y2[p][1]] + y2[p][2:]
        bad = [f for f in x if f not in ('floor_below',) and _num_diff(x[f], y2.get(f), tol)]
        if bad:
            diffs[k] = dict(fields=bad, blue=x, red=y)
    return diffs
