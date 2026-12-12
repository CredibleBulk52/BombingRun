# Schematic route diagram: how the approaches converge on the goal chamber.
OUT = 'C:/Dev/BombingRun/Docs/Induction/InteriorSurvey/plans/route_diagram.svg'
W, H = 1560, 900
EL = {20: '#f4efe6', 9: '#e6c98f', 4: '#efe4c8', 0: '#d5dbe2', -2: '#b8c6d6', -5: '#9fb2c8', -13: '#e8b9ad'}
# id: (x, y, title, sub, elevation)
N = {
 'YARD': (110, 130, 'EXT yard', 'outside only, +4', 4),
 'PADY': (330, 130, 'Yard jump pad', '+4 to roof', 4),
 'ROOF': (820, 130, 'R  Roof', '+20, open', 20),
 'H':    (110, 245, 'H  Service hatch', 'west ledge +9', 9),
 'L9A':  (330, 245, 'L9 landing', '+9 grate', 9),
 'L9B':  (530, 245, 'L9 stair', '+9 to +4', 9),
 'PADS': (820, 245, 'L4-F Pad shaft', 'pad +4 to roof', 4),
 'D4':   (110, 360, 'D4  Upper west', '+4', 4),
 'L4D':  (330, 360, 'L4-D Upper hall', '15 x 10 m', 4),
 'L4E':  (620, 360, 'L4-E Upper entry', '19 x 18 m', 4),
 'D2':   (110, 470, 'D2  Gate 01', '+4', 4),
 'L4A':  (330, 470, 'L4-A Mid hall', '33 x 11.5 m', 4),
 'L4B':  (560, 470, 'L4-B North links', 'around solid core', 4),
 'D3':   (110, 575, 'D3  Side door', '+4', 4),
 'L4C':  (780, 540, 'L4-C Side corridor', '50 x 10.5 m', 4),
 'SE':   (1000, 450, 'Side entry', '3 m gap to N gallery', 4),
 'D1':   (110, 690, 'D1  Centre door', '0', 0),
 'L0B':  (330, 690, 'L0-A/B Foyer', '16.5 x 12 m', 0),
 'L0C':  (560, 690, 'L0-C Lower spine', '65 m, 3 m clear', 0),
 'L0D':  (620, 600, 'L0-D North stair', '0 to +4', 0),
 'BA':   (790, 760, 'B-A Crawl stairs', '2 m drop in (one-way), ramp to -5', -2),
 'BB':   (990, 760, 'B-B Crawl mouth', '1.5 m slot, -5', -5),
}
GC = (1160, 110, 1530, 860)
GCN = {
 'GCE': (1345, 300, 'GC-E Galleries +4', 'ring, west side 8 m wide', 4),
 'GCD': (1345, 510, 'GC-D Receiver deck +4', 'GOAL ring +5.9 to +11.6 m', 4),
 'BR':  (1345, 405, 'Bridge 1.25 m wide', 'east gallery to deck', 4),
 'GCC': (1345, 610, 'GC-C Goal stairs N/S', '-5 to +4, 19 m runs', -5),
 'GCA': (1345, 705, 'GC-A Floor ring -5', 'around the pit', -5),
 'GCB': (1345, 800, 'GC-B Pit -13', 'kill volume below -10', -13),
}
E = [  # from, to, colour, dashed
 ('YARD', 'PADY', '#888', 0), ('PADY', 'ROOF', '#888', 1), ('PADS', 'ROOF', '#888', 1), ('ROOF', 'GCD', '#c0392b', 1),
 ('H', 'L9A', '#b8860b', 0), ('L9A', 'L9B', '#b8860b', 0), ('L9B', 'L4E', '#b8860b', 0),
 ('D4', 'L4D', '#7b3fbf', 0), ('L4D', 'L4E', '#7b3fbf', 0), ('L4E', 'GCE', '#7b3fbf', 0), ('L4E', 'PADS', '#888', 0),
 ('D2', 'L4A', '#1f6fd1', 0), ('L4A', 'L4B', '#1f6fd1', 0), ('L4B', 'L4C', '#1f6fd1', 0),
 ('D3', 'L4C', '#138a52', 0), ('L4C', 'SE', '#138a52', 0), ('SE', 'GCE', '#138a52', 0),
 ('D1', 'L0B', '#e07b00', 0), ('L0B', 'L0C', '#e07b00', 0), ('L0C', 'BA', '#b5179e', 0), ('BA', 'BB', '#b5179e', 0), ('BB', 'GCA', '#b5179e', 0),
 ('L0C', 'L0D', '#555', 0), ('L0D', 'L4C', '#555', 0),
 ('GCA', 'GCC', '#333', 0), ('GCC', 'GCE', '#333', 0), ('GCE', 'BR', '#333', 0), ('BR', 'GCD', '#333', 0),
]
def node(x, y, t, s, e, w=190):
    return ('<g><rect x="%d" y="%d" width="%d" height="46" rx="8" fill="%s" stroke="#333" stroke-width="1"/>'
            '<text x="%d" y="%d" font-size="13" font-weight="700" text-anchor="middle">%s</text>'
            '<text x="%d" y="%d" font-size="10.5" fill="#444" text-anchor="middle">%s</text></g>') % (x - w // 2, y - 23, w, EL[e], x, y - 4, t, x, y + 13, s)
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif">' % (W, H, W, H),
     '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
     '<rect width="100%" height="100%" fill="#fbfaf7"/>',
     '<text x="30" y="40" font-size="22" font-weight="700">Route diagram: approaches converging on the goal chamber</text>',
     '<text x="30" y="64" font-size="12" fill="#555">Schematic, not to scale. Rows are roughly ordered by height. Box colour = floor elevation (see plans). Dashed lines are jump-pad or drop moves rather than walking links.</text>',
     '<rect x="%d" y="%d" width="%d" height="%d" rx="14" fill="#eef1f6" stroke="#1f3b63" stroke-width="2"/>' % (GC[0], GC[1], GC[2] - GC[0], GC[3] - GC[1]),
     '<text x="%d" y="%d" font-size="16" font-weight="700" fill="#1f3b63" text-anchor="middle">GOAL CHAMBER  36 x 65 m, -13 to +20 m</text>' % ((GC[0] + GC[2]) // 2, GC[1] + 30),
     '<text x="%d" y="%d" font-size="11" fill="#1f3b63" text-anchor="middle">every walking route reaches the goal by the 1.25 m bridge</text>' % ((GC[0] + GC[2]) // 2, GC[1] + 50)]
allN = dict(N); allN.update(GCN)
def edge_pts(a, b):
    ax, ay = allN[a][:2]; bx, by = allN[b][:2]
    wa = 300 if a in GCN else 190; wb = 300 if b in GCN else 190
    if abs(bx - ax) > 40:
        sx = ax + (wa // 2 if bx > ax else -wa // 2); ex = bx - (wb // 2 if bx > ax else -wb // 2)
        return sx, ay, ex, by
    return ax, ay + (23 if by > ay else -23), bx, by - (23 if by > ay else -23)
for a, b, c, d in E:
    sx, sy, ex, ey = edge_pts(a, b)
    mx = (sx + ex) / 2
    dash = ' stroke-dasharray="9 5"' if d == 1 else (' stroke-dasharray="2 4"' if d == 2 else '')
    if abs(ex - sx) > 40:
        path = 'M%d,%d C%d,%d %d,%d %d,%d' % (sx, sy, mx, sy, mx, ey, ex, ey)
    else:
        path = 'M%d,%d L%d,%d' % (sx, sy, ex, ey)
    o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s marker-end="url(#ar)"/>' % (path, c, 2 if d == 2 else 4, dash))
for k, (x, y, t, s, e) in N.items(): o.append(node(x, y, t, s, e))
for k, (x, y, t, s, e) in GCN.items(): o.append(node(x, y, t, s, e, 300))
o.append('<text x="30" y="880" font-size="11" fill="#555">Colours match the route numbers on the plans: 1 orange lower, 2 magenta crawl, 3 blue mid hall, 4 green side, 5 purple upper, 6 ochre hatch, 7 red roof drop, 8 grey spine-to-side link.</text>')
o.append('</svg>')
open(OUT, 'w', encoding='utf-8').write('\n'.join(o)); print(OUT)
