"""Plan view for the wayfinding audit: Docs/Induction/Wayfinding/Plan.svg. Plain Python, no editor needed.

Rooms are the survey's footprints (Docs/Induction/InteriorSurvey/01); markers are the audit's numbered items
(Audit.md). Green = right, red = wrong or misleading, amber = needs a check or a fix of placement/naming,
grey = not a route cue (redundant, equipment label or hidden). Arrows show which way each cue points in the world.
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'Docs', 'Induction', 'Wayfinding', 'Plan.svg')

X0, X1, Y0, Y1 = 3500, 14600, -3600, 5000        # world cm shown
S = 0.11                                          # px per cm
W, H = (X1 - X0) * S, (Y1 - Y0) * S

ROOMS = [  # id, x0, x1, y0, y1, level label
    ('L0-A', 5300, 5600, -300, 300, '0'), ('L0-B foyer', 5600, 7250, -600, 600, '0'),
    ('L0-C spine', 7250, 7800, -3000, 3500, '0'), ('L0-D stair', 7325, 7800, 2525, 3500, '0/+4'),
    ('B-A crawl', 7800, 8700, -3200, -1200, '-2..-5'), ('L4-A transformer hall', 5300, 8600, 900, 2050, '+4'),
    ('L4-B W', 5800, 6800, 2050, 3500, '+4'), ('L4-B E', 8200, 8600, 2050, 3500, '+4'),
    ('L4-C pump hall', 5300, 10300, 3450, 4500, '+4'), ('L4-D', 5300, 6800, -1900, -900, '+4'),
    ('L4-E', 6800, 8700, -2700, -900, '+4'), ('L4-F pad', 6800, 7800, -3100, -2000, '+4'),
    ('Z3 switchback', 3800, 5300, -2100, -1000, '+4'), ('GC goal chamber', 8700, 14400, -3200, 3300, '-13..+20'),
]
# n, x, y, colour, pointing yaw in degrees (None = no arrow), short label
G, R, A, N = '#2e9d4f', '#d23c2c', '#e3a21a', '#8c8c8c'
MARKS = [  # after the wayfinding pass (2026-12-13): what a player sees now
    (1, 8430, 1400, N, None, 'TH floor arrow: removed'), (2, 8400, 1150, G, 90, 'TH runway lines'),
    (3, 8590, 1400, N, None, 'CONTAINMENT 02 (was CORE FEED 02)'), (4, 5795, 1400, N, None, 'TRANSFORMER HALL B'),
    (5, 10290, 4000, N, None, 'PH end-wall chevrons: removed'), (6, 9750, 3541, N, None, 'CORE ACCESS N-2: hidden'),
    (7, 9050, 3640, G, -90, 'PH portal floor chevrons'), (8, 7550, 3000, G, -90, 'PH ramp chevrons'),
    (9, 6300, 3560, N, None, 'B-1 / B-2'), (10, 7163, 0, G, None, '< SUMP / PUMP HALL >'),
    (11, 7774, 373, G, 90, 'PUMP HALL >'), (12, 7774, -385, G, -90, '< SUMP'),
    (13, 7540, -2987, G, 0, 'SUMP >'), (14, 5635, 0, N, None, 'D1 / COURT'), (15, 6450, 0, N, None, 'R / 02'),
    (16, 3813, -1794, N, None, '03 / OPS: hidden, replaced'), (17, 3813, -1300, N, None, 'D4 / ACCESS'),
    (18, 6808, -2000, N, None, 'SERVICE (arrow dropped)'), (19, 8559, -2000, N, None, 'GW-1 GALLERY'),
    (20, 5417, -1230, N, None, 'OPERATIONS'), (21, 7300, -3091, G, None, 'VT 01'),
    (22, 9681, 0, G, None, 'Z1 CORE'), (23, 12249, 0, N, None, 'TEST CELL / CATCHER'),
]
NEW = [  # the standard's own markers: x, y, pointing yaw (None = sign facing out of a wall), label
    (6300, 0, 180, 'D1 sign'), (5500, 1897, 0, 'Gate 01 sign'), (8597, 1960, 90, 'TH turn sign'),
    (5550, 4500, 0, 'D3 sign'), (9450, 3505, -90, 'side entry sign'), (5450, -914, 0, 'D4 sign'),
    (3808, -1794, 90, 'switchback sign'), (8300, -1450, -90, 'GW-1 sign'), (8684, -2925, 90, 'crawl stairs sign'),
    (8473, -1212, 0, 'crawl mouth sign'),
    (8400, 1620, 90, 'chevrons'), (7700, 3750, 0, 'chevrons'), (6450, 3750, 0, 'chevrons'),
    (13780, 0, 180, 'bridge chevrons'),
]
UNSIGNED = []  # every junction and inbound door from the audit now has a sign or chevrons

def px(x, y):
    return (x - X0) * S, (y - Y0) * S         # +y drawn downwards: matches the editor's top view


def main():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial" font-size="11">' % (W, H + 60),
         '<rect width="100%" height="100%" fill="#16191d"/>']
    for name, a, b, c, d, lv in ROOMS:
        x, y = px(a, c)
        o.append('<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" fill="#262b31" stroke="#58606a"/>' % (x, y, (b - a) * S, (d - c) * S))
        o.append('<text x="%.0f" y="%.0f" fill="#7d8792">%s (%s m)</text>' % (x + 3, y + 12, name, lv))
    for x, y, lab in UNSIGNED:
        cx, cy = px(x, y)
        o.append('<circle cx="%.0f" cy="%.0f" r="7" fill="none" stroke="#e3a21a" stroke-dasharray="3 2" stroke-width="2"/>' % (cx, cy))
        o.append('<text x="%.0f" y="%.0f" fill="#e3a21a" font-size="9">%s</text>' % (cx + 9, cy + 3, lab))
    for x, y, yaw, lab in NEW:
        cx, cy = px(x, y)
        dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        o.append('<polygon points="%.0f,%.0f %.0f,%.0f %.0f,%.0f" fill="#f0b030" stroke="#000"/>' % (
            cx + dx * 14, cy + dy * 14, cx - dx * 8 - dy * 9, cy - dy * 8 + dx * 9, cx - dx * 8 + dy * 9, cy - dy * 8 - dx * 9))
        o.append('<text x="%.0f" y="%.0f" fill="#f0b030" font-size="9">%s</text>' % (cx + 12, cy - 8, lab))
    for n, x, y, col, yaw, lab in MARKS:
        cx, cy = px(x, y)
        if yaw is not None:
            dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            ex, ey = cx + dx * 26, cy + dy * 26
            o.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="3"/>' % (cx, cy, ex, ey, col))
            hx, hy = -dy, dx
            o.append('<polygon points="%.0f,%.0f %.0f,%.0f %.0f,%.0f" fill="%s"/>' % (
                ex + dx * 8, ey + dy * 8, ex + hx * 6, ey + hy * 6, ex - hx * 6, ey - hy * 6, col))
        o.append('<circle cx="%.0f" cy="%.0f" r="9" fill="%s"/>' % (cx, cy, col))
        o.append('<text x="%.0f" y="%.0f" fill="#fff" font-size="10" text-anchor="middle">%d</text>' % (cx, cy + 4, n))
    ly = H + 20
    for i, (col, t) in enumerate(((G, 'right'), (R, 'wrong / misleading'), (A, 'check, re-place or rename'),
                                  (N, 'not a route cue (or removed)'))):
        o.append('<circle cx="%d" cy="%d" r="7" fill="%s"/><text x="%d" y="%d" fill="#ccc">%s</text>' % (20 + i * 190, ly, col, 32 + i * 190, ly + 4, t))
    o.append('<circle cx="790" cy="%d" r="7" fill="none" stroke="#e3a21a" stroke-dasharray="3 2" stroke-width="2"/>'
             '<text x="802" y="%d" fill="#ccc">junction or door with no sign</text>' % (ly, ly + 4))
    o.append('<polygon points="1060,%d 1074,%d 1060,%d" fill="#f0b030"/><text x="1080" y="%d" fill="#ccc">new amber sign or chevrons, pointing to the CORE</text>' % (ly - 7, ly, ly + 7, ly + 4))
    o.append('<text x="20" y="%d" fill="#888">Blue base, top view (+x right, +y down, as the editor top view). Numbers match Audit.md; state after the wayfinding pass.</text>' % (ly + 28))
    o.append('</svg>')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(o))
    return OUT


if __name__ == '__main__':
    print(main())
