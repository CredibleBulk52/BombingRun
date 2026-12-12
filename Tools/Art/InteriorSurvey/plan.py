# Presentation floor plans from the 25 cm collision scan.
# Usage: python plan.py KEY   (KEY in PLANS) -> writes plans/KEY.svg in the survey folder
import sys, json, math
from model import load

OUTDIR = 'C:/Dev/BombingRun/Docs/Induction/InteriorSurvey/plans/'
X0, X1, Y0, Y1 = 4800, 12800, -5700, 5000
S = 0.14
ML, MT, MR, MB = 70, 110, 360, 70
W = int((X1 - X0) * S + ML + MR); H = int((Y1 - Y0) * S + MT + MB)

def P(x, y):
    return ((x - X0) * S + ML, (Y1 - y) * S + MT)

# elevation bands for walkable surfaces: (lo, hi, colour, label)
BANDS = [(-2000, -900, '#e8b9ad', 'Pit floor -13 m (kill volume)'),
         (-900, -350, '#9fb2c8', 'Goal chamber / crawl floor -5 m'),
         (-350, -100, '#b8c6d6', 'Crawl landing -2 m'),
         (-100, 200, '#d5dbe2', 'Lower level 0 m'),
         (200, 600, '#efe4c8', 'Main level +4 m'),
         (600, 1500, '#e6c98f', 'Service level +9 m'),
         (1500, 2500, '#f4efe6', 'Roof +20 m')]
WALL = '#2e3238'; LOW = '#8a6d3b'; NONE = '#ffffff'

PLANS = {
 'P-B_basement_-5m': dict(title='Plan B  Basement: crawlway and goal chamber floor (cut at -1.5 m)', cut=-150),
 'P-0_lower_0m':     dict(title='Plan 0  Lower level 0 m (cut at +1.2 m)', cut=120),
 'P-4_main_+4m':     dict(title='Plan 4  Main level +4 m (cut at +5.2 m)', cut=520),
 'P-R_roof_+20m':    dict(title='Plan R  Roof +20 m and service level +9 m (cut at +21.2 m)', cut=2120),
}

def band(z):
    for lo, hi, c, l in BANDS:
        if lo <= z < hi: return c
    return '#ccc'

def classify(iv, cut):
    for b, t, n, l in iv:
        if b <= cut <= t: return ('wall', None, None)
    fl = [(t, n) for b, t, n, l in iv if t < cut and n >= 0.7]
    if not fl: return ('none', None, None)
    t, n = max(fl)
    above = min([b for b, tt, nn, ll in iv if b > t - 1] + [99999])
    if above - t < 190: return ('low', t, n)
    return ('floor', t, n)

def render(key):
    cfg = PLANS[key]; cut = cfg['cut']
    step, M = load('C:/Dev/BombingRun/Saved/interior_scan25.json')
    xs = sorted({x for x, y in M if X0 <= x < X1}); ys = sorted({y for x, y in M if Y0 <= y < Y1})
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif">' % (W, H, W, H),
           '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#3b6aa8" stroke-width="1.6"/></pattern>'
           '<pattern id="haz" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#c0392b" stroke-width="2"/></pattern>'
           '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#fbfaf7"/>']
    slopes = []; haz = []
    cs = step * S
    for x in xs:
        run = None
        for y in ys:
            k, t, n = classify(M.get((x, y), []), cut)
            if k == 'wall': c = WALL
            elif k == 'none': c = NONE
            elif k == 'low': c = LOW
            else:
                c = band(t)
                if n < 0.985: slopes.append((x, y))
                if t < -900: haz.append((x, y))
            if run and run[0] == c and run[2] == y - step: run[2] = y
            else:
                if run: out.append(rect(x, run, cs))
                run = [c, y, y]
        out.append(rect(x, run, cs))
    # overlays: stairs hatch and hazard hatch
    for (x, y) in slopes:
        px, py = P(x, y + step); out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="url(#hatch)"/>' % (px, py, cs + .2, cs + .2))
    for (x, y) in haz:
        px, py = P(x, y + step); out.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="url(#haz)" opacity=".55"/>' % (px, py, cs + .2, cs + .2))
    # grid 10 m
    for gx in range(5000, 12801, 1000):
        a, _ = P(gx, 0); out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c44" stroke-width=".4" opacity=".35"/><text x="%.1f" y="%d" font-size="10" fill="#a33" text-anchor="middle">%d m</text>' % (a, MT, a, H - MB, a, MT - 4, gx // 100))
    for gy in range(-5000, 5001, 1000):
        _, b = P(0, gy); out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#c44" stroke-width=".4" opacity=".35"/><text x="%d" y="%.1f" font-size="10" fill="#a33" text-anchor="end">%d</text>' % (ML, b, W - MR, b, ML - 4, b + 3, gy // 100))
    import annotate
    out += annotate.overlay(key, P, S)
    out += annotate.frame(key, cfg['title'], W, H, ML, MT, MR, MB, S, BANDS, WALL, LOW)
    out.append('</svg>')
    fn = OUTDIR + key + '.svg'
    open(fn, 'w', encoding='utf-8').write('\n'.join(out))
    print(fn, W, H)

def rect(x, run, cs):
    c, ya, yb = run
    if c == NONE: return ''
    px, py = P(x, yb + 25)
    return '<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="%s"/>' % (px, py, cs + .7, (yb - ya + 25) * S + .5, c)

if __name__ == '__main__':
    for k in (sys.argv[1:] or PLANS): render(k)
