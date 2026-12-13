"""Compare Play-mode QA results with an earlier run: python Tools/Art/Collision/pie_compare.py <step> [before_dir]
Prints each row whose numbers moved by more than the tolerance (distances 30 cm, heights 15 cm)."""
import json
import sys

step = sys.argv[1]
before = sys.argv[2] if len(sys.argv) > 2 else 'C:/Dev/BombingRun/Saved/pie_before_codex'
A = json.load(open('%s/pie_qa_%s.json' % (before, step)))
B = json.load(open('C:/Dev/BombingRun/Saved/pie_qa_%s.json' % step))


def nums(v, p=''):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from nums(x, p + '.' + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from nums(x, p + '[%d]' % i)
    elif isinstance(v, (int, float)) and not isinstance(v, bool):
        yield p, v
    else:
        yield p, v


moved = 0
for k in sorted(set(A) | set(B)):
    if k not in A or k not in B:
        print('ONLY IN', 'after' if k in B else 'before', k, B.get(k, A.get(k)))
        moved += 1
        continue
    a, b = dict(nums(A[k])), dict(nums(B[k]))
    diffs = []
    for p in sorted(set(a) | set(b)):
        x, y = a.get(p), b.get(p)
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            tol = 15 if any(t in p for t in ('peak', 'end_z', 'above', 'floor')) else 30
            if abs(x - y) > tol:
                diffs.append('%s %s -> %s' % (p, x, y))
        elif x != y:
            diffs.append('%s %s -> %s' % (p, x, y))
    if diffs:
        moved += 1
        print(k, '; '.join(diffs))
print('%s: %d of %d rows changed' % (step, moved, len(set(A) | set(B))))
