"""Plan drawings for the Z3 control wing proposal (desktop Python, no editor).

    python proposal_plan.py
Reads the survey's 25 cm collision scan (Saved/interior_scan25.json, valid for Z3: nothing there has changed since)
and the block bounds listed below, and writes existing and proposed plans to Docs/Induction/ControlWing/proposal/.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'InteriorSurvey'))
from model import load

OUT = 'C:/Dev/BombingRun/Docs/Induction/ControlWing/proposal/'
X0, X1, Y0, Y1 = 3600, 9000, -3400, -350
S = 0.22
ML, MT, MR, MB = 60, 92, 380, 60
W = int((X1 - X0) * S + ML + MR)
H = int((Y1 - Y0) * S + MT + MB)


def P(x, y):
    return ((x - X0) * S + ML, (Y1 - y) * S + MT)


def R(x0, x1, y0, y1, **kw):
    a, b = P(x0, y1)
    st = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (a, b, (x1 - x0) * S, (y1 - y0) * S, st)


def T(x, y, s, size=11, **kw):
    a, b = P(x, y)
    st = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
    return '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (a, b, size, st, s)


WALL, FLOOR, LOW, SKY, SLOPE = '#2e3238', '#efe4c8', '#c9a86a', '#dfe9f3', '#b9c9de'
# colliding blocks at the +4 m cut west of the scan (x < 4900), from the survey inventory
WEST_SOLIDS = [(4200, 5200, -1700, -1400), (3800, 5300, -1000, -600), (5200, 5300, -1900, -1400),
               (3600, 5300, -500, -300), (4200, 5200, -3100, -2200)]
WEST_FLOOR = [(3800, 4900, -2100, -1700), (3800, 4900, -1400, -1000), (3800, 4200, -1700, -1400)]


def classify(iv, cut=520):
    for b, t, n, l in iv:
        if b <= cut <= t:
            return WALL
    fl = [(t, n) for b, t, n, l in iv if t < cut and n >= 0.7]
    if not fl:
        return None
    t, n = max(fl)
    above = min([b for b, tt, nn, ll in iv if b > t - 1] + [99999])
    if t < 200:
        return None
    if n < .985:
        return SLOPE
    if above - t > 5000:
        return SKY
    if above - t < 700:
        return LOW
    return FLOOR


def base(title, sub):
    step, M = load('C:/Dev/BombingRun/Saved/interior_scan25.json')
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Segoe UI, Arial, sans-serif">' % (W, H),
         '<defs><pattern id="h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="7" stroke="#c0392b" stroke-width="2"/></pattern>'
         '<pattern id="g" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
         '<line x1="0" y1="0" x2="0" y2="7" stroke="#2e7d4f" stroke-width="1.6"/></pattern>'
         '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
         '<rect width="100%" height="100%" fill="#fbfaf7"/>',
         '<text x="%d" y="34" font-size="20" font-weight="600">%s</text>' % (ML, title),
         '<text x="%d" y="58" font-size="12" fill="#555">%s</text>' % (ML, sub)]
    # unsurveyed band west of the scan
    o.append(R(X0, 4900, Y0, Y1, fill='#ecebe7'))
    for x0, x1, y0, y1 in WEST_FLOOR:
        o.append(R(x0, x1, y0, y1, fill=FLOOR))
    for x0, x1, y0, y1 in WEST_SOLIDS:
        o.append(R(max(x0, X0), min(x1, 4900), y0, y1, fill=WALL))
    cs = step * S
    for (x, y), iv in M.items():
        if not (4900 <= x < X1 and Y0 <= y < Y1):
            continue
        c = classify(iv)
        if c:
            a, b = P(x, y + step)
            o.append('<rect x="%.1f" y="%.1f" width="%.2f" height="%.2f" fill="%s"/>' % (a, b, cs + .5, cs + .5, c))
    for gx in range(4000, X1 + 1, 1000):
        a, _ = P(gx, 0)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c44" stroke-width=".4" opacity=".3"/>'
                 '<text x="%.1f" y="%d" font-size="10" fill="#a33" text-anchor="middle">%d m</text>' % (a, MT, a, H - MB, a, MT - 5, gx // 100))
    for gy in range(-3000, 0, 1000):
        _, b = P(0, gy)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#c44" stroke-width=".4" opacity=".3"/>'
                 '<text x="%d" y="%.1f" font-size="10" fill="#a33" text-anchor="end">%d</text>' % (ML, b, W - MR, b, ML - 4, b + 3, gy // 100))
    return o


def label(o, x, y, tag, name):
    a, b = P(x, y)
    o.append('<rect x="%.1f" y="%.1f" width="%d" height="20" rx="3" fill="#1f2328"/>' % (a, b - 14, 12 + 7 * len(tag)))
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#fff" font-weight="600">%s</text>' % (a + 6, b, tag))
    if name:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="20" rx="3" fill="#fbfaf7" opacity=".92"/>' % (a + 12 + 7 * len(tag), b - 14, 6.2 * len(name) + 10))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#1f2328">%s</text>' % (a + 16 + 7 * len(tag), b, name))


def legend(o, items):
    x, y = W - MR + 20, MT + 4
    for fill, extra, txt in items:
        o.append('<rect x="%d" y="%d" width="18" height="12" fill="%s" %s/>' % (x, y, fill, extra))
        o.append('<text x="%d" y="%d" font-size="11">%s</text>' % (x + 26, y + 10, txt))
        y += 20
    return y


def path(o, pts, colour, width=3, dash=''):
    d = ' '.join(('M' if i == 0 else 'L') + '%.1f,%.1f' % P(*p) for i, p in enumerate(pts))
    o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d" %s marker-end="url(#ar)"/>' % (
        d, colour, width, 'stroke-dasharray="%s"' % dash if dash else ''))


ROUTE_NOW = [(4650, -2250), (4650, -1900), (4000, -1900), (4000, -1200), (5300, -1200), (6800, -1250),
             (7800, -1650), (8700, -1900), (8900, -1950)]
PAD_ROUTE = [(7300, -1700), (7300, -2450)]


def existing():
    o = base('Z3 control wing: existing layout at +4 m (cut at +5.2 m)',
             'From the survey collision scan. West of x 49 m only colliding blocks are drawn (not scanned). Grid 10 m.')
    label(o, 3650, -2420, 'S', 'winding hall (switchback)')
    label(o, 5450, -1100, 'L4-D', 'upper hall 15 x 10 m, 8 m')
    label(o, 6950, -1100, 'L4-E', 'upper entry, irregular')
    label(o, 6900, -2950, 'L4-F', 'pad shaft, open to sky')
    label(o, 5420, -2080, 'L9', 'landing +9 m and stair')
    label(o, 7950, -2420, 'J', 'jog')
    label(o, 8830, -1700, 'GC-E', '')
    path(o, ROUTE_NOW, '#7b3fbf')
    path(o, PAD_ROUTE, '#d63ad6', 2, '5,4')
    a, b = P(7300, -2600)
    o.append('<path d="M%.1f,%.1f l8,-8 l8,8 l-8,8 z" fill="#d63ad6" transform="translate(-8,0)"/>' % (a, b))
    o.append(T(7360, -2640, 'pad to roof', 10, fill='#a020a0'))
    path(o, [(5300, -1730), (6070, -1730), (6970, -1730)], '#c58a10', 2, '4,3')
    legend(o, [(FLOOR, '', 'floor +4 m, 8 m clear'), (LOW, '', 'floor under low structure'),
               (SKY, '', 'open to sky'), (SLOPE, '', 'stair (sloped)'), (WALL, '', 'wall / solid'),
               ('#ecebe7', '', 'not scanned (outside survey)'), ('none', 'stroke="#7b3fbf" stroke-width="3"', 'upper route D4 to core'),
               ('none', 'stroke="#c58a10" stroke-width="3"', 'L9 hatch and stair (+9 to +4)'),
               ('none', 'stroke="#d63ad6" stroke-width="3"', 'pad approach')])
    o.append('</svg>')
    return o


def proposed():
    o = base('Z3 control wing: proposed layout changes (need your approval)',
             'A to D change traversal, headroom or sightlines. Everything else in the plan is visual and keeps collision as it is.')
    # A: switchback divider
    o.append(R(4200, 5200, -1700, -1400, fill='url(#h)', stroke='#c0392b', stroke_width=2))
    label(o, 3650, -2420, 'A', 'open the switchback (3 options)')
    # B: wall stub in L4-E
    o.append(R(7800, 7900, -2500, -1900, fill='url(#h)', stroke='#c0392b', stroke_width=2))
    label(o, 7950, -2420, 'B', 'remove wall stub, one hall')
    # C: raised ceiling bays
    for x0, x1, y0, y1 in ((5500, 6700, -1500, -950), (6950, 8150, -1500, -950)):
        o.append(R(x0, x1, y0, y1, fill='none', stroke='#2e7d4f', stroke_width=2.5, stroke_dasharray='8,4'))
    label(o, 5550, -1050, 'C', 'raised ceiling bays (+3 m)')
    # D: under-landing server room
    o.append(R(5400, 6070, -1870, -1600, fill='url(#g)', stroke='#2e7d4f', stroke_width=2))
    label(o, 5420, -2080, 'D', 'server room under the landing')
    # visual-only items for orientation
    o.append(R(5280, 5330, -1420, -980, fill='#1e88e5'))
    o.append(T(5000, -950, 'auto door', 10, fill='#1e88e5'))
    o.append(R(8680, 8720, -2520, -1480, fill='#1e88e5'))
    o.append(T(8450, -1400, 'portal (our side)', 10, fill='#1e88e5'))
    o.append(R(6950, 8150, -930, -900, fill='#00acc1'))
    o.append(T(7000, -840, 'monitoring wall', 10, fill='#00838f'))
    # pad trajectory envelope in plan
    o.append('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f z" fill="#d63ad6" opacity=".18"/>' % (
        *P(7146, -2754), *P(7146, -2446), *P(8400, -2560), *P(8400, -2640)))
    o.append(T(7000, -3150, 'pad flight: keep clear, no new collision', 10, fill='#a020a0'))
    path(o, [(4650, -2250), (4650, -1900), (5300, -1200), (6800, -1250), (8000, -1800), (8900, -1950)], '#7b3fbf', 3, '7,4')
    legend(o, [('url(#h)', 'stroke="#c0392b"', 'collision removed (A, B)'),
               ('url(#g)', 'stroke="#2e7d4f"', 'enclosed, no access (D)'),
               ('none', 'stroke="#2e7d4f" stroke-dasharray="6,3" stroke-width="2"', 'ceiling 8 m raised to 11 m (C)'),
               ('#1e88e5', '', 'doors and portals (visual)'), ('#00acc1', '', 'monitoring wall'),
               ('#d63ad6', 'opacity=".3"', 'pad flight path'),
               ('none', 'stroke="#7b3fbf" stroke-dasharray="6,3" stroke-width="3"', 'upper route with A(c) and B')])
    o.append('</svg>')
    return o


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('plan_existing', existing), ('plan_proposed', proposed)):
        open(OUT + name + '.svg', 'w', encoding='utf-8').write('\n'.join(fn()))
        print(OUT + name + '.svg', W, H)
