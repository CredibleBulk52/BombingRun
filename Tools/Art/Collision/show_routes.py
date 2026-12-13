"""Print a routes/jumps json written by the collision checks (plain Python)."""
import json
import sys

d = json.load(open(sys.argv[1]))
for k, v in d.items():
    if isinstance(v, str):
        print(k, v)
        continue
    print('==', k, 'clear', sum(1 for c, b in v['routes'].values() if c), '/', len(v['routes']))
    for r, (c, b) in v['routes'].items():
        if not c:
            print('  BLOCKED', r, b)
    for j, x in (v['jumps'] or {}).items():
        print('  jump', j, x)
    if v.get('ramp'):
        print('  ramp', v['ramp'], v.get('rj'))
