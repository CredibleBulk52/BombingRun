import json, collections, sys
INV = json.load(open('C:/Dev/BombingRun/Saved/interior_inv.json'))
cls = {a['l']: a['c'] for a in INV['actors']}
SKIP = {'BRRouteTag', 'BRHazardVolume', 'PlayerStart', 'BRGlowBox', 'BRGoal', 'BRJumpPad', 'TextRenderActor', 'PointLight'}
def load(fn):
    d = json.load(open(fn))
    labels = d['labels']
    model = {}
    for k, (down, up) in d['cols'].items():
        x, y = map(int, k.split(','))
        tops = {}; bots = {}
        for z, n, l in down:
            lab = labels[l]
            if cls.get(lab) in SKIP or lab.startswith(('Blue_Route', 'FallZone', 'Blue_Side', 'Blue_GoalRoomPit', 'Red_')): continue
            tops.setdefault(lab, (z, n))
        for z, n, l in up:
            lab = labels[l]
            if cls.get(lab) in SKIP or lab.startswith(('Blue_Route', 'FallZone', 'Blue_Side', 'Blue_GoalRoomPit', 'Red_')): continue
            bots.setdefault(lab, (z, n))
        iv = []
        for lab in set(tops) | set(bots):
            t = tops.get(lab); b = bots.get(lab)
            iv.append((b[0] if b else -9999, t[0] if t else 9999, t[1] if t else 1.0, lab))
        iv.sort()
        model[(x, y)] = iv
    return d['step'], model
