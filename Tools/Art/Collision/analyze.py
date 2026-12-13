"""Offline analysis of Saved/collision_dump.json (plain Python, no editor).

    python Tools/Art/Collision/analyze.py
Writes Saved/collision_divergence.json and prints a summary per area:
  ghost    visible geometry, larger than the threshold, that nothing collides with (player, ball, shots pass through)
  phantom  collision with no visible geometry (invisible walls, hidden blocks that still collide)
"""
import collections
import json
import sys

DUMP = 'C:/Dev/BombingRun/Saved/collision_dump.json'
OUT = 'C:/Dev/BombingRun/Saved/collision_divergence.json'

# plan boxes (x0, x1, y0, y1, z0) for areas without their own folder; first match wins
AREAS = [
    ('Ramp to L0', (7300, 7800, 2400, 3560, -20)),
    ('Transformer Hall', (5300, 8600, -700, 1950, 360)),
    ('Links L4-B', (5300, 8700, 1950, 3500, 360)),
    ('Pump Hall', (5300, 10400, 3500, 4800, 360)),
    ('Control Wing / Z3', (3800, 8700, -3150, -700, 360)),
]
FOLDERS = {
    'Induction/TransformerHall': 'Transformer Hall', 'Induction/PumpHall': None, 'Induction/ControlWing': 'Control Wing / Z3',
    'Induction/Z3Operations': 'Control Wing / Z3 (Codex Operations art)', 'Induction/CoolantExchange': 'Coolant (Codex)',
    'Induction/CoreZ1': 'Goal chamber (Codex)', 'Induction/Collector': 'Goal chamber (Codex)',
}
OURS = {'Transformer Hall', 'Links L4-B', 'Pump Hall', 'Ramp to L0', 'Control Wing / Z3'}
MIN_DIM = 12      # cm: a ghost must be at least this thick in its smallest axis ...
MIN_SPAN = 40     # ... and this long in its largest


def area(r):
    f = r['folder']
    for k, v in FOLDERS.items():
        if f.startswith(k) and v:
            return v
    b = r['box']
    cx, cy, cz = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
    for name, (x0, x1, y0, y1, z0) in AREAS:
        if x0 <= cx <= x1 and y0 <= cy <= y1 and cz >= z0:
            return name
    if cx >= 8790:
        return 'Goal chamber (Codex)'
    if 4800 <= cx <= 8800 and -3200 <= cy <= 5600 and cz < 360:
        return 'Lower level / foyer (Codex)'
    return 'elsewhere'


def collides(r):
    return r['aco'] and not r['ce'].startswith('NO_COLLISION') and 'Trigger' not in r['prof'] and r['pawn'] == 'BLO'


def main():
    rows = [r for r in json.load(open(DUMP)) if r['lvl'] == 'Lvl_BRInduction_BlueFidelity' and r['box']]
    res = collections.defaultdict(lambda: dict(ghost=[], phantom=[], solid=0))
    for r in rows:
        if r['cls'] not in ('StaticMeshComponent', 'InstancedStaticMeshComponent', 'HierarchicalInstancedStaticMeshComponent',
                            'BoxComponent', 'TextRenderComponent'):
            continue
        b = r['box']
        dims = sorted([b[3] - b[0], b[4] - b[1], b[5] - b[2]])
        a = area(r)
        c = collides(r)
        if r['cls'] == 'TextRenderComponent':
            continue
        entry = dict(label=r['label'], comp=r['comp'], box=b, mesh=r.get('mesh', '').split('/')[-1], prof=r['prof'],
                     simple=r.get('simple'), cx=r.get('complexity'))
        if r['vis'] and not c and dims[0] >= MIN_DIM and dims[2] >= MIN_SPAN:
            res[a]['ghost'].append(entry)
        elif c and (not r['vis'] or r['prof'] == 'InvisibleWall'):
            res[a]['phantom'].append(entry)
        elif c:
            res[a]['solid'] += 1
    json.dump(res, open(OUT, 'w'), indent=1)
    verbose = '-v' in sys.argv
    for a in sorted(res):
        d = res[a]
        print(f"{a:45s} ghost {len(d['ghost']):4d}   phantom {len(d['phantom']):4d}   solid {d['solid']:4d}")
        if verbose and a in OURS:
            for k in ('ghost', 'phantom'):
                for e in d[k]:
                    print('   ', k, e['label'], e['comp'], e['mesh'], e['box'])


if __name__ == '__main__':
    main()
