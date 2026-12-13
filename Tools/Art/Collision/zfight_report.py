"""Triage Saved/zfight.json (plain Python): coplanar pairs first, then deep pokes, split ours / Codex's.

    python zfight_report.py [path]
"""
import json
import sys

OURS = {'Transformer Hall', 'Links L4-B', 'Pump Hall', 'Ramp to L0', 'Control Wing / Z3'}
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'C:/Dev/BombingRun/Saved/zfight.json'))
pairs = [p for p in d['pairs'] if not p.get('err')]
errs = [p for p in d['pairs'] if p.get('err')]
print('components', d['n_components'], 'secs', d['secs'], 'flagged', len(pairs), 'errors', len(errs))
seen = set()


def key(p):
    return tuple(sorted((p['a'], p['b'])))


print('\n== COPLANAR (same-facing faces within tolerance) ==')
for p in sorted(pairs, key=lambda p: -p['coplanar']):
    if p['coplanar'] <= 0 or key(p) in seen:
        continue
    seen.add(key(p))
    who = 'ours' if p['area_b'] in OURS else 'CODEX/other:' + p['area_b']
    print('%5.1f%%  %-44s x %-44s %-12s at %s' % (100 * p['coplanar'], p['a'][:44], p['b'][:44], who[:30], p['ex_coplanar']))

print('\n== INSIDE (vertices >3 cm inside the other mesh), >=5% ==')
for p in sorted(pairs, key=lambda p: -p['inside']):
    if p['inside'] < 0.05:
        continue
    print('%5.1f%%  %-44s in %-44s (%s / %s) at %s' % (100 * p['inside'], p['a'][:44], p['b'][:44], p['mesh_a'][:20],
                                                       p['mesh_b'][:20], p['ex_inside']))
for e in errs[:10]:
    print('ERR', e)
