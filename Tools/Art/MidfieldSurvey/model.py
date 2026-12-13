# Loads the midfield collision scan into solid intervals per column (volumes and markers skipped).
import json
SCAN = 'C:/Dev/BombingRun/Saved/midfield_scan50_bf.json'
INVF = 'C:/Dev/BombingRun/Saved/midfield_inv_bf.json'
SKIP = {'BRRouteTag', 'BRHazardVolume', 'PlayerStart', 'BRGlowBox', 'BRGoal', 'BRJumpPad', 'TextRenderActor',
        'PointLight', 'RectLight', 'PostProcessVolume', 'BRBall'}
def inv():
    return json.load(open(INVF))['actors']
def load(fn=SCAN):
    cls = {a['l']: a['c'] for a in inv()}
    d = json.load(open(fn)); labels = d['labels']; model = {}
    for k, (down, up) in d['cols'].items():
        x, y = map(int, k.split(','))
        tops = {}; bots = {}
        for z, n, l in down:
            lab = labels[l]
            if cls.get(lab) in SKIP or lab == 'FallZone': continue
            tops.setdefault(lab, (z, n))
        for z, n, l in up:
            lab = labels[l]
            if cls.get(lab) in SKIP or lab == 'FallZone': continue
            bots.setdefault(lab, (z, n))
        iv = []
        for lab in set(tops) | set(bots):
            t = tops.get(lab); b = bots.get(lab)
            iv.append((b[0] if b else -9999, t[0] if t else 9999, t[1] if t else 1.0, lab))
        iv.sort(); model[(x, y)] = iv
    return d['step'], model
