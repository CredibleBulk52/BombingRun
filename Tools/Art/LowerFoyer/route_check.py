"""Compare the L0 approaches and clearances with the saved pre-construction layout.
Run via runpy in Unreal with BlueFidelity or the Coolant Exchange study open.
"""
import json
from pathlib import Path

import unreal as ue

root = Path(__file__).resolve().parents[3]
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() in ('Lvl_BRInduction_BlueFidelity', 'Lvl_BRInduction_CoolantExchange',
                            'Lvl_BRInduction_CXRecovery','Lvl_BRInduction_CollisionFit')
baseline = json.loads((root / 'Docs/Induction/LowerFoyer/baseline.json').read_text())


def cast(start, end, capsule=False):
    args = [world, ue.Vector(*start), ue.Vector(*end)]
    if capsule:
        args.extend([34., 96.])
    method = (ue.SystemLibrary.capsule_trace_single_by_profile if capsule
              else ue.SystemLibrary.line_trace_single_by_profile)
    hit = method(*args, 'Pawn', False, [], ue.DrawDebugTrace.NONE, True)
    if hit and hit.to_tuple()[0]:
        h = hit.to_tuple()
        return [h[9].get_actor_label(), [round(q, 1) for q in h[5].to_tuple()]]


def traverse(points):
    blocks, gaps, count = [], [], 0
    for a, b in zip(points, points[1:]):
        hit = cast((*a, 99), (*b, 99), True)
        if hit:
            blocks.append(hit)
        steps = max(1, int(max(abs(a[0]-b[0]), abs(a[1]-b[1])) / 25))
        for i in range(steps + 1):
            xy = [q + (r-q)*i/steps for q, r in zip(a, b)]
            floor = cast((*xy, 90), (*xy, -250))
            if not floor or abs(floor[1][2]) > 5:
                gaps.append([xy, floor])
            count += 1
    return [blocks, gaps[:2], count]


paths = baseline['paths']
tests = {key: traverse(pts) for key, pts in paths.items()}
tops = {f'{x},{y}': cast((x,y,99), (x,y,1400), True)
        for x,y in [(5500,0), (6100,0), (6450,320), (7000,0), (7250,0), (7550,0), (7550,1500), (7550,-1900)]}
rays = [cast((7550,y,120), (x,y,120)) for y in [700,-700,2100,-2400] for x in [6800,9000]]
drops = [cast((x,y,120), (x,y,-700)) for x,y in [(7810,-2850), (7880,-2100), (7540,2600), (7540,3000), (7540,3480)]]
res = dict(tests=tests, paths=paths, tops=tops, rays=rays, drops=drops)
(root / 'Saved/LowerFoyer_routes.json').write_text(json.dumps(res, indent=2))
assert res == baseline, [k for k in baseline if res.get(k) != baseline[k]]
assert all(not blocks and not gaps for blocks, gaps, _ in tests.values())
