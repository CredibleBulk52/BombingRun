# Midfield plan and sections from the 50 cm collision scan (read-only; nothing in the level changes).
# Usage: python plan.py   -> writes Docs/Induction/MidfieldSurvey/plans/*.svg
import sys, os
from model import load

OUT = 'C:/Dev/BombingRun/Docs/Induction/MidfieldSurvey/'
X0, X1, Y0, Y1 = -5800, 5800, -5200, 5200
S = 0.11  # px per cm
ML, MT, MR, MB = 70, 120, 400, 90
W = int((X1 - X0) * S + ML + MR); H = int((Y1 - Y0) * S + MT + MB)

BANDS = [(-2000, -500, '#e8b9ad', 'Side pit floor -13 m (kill below -6 m)'),
         (-500, 150, '#d5dbe2', 'Court 0 m'),
         (150, 350, '#c9d8b8', 'Ball platform +2.5 m'),
         (350, 470, '#efe4c8', 'Catwalks and gate decks +4 m'),
         (470, 700, '#d9c7a8', 'Cover tops +5 m (valve chests)'),
         (700, 1100, '#e6c98f', 'Relay decks +9 m')]
WALL = '#2e3238'

def P(x, y):  # blue (+X) on the right, +Y up
    return ((x - X0) * S + ML, (Y1 - y) * S + MT)

def band(z):
    for lo, hi, c, l in BANDS:
        if lo <= z < hi: return c
    return '#ccc'

def classify(iv):
    fl = [(t, n) for b, t, n, l in iv if t <= 1100 and n >= 0.7]
    if not fl: return None, None, None
    t, n = max(fl)
    if any(b <= t + 150 and tt > t + 150 for b, tt, nn, l in iv): return 'wall', t, n
    return 'floor', t, n

def line(a, b, col='#333', w=1.2, dash=None, mk=False):
    (x1, y1), (x2, y2) = P(*a), P(*b)
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    m = ' marker-start="url(#ar)" marker-end="url(#ar)"' if mk else ''
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"%s%s/>' % (x1, y1, x2, y2, col, w, d, m)

def text(p, s, size=11, col='#222', anchor='middle', bold=False, bg=False):
    x, y = P(*p)
    wt = ' font-weight="600"' if bold else ''
    t = '<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, size, col, anchor, wt, s)
    if bg:
        wpx = len(s) * size * 0.55 + 6
        ox = {'middle': wpx / 2, 'start': 3, 'end': wpx - 3}[anchor]
        t = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" opacity=".85" rx="2"/>' % (x - ox, y - size, wpx, size + 4) + t
    return t

def dim(a, b, label, off=(0, 0), col='#1d4f91'):
    out = [line(a, b, col, 1.1, mk=True)]
    mx, my = (a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1]
    out.append(text((mx, my), label, 11, col, bold=True, bg=True))
    return out

# (label position, text) callouts
LABELS = [((0, 1150), 'Ball platform: round drum 17.5 m across, top 2.5 m'), ((0, 250), 'Ball spawns 3.3 m'),
          ((1510, 1500), 'Valve chest 4.4 x 5.8, 5 m'), ((-1510, -1500), 'Valve chest'),
          ((1550, -1650), 'Blue relay deck +9 m, 21 x 8'), ((-1550, 1950), 'Red relay deck +9 m'),
          ((-50, -2150), 'Relay ramp 25 deg, 19.5 m run'), ((50, 2150), 'Relay ramp'),
          ((0, 4000), 'North pit: 5 stepping stones (5 x 5 m, top 0 m)'), ((0, -4000), 'South pit: 5 stepping stones'),
          ((0, 4950), 'Side catwalk +4 m, 2 m wide, rail 5.1 m'), ((0, -4950), 'Side catwalk +4 m'),
          ((4400, 1300), 'Blue gate deck +4'), ((-4400, -1300), 'Red gate deck +4'),
          ((5250, 2500), 'BLUE gate face x 52.6'), ((-5250, -2500), 'RED gate face x -52.6')]

FINDINGS = [((2050, -2500), '1', '1 m slot through the relay deck (x 20 to 21 m)'),
            ((-2050, 2500), '1', ''),
            ((-5000, 4700), '2', 'North catwalk rail is 99 m (stops 7 m short at x 46)')]

