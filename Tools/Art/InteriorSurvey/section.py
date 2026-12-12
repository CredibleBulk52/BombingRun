# Sections cut through the 25 cm collision scan.
import sys
from model import load
OUT = 'C:/Dev/BombingRun/Docs/Induction/InteriorSurvey/sections/'
Z0, Z1 = -1500, 2400
S = 0.14
BANDS = [(-2000, -900, '#d9534f'), (-900, -350, '#5b7fa6'), (-350, -100, '#7d97b5'), (-100, 200, '#8c9aa8'),
         (200, 600, '#c9a227'), (600, 1500, '#b9770e'), (1500, 2500, '#8d6e63')]

SECTIONS = {
 'S-A_y0_D1_foyer_spine_goal': dict(axis='x', at=0, lo=4800, hi=12800, title='Section A-A at y = 0: centre door D1, foyer, spine, goal chamber, receiver',
    labels=[(5450, 50, 'L0-A'), (6400, 50, 'L0-B foyer'), (7525, 50, 'L0-C'), (9000, 450, 'GC-E west gallery'), (10000, -1250, 'GC-B pit (kill below -10 m)'),
            (11250, 450, 'GC-D deck'), (12100, 450, 'GC-E'), (8800, 2050, 'R roof +20 (8 m thick slab 12-20 m)'), (11150, 1350, 'roof opening'), (11200, 650, 'goal ring')]),
 'S-B_y-17_hatch_upper_crawl': dict(axis='x', at=-1700, lo=4800, hi=12800, title='Section B-B at y = -17 m: service hatch, upper hall and entry, crawl stairs, goal chamber',
    labels=[(5600, 950, 'L9 landing +9'), (6500, 700, 'L9 stair'), (6000, 450, 'L4-D'), (7700, 450, 'L4-E upper entry'), (8250, -180, 'B-A crawl'), (8750, -460, 'B-B'),
            (9000, 450, 'GC-E'), (10200, -460, 'GC-A floor -5'), (11300, 450, 'GC-D')]),
 'S-C_y40_side_corridor': dict(axis='x', at=4000, lo=4800, hi=12800, title='Section C-C at y = 40 m: side door D3 and side corridor',
    labels=[(5450, 450, 'D3'), (7600, 450, 'L4-C side corridor, 50 m'), (8800, 2050, 'roof')]),
 'S-D_x105_goal_chamber': dict(axis='y', at=10500, lo=-5700, hi=5000, title='Section D-D at x = 105 m: goal chamber across both stairs (looking toward +X)',
    labels=[(-2350, 0, 'GC-C stair S'), (2350, 0, 'GC-C stair N'), (-2900, -460, 'GC-A'), (2900, -460, 'GC-A'), (0, -1250, 'GC-B pit'), (-3000, 450, 'GC-E'), (3100, 450, 'GC-E'), (0, 1950, 'roof opening')]),
 'S-E_x755_spine_shaft_stair': dict(axis='y', at=7550, lo=-5700, hi=5000, title='Section E-E at x = 75.5 m: yard, pad shaft, lower spine, north stair, side corridor (looking toward +X)',
    labels=[(-4500, 450, 'EXT yard'), (-2600, 450, 'L4-F pad shaft'), (-1600, 450, 'L4-E'), (0, 50, 'L0-C spine 0 m (65 m long, 3 m clear)'), (1500, 450, 'L4-A mid hall'),
            (3000, 200, 'L0-D stair'), (4000, 450, 'L4-C')]),
}

def band(z):
    for lo, hi, c in BANDS:
        if lo <= z < hi: return c
    return '#888'

