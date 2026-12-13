"""Offline: pair blue-side actors with their 180-degree counterparts on the red side, by folder."""
import json, collections, sys
R = json.load(open('C:/Dev/BombingRun/Saved/RedBase/inventory.json'))
def rot(b): return [-b[3], -b[4], b[2], -b[0], -b[1], b[5]]
def cx(r): return (r['bmin'][0] + r['bmax'][0]) / 2
TOL = int(sys.argv[1]) if len(sys.argv) > 1 else 5
red = [r for r in R if cx(r) < 0]
idx = collections.defaultdict(list)
for r in red:
    idx[(round(r['bmin'][0] / 500), round(r['bmin'][1] / 500))].append(r)
stats = collections.defaultdict(lambda: [0, 0])
for r in R:
    if cx(r) <= 0: continue
    k = rot(r['bmin'] + r['bmax'])
    found = False
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for c in idx[(round(k[0] / 500) + dx, round(k[1] / 500) + dy)]:
                if all(abs(a - b) <= TOL for a, b in zip(k, c['bmin'] + c['bmax'])):
                    found = True
    stats[(r['level'][-6:], r['folder'])][0 if found else 1] += 1
for k, v in sorted(stats.items()):
    print(k, 'paired', v[0], 'unpaired', v[1])
