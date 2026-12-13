import json, collections
R = json.load(open('C:/Dev/BombingRun/Saved/RedBase/inventory.json'))
def rot(b): return [-b[3], -b[4], b[2], -b[0], -b[1], b[5]]
def cx(r): return (r['bmin'][0] + r['bmax'][0]) / 2
def match(a, b, tol=5): return all(abs(x - y) <= tol for x, y in zip(a, b))
blue = [r for r in R if cx(r) > 0]; red = [r for r in R if cx(r) < 0]
for r in blue: r['pair'] = None
for r in red: r['pair'] = None
for b in blue:
    k = rot(b['bmin'] + b['bmax'])
    for c in red:
        if c['pair'] is None and c['level'] == b['level'] and match(k, c['bmin'] + c['bmax']):
            b['pair'] = c['label']; c['pair'] = b['label']; break
json.dump(R, open('C:/Dev/BombingRun/Saved/RedBase/paired.json', 'w'))