def render(key, M, step):
    c = SECTIONS[key]
    lo, hi = c['lo'], c['hi']
    ML, MT, MR, MB = 70, 90, 30, 60
    W = int((hi - lo) * S + ML + MR); H = int((Z1 - Z0) * S + MT + MB)
    def P(u, z): return ((u - lo) * S + ML, (Z1 - z) * S + MT)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif"><rect width="100%%" height="100%%" fill="#fbfaf7"/>' % (W, H, W, H)]
    o.append('<text x="%d" y="30" font-size="18" font-weight="700">%s</text>' % (ML, c['title']))
    o.append('<text x="%d" y="52" font-size="11" fill="#555">Solid collision in charcoal, walkable tops coloured by level (red pit -13, blue -5/-2, grey 0, gold +4, amber +9, brown +20). True scale, 10 m grid. Figure = 1.8 m player.</text>' % ML)
    for zl, lab in [(-1300, '-13'), (-500, '-5'), (-200, '-2'), (0, '0'), (400, '+4'), (900, '+9'), (1200, '+12'), (2000, '+20')]:
        x0, y = P(lo, zl); x1, _ = P(hi, zl)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#3a7" stroke-width=".6" stroke-dasharray="4 4" opacity=".6"/><text x="%d" y="%.1f" font-size="10.5" fill="#286" text-anchor="end">%s m</text>' % (x0, y, x1, y, ML - 6, y + 4, lab))
    us = [u for u in range(lo, hi, step)]
    for u in us:
        key2 = (u, c['at']) if c['axis'] == 'x' else (c['at'], u)
        # snap 'at' to grid
        iv = M.get(key2)
        if iv is None:
            a = c['at'] - (c['at'] % step)
            iv = M.get((u, a) if c['axis'] == 'x' else (a, u), [])
        for b, t, n, l in iv:
            bb, tt = max(b, Z0), min(t, Z1)
            if tt <= Z0 or bb >= Z1: continue
            if c['axis'] == 'y':
                px, py = P(hi - (u - lo) - step, tt)  # looking toward +X: +Y on the left
            else:
                px, py = P(u, tt)
            o.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="#33373e"/>' % (px, py, step * S + .5, (tt - bb) * S + .3))
            buried = any(b2 <= t + 10 < t2 for b2, t2, n2, l2 in iv if l2 != l)
            if n >= .7 and t < Z1 and not buried:
                o.append('<rect x="%.1f" y="%.1f" width="%.2f" height="3" fill="%s"/>' % (px, py - 1, step * S + .5, band(t)))
    for g in range((lo // 1000) * 1000, hi + 1, 1000):
        if g < lo: continue
        gu = g if c['axis'] == 'x' else hi - (g - lo)
        x, _ = P(gu, 0)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c44" stroke-width=".4" opacity=".3"/><text x="%.1f" y="%d" font-size="10" fill="#a33" text-anchor="middle">%d m</text>' % (x, MT, x, H - MB, x, H - MB + 14, g // 100))
    for u, z, lab in c['labels']:
        uu = u if c['axis'] == 'x' else hi - (u - lo)
        x, y = P(uu, z)
        o.append('<text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#0a3d91" text-anchor="middle" stroke="#fbfaf7" stroke-width="3" paint-order="stroke">%s</text>' % (x, y - 6, lab))
    # player figure for scale near the left
    fx, fy = P(lo + 300 if c['axis'] == 'x' else hi - 300, 0)
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e67e22"/>' % (fx, fy - 180 * S, 60 * S, 180 * S))
    side = 'left: -X (arena centre)   right: +X (goal end)' if c['axis'] == 'x' else 'left: +Y (north)   right: -Y (south)'
    o.append('<text x="%d" y="%d" font-size="11" fill="#555">%s</text>' % (ML, H - 18, side))
    o.append('</svg>')
    fn = OUT + key + '.svg'
    open(fn, 'w', encoding='utf-8').write('\n'.join(o))
    print(fn, W, H)

if __name__ == '__main__':
    step, M = load('C:/Dev/BombingRun/Saved/interior_scan25.json')
    for k in (sys.argv[1:] or SECTIONS): render(k, M, step)