def plan():
    step, M = load()
    xs = sorted({x for x, y in M}); ys = sorted({y for x, y in M})
    cs = step * S
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif">' % (W, H, W, H),
           '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#3b6aa8" stroke-width="1.4"/></pattern>'
           '<pattern id="haz" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#c0392b" stroke-width="2"/></pattern>'
           '<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#fbfaf7"/>']
    slopes, haz = [], []
    for x in xs:
        for y in ys:
            k, t, n = classify(M.get((x, y), []))
            if k is None: continue
            c = WALL if k == 'wall' else band(t)
            px, py = P(x, y + step)
            out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="%s"/>' % (px, py, cs + .3, cs + .3, c))
            if k == 'floor' and n < 0.985: slopes.append((x, y))
            if k == 'floor' and t < -500: haz.append((x, y))
    for (x, y) in slopes:
        px, py = P(x, y + step); out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="url(#hatch)"/>' % (px, py, cs + .3, cs + .3))
    for (x, y) in haz:
        px, py = P(x, y + step); out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="url(#haz)" opacity=".5"/>' % (px, py, cs + .3, cs + .3))
    for gx in range(-5000, 5001, 1000):
        a, _ = P(gx, 0); out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c44" stroke-width=".4" opacity=".35"/><text x="%.1f" y="%d" font-size="10" fill="#a33" text-anchor="middle">%d m</text>' % (a, MT, a, H - MB, a, MT - 4, gx // 100))
    for gy in range(-5000, 5001, 1000):
        _, b = P(0, gy); out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#c44" stroke-width=".4" opacity=".35"/><text x="%d" y="%.1f" font-size="10" fill="#a33" text-anchor="end">%d</text>' % (ML, b, W - MR, b, ML - 4, b + 3, gy // 100))
    # dimensions
    out += dim((-5260, 300), (5260, 300), '105.2 m gate face to gate face', (2600, 0))
    out += dim((-2800, -3500), (-2800, 3500), '70 m court', (0, 0))
    out += dim((-875, -1100), (875, -1100), '17.5 m', (0, -180))
    out += dim((875, 0), (5260, 0), '43.9 m platform edge to blue gate', (0, -250))
    out += dim((3300, 3500), (3300, 4500), '10 m pit', (0, 0))
    out += dim((500, -2900), (2600, -2900), '21 m deck', (0, -200))
    out += dim((1600, 4000), (3050, 4000), '11 m gap', (0, 120))
    for p, s in LABELS:
        out.append(text(p, s, 11, '#222', bg=True))
    for p, n, s in FINDINGS:
        x, y = P(*p)
        out.append('<circle cx="%.1f" cy="%.1f" r="9" fill="#c0392b"/><text x="%.1f" y="%.1f" font-size="11" fill="#fff" text-anchor="middle" font-weight="700">%s</text>' % (x, y, x, y + 4, n))
    # title and legend
    out.append('<text x="%d" y="40" font-size="22" font-weight="600" fill="#222">Midfield plan: top walking surfaces up to +11 m</text>' % ML)
    out.append('<text x="%d" y="64" font-size="12" fill="#555">From a 50 cm collision scan of the open map. Blue base (+X) on the right, +Y up. Grid 10 m in world metres. Dark = solid more than 1.5 m above the surface beside it.</text>' % ML)
    out.append('<text x="%d" y="82" font-size="12" fill="#555">Blue hatching = ramps. Red hatching = side pit kill zone. Gantries and towers above +11 m are left off.</text>' % ML)
    lx = W - MR + 20; ly = MT
    out.append('<text x="%d" y="%d" font-size="14" font-weight="600">Surface height</text>' % (lx, ly)); ly += 12
    for lo, hi, c, l in BANDS:
        out.append('<rect x="%d" y="%d" width="22" height="14" fill="%s" stroke="#999" stroke-width=".5"/><text x="%d" y="%d" font-size="12">%s</text>' % (lx, ly, c, lx + 30, ly + 11, l)); ly += 22
    out.append('<rect x="%d" y="%d" width="22" height="14" fill="%s"/><text x="%d" y="%d" font-size="12">Walls, piers, cover sides</text>' % (lx, ly, WALL, lx + 30, ly + 11)); ly += 22
    out.append('<rect x="%d" y="%d" width="22" height="14" fill="url(#hatch)" stroke="#999" stroke-width=".5"/><text x="%d" y="%d" font-size="12">Ramp</text>' % (lx, ly, lx + 30, ly + 11)); ly += 36
    out.append('<text x="%d" y="%d" font-size="14" font-weight="600">Jumps (LowGravity 0.35x, QuadJump)</text>' % (lx, ly)); ly += 20
    for s in ['1 jump: feet rise 2.6 m, 2.4 s, about 16 m at run speed',
              '2 jumps: 5.1 m   3 jumps: 7.7 m   4 jumps: 10.3 m',
              'Court to catwalk or gate deck (+4): 2 jumps',
              'Court to cover top (+5): 2 jumps',
              'Court to relay deck (+9): all 4 jumps',
              'Platform (+2.5) to relay deck: 3 jumps',
              'Cover top (+5) to relay deck: 2 jumps',
              'Pit: 11 to 12 m between stones; one jump',
              'Court edge to first stone: 2.5 m']:
        out.append('<text x="%d" y="%d" font-size="12">%s</text>' % (lx, ly, s)); ly += 18
    ly += 18
    out.append('<text x="%d" y="%d" font-size="14" font-weight="600" fill="#c0392b">Findings</text>' % (lx, ly)); ly += 20
    for s in ['1  A 1 m slot crosses both relay decks', '    at x 20 to 21 m. A player (0.68 m)', '    can drop through it. Check the deck art.',
              '2  The north catwalk rail is 99 m, the', '    south one 106 m.']:
        out.append('<text x="%d" y="%d" font-size="12">%s</text>' % (lx, ly, s)); ly += 17
    out.append('</svg>')
    os.makedirs(OUT + 'plans', exist_ok=True)
    fn = OUT + 'plans/M-0_midfield_plan.svg'
    open(fn, 'w', encoding='utf-8').write('\n'.join(out)); print(fn, W, H)

# ---- sections: long section along y (cut line), cross section along x
def section(name, title, axis, at, lo, hi):
    step, M = load()
    SZ = 0.11; ZL, ZH = -1500, 3000
    w = int((hi - lo) * SZ + 300); h = int((ZH - ZL) * SZ + 140)
    def Q(u, z): return ((u - lo) * SZ + 60, (ZH - z) * SZ + 80)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif">' % (w, h, w, h),
           '<rect width="100%" height="100%" fill="#fbfaf7"/>']
    us = range(lo, hi + 1, step)
    for u in us:
        key = (u, at) if axis == 'x' else (at, u)
        for b, t, n, l in M.get(key, []):
            b = max(b, ZL); t = min(t, ZH)
            if t <= b: continue
            x1, y1 = Q(u, t); _, y2 = Q(u, b)
            out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="#5b6470"/>' % (x1, y1, step * SZ + .3, y2 - y1))
    # kill line and levels
    for z, c, s in [(-600, '#c0392b', 'pit kill -6 m'), (0, '#888', '0 m'), (400, '#888', '+4'), (900, '#888', '+9'), (1030, '#1d4f91', '4 jumps from 0 m: feet 10.3 m')]:
        x1, y = Q(lo, z); x2, _ = Q(hi, z)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width=".8" stroke-dasharray="5 4"/><text x="%.1f" y="%.1f" font-size="11" fill="%s">%s</text>' % (x1, y, x2, y, c, x2 + 4, y + 4, c, s))
    for g in range((lo // 1000) * 1000, hi + 1, 1000):
        x, y = Q(g, ZL)
        out.append('<text x="%.1f" y="%.1f" font-size="10" fill="#a33" text-anchor="middle">%d m</text>' % (x, y + 14, g // 100))
    out.append('<text x="60" y="34" font-size="18" font-weight="600">%s</text>' % title)
    out.append('<text x="60" y="56" font-size="12" fill="#555">Collision only, true scale. Horizontal and vertical scale are the same.</text>')
    out.append('</svg>')
    fn = OUT + 'sections/%s.svg' % name
    os.makedirs(OUT + 'sections', exist_ok=True)
    open(fn, 'w', encoding='utf-8').write('\n'.join(out)); print(fn, w, h)

if __name__ == '__main__':
    plan()
    section('MS-A_y-25_blue_relay_line', 'Section A at y = -25 m: relay ramp and blue relay deck (red base left, blue right)', 'x', -2500, -5800, 5800)
    section('MS-B_x0_centre_cross', 'Section B at x = 0: pits, catwalks and ball platform (south left, north right)', 'y', 0, -5200, 5200)
    section('MS-C_x15_chest_cross', 'Section C at x = 15 m: valve chest and blue relay ramp', 'y', 1500, -5200, 5200)
