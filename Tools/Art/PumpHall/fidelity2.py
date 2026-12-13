"""Second fidelity pass for the Pump Hall, the busbar links and the L0 ramp shaft. Executed inside pump_hall.py's
namespace (pump_hall.py runs this file with exec at import), so it can use and override its helpers.

What it adds or replaces
  carve2    link wall equipment bays and three south-wall service niches. Every opening is sealed at the old wall
            plane by an invisible guard, so for players the walls stay exactly where they were.
  shell     chamfered haunches with light coves where walls meet the ceiling, layered walls (plinth, kick plate,
            panel field with reveals, string course with conduit, ribbed upper band), stepped coffers with exposed
            steel beams.
  portals   bulkhead jambs (they collide, like the pilasters, and stand only on the hall face) and heavy headers at
            the west link, the L0 ramp and the east link, each with its own light accent.
  links     haunches, ribbed ceilings with lamp coffers replacing the flat soffit, framed wall bays holding the
            tap-off boxes, cable riser, isolator and the east link's busbar riser.
  shaft     the ramp to L0 gets layered raking walls, a sloped coffered soffit kept above jump reach, coolant mains
            following the slope, a lintel frame over the lower opening (this also covers the two dark corner
            artifacts) and teal lighting that hands the player to the Coolant Exchange. It stops at y 2500, where
            the Coolant Exchange's spine begins.
  equipment gate valves with yokes and gland bolts, pump anchor bolts, strainers, seal lines, conduit, supports and
            U-bolts, exchanger davit and vents, actuated valves with fins and limit switch boxes.
  floors    equipment bay floors in the Cliff kit's industrial floor instead of the grille; floor overlays lifted
            clear of the slab so nothing z-fights.
  clutter   tool cabinet, gas bottles, a diagnostic station, crates, a spare valve and motor on pallets, a hose
            reel, all in the new niches and away from the routes.
"""

# ---- second-pass layout -------------------------------------------------------------------------------------
HAUNCH = 1000.0                           # where the walls start to turn into the ceiling
PORTALS = {'WL': (5800.0, 6800.0), 'ST': (7300.0, 7800.0), 'EL': (8200.0, 8600.0)}
JW, JD = 100.0, 30.0                      # portal jamb width along the wall and depth into the hall
HEAD_Z = 1060.0                           # portal header underside (visual, like the old link soffit)
NICHES = {'S1': (6920.0, 7180.0, 3420.0), 'S2': (7915.0, 8085.0, 3420.0), 'S3': (9480.0, 10120.0, 3380.0)}
NICHE_TOP = 940.0
LBAY_D = 60.0
LBAYS = {('W', 'w'): [(2260.0, 2540.0), (2580.0, 2860.0), (2900.0, 3180.0)],
         ('W', 'e'): [(2580.0, 2860.0), (2900.0, 3180.0)],
         ('E', 'w'): [(2860.0, 3040.0)],
         ('E', 'e'): [(2300.0, 3150.0)]}
TAPS = [('W', 2400.0, 5800.0 - 57.0, 1, 'B1-1'), ('W', 2720.0, 6800.0 + 57.0, -1, 'B1-2'), ('E', 2950.0, 8200.0 - 57.0, 1, 'B2-1')]
LBAY_TOP = 1000.0
LRIBS = [2240.0, 2560.0, 2880.0, 3200.0]   # ceiling ribs across the links
RIB_Z = 1110.0
RAMP = (2500.0, 3500.0, 0.0, 400.0)        # y at the foot, y at the top, z at the foot, z at the top
SHAFT_X = (7300.0, 7800.0)
SOFFIT_UP = 830.0                          # shaft soffit height above the ramp surface (feet clear 638 cm)


def ramp_z(y):
    y0, y1, z0, z1 = RAMP
    return z0 + (z1 - z0) * min(max((y - y0) / (y1 - y0), 0.0), 1.0)


def soffit_z(y):
    return min(ramp_z(y) + SOFFIT_UP, CEIL)


def _wall_of(side_key):
    """(wall plane x, direction into the link) for a link wall."""
    key, w = side_key
    x0, x1 = LINKS[key]
    return (x0, 1.0) if w == 'w' else (x1, -1.0)


def _carves2():
    out = []
    for (key, w), bays in LBAYS.items():
        wx, s = _wall_of((key, w))
        d = 70.0 if key == 'E' else LBAY_D
        for i, (y0, y1) in enumerate(bays):
            out.append(('lbay_%s%s%d' % (key, w, i), (min(wx, wx - s * d), max(wx, wx - s * d), y0, y1, F, LBAY_TOP),
                        (min(wx, wx - s * 20), max(wx, wx - s * 20), y0, y1, F, LBAY_TOP)))
    for k, (x0, x1, yb) in NICHES.items():
        out.append(('niche_' + k, (x0, x1, yb, YS, F, NICHE_TOP), (x0, x1, YS - 20, YS, F, NICHE_TOP)))
    # the transformer hall's core containment chamber (2026-12-13): 1 m into the hall's half of the east wall behind
    # TH_Aperture (Block_183, x 8600..8700); Block_167 (x 8700..8800), which faces the Z1 observation room, is untouched
    out.append(('core_chamber', CORE_CHAMBER, CORE_CHAMBER))
    return out


CORE_CHAMBER = (8600.0, 8700.0, 1100.0, 1700.0, 630.0, 1230.0)


CARVE2_BLOCKS = ['Block_191', 'Block_195', 'Block_196', 'Block_183', 'Block_203']


def stage_carve2():
    ensure_level()
    full = load_record()
    assert 'carve2' not in full, 'already carved (pass 2); run revert first'
    labels = own()
    rec = dict(spawned=[], hidden={}, pieces={})
    full['carve2'] = rec
    try:
        cube = labels['Block_191'].static_mesh_component.static_mesh
        for name in CARVE2_BLOCKS:
            a = labels[name]
            c = a.static_mesh_component
            solids = [block_box(a)]
            for _, cb, _ in _carves2():
                solids = [p for s in solids for p in subtract(s, cb)]
            if len(solids) == 1 and solids[0] == block_box(a):
                continue
            rec['pieces'][name] = solids
            for i, s in enumerate(solids):
                p = spawn_box(c.static_mesh, s, P + '%s_%d' % (name, i), c.get_material(0))
                rec['spawned'].append(p.get_actor_label())
            hide(rec, a)
            a.set_actor_enable_collision(False)
        # decision b2 (collision pass): the niches and link bays are open, so no guard planes
    finally:
        save_record(full)
    les.save_current_level()
    return {k: len(v) for k, v in rec['pieces'].items()}


def stage_recarve():
    """Re-split the carve2 blocks whose pieces no longer match _carves2() (after a carve was added), in place: their
    old PH_ pieces go, new ones are spawned and recorded, so revert still restores the original blocks."""
    ensure_level()
    full = load_record()
    rec = full['carve2']
    labels = own()
    changed = {}
    for name in CARVE2_BLOCKS:
        a = labels[name]
        solids = [block_box(a)]
        for _, cb, _ in _carves2():
            solids = [p for s in solids for p in subtract(s, cb)]
        if rec['pieces'].get(name, [block_box(a)]) == solids:
            continue
        old = [l for l in rec['spawned'] if l.startswith(P + name + '_')]
        src = labels[old[0]] if old else a
        mesh, mat = src.static_mesh_component.static_mesh, src.static_mesh_component.get_material(0)
        for l in old:
            eas.destroy_actor(labels[l])
            rec['spawned'].remove(l)
        if name not in rec['pieces']:
            hide(rec, a)
            a.set_actor_enable_collision(False)
        rec['pieces'][name] = solids
        for i, s in enumerate(solids):
            p = spawn_box(mesh, s, P + '%s_%d' % (name, i), mat)
            rec['spawned'].append(p.get_actor_label())
        changed[name] = len(solids)
    save_record(full)
    les.save_current_level()
    return changed


_revert1 = stage_revert


def stage_revert():
    ensure_level()
    full = load_record()
    clear_build(full)
    c = full.get('carve2')
    if c:
        labels = own()
        for l in c['spawned']:
            if l in labels:
                eas.destroy_actor(labels[l])
        restore_hidden(labels, c['hidden'])
        for name in c['pieces']:
            if name in labels:
                labels[name].set_actor_enable_collision(True)
        full.pop('carve2')
        save_record(full)
    return _revert1()


# ---- small parts -----------------------------------------------------------------------------------------
cross3, norm3 = FD['cross'], FD['norm']


def V(axis):
    return FD['AX'][axis] if isinstance(axis, str) else norm3(axis)


def hexnut(a, c, axis, r=2.2, h=2.0, mat='Alu'):
    lathe(a, mat, c, axis, [(0, 0), (0, r), (h, r), (h + .6, r * .7), (h + .6, 0)], 6)


def ubolt(a, c, axis, r, mat='KitSteel'):
    """Pipe clamp: a band round the pipe and two nuts at the shoe."""
    ring(a, mat, c, axis, -1.5, 1.5, r + .2, r + 1.6, n=20)
    d = V(axis)
    side = norm3(cross3(d, (0, 0, 1))) if abs(d[2]) < .9 else (1, 0, 0)
    for s in (-1, 1):
        hexnut(a, add3(c, add3(mul3(side, s * (r + 3)), (0, 0, -r - 1))), (0, 0, 1), 1.4, 1.6)


def gate_valve(a, c, pipe_axis, r, stem=(0, 0, 1), mat='Valve', actuator=False, lamp='LampGreen'):
    """Rising-stem gate valve: flanged body on the pipe, bonnet with a bolted flange, open yoke with a yoke nut,
    gland follower and studs, polished stem and a handwheel (or an electric actuator with cooling fins, a limit
    switch box and a manual override wheel)."""
    d, s = V(pipe_axis), V(stem)
    u = norm3(cross3(s, d))
    L = 2 * r + 18
    base = add3(c, mul3(d, -L / 2))
    lathe(a, mat, base, d, [(0, 0), (0, r + 8), (4, r + 8), (4, r + 3), (8, r + 5), (L * .5 - 4, r + 10),
                            (L * .5 + 4, r + 10), (L - 8, r + 5), (L - 4, r + 3), (L - 4, r + 8), (L, r + 8), (L, 0)], 20)
    for e in (base, add3(base, mul3(d, L))):
        bolt_ring(a, 'Alu', e, d, r + 5, 8, 1.2, 1.6)
    hb = r * 1.6 + 6
    lathe(a, mat, c, s, [(0, 0), (0, r * .85), (r * 1.4, r * .7), (r * 1.4, r * .95), (hb, r * .95), (hb, 0)], 18)
    bolt_ring(a, 'Alu', add3(c, mul3(s, hb)), s, r * .82, 8, 1.1, 1.6)
    top = add3(c, mul3(s, hb))
    lathe(a, 'KitSteel', top, s, [(0, 0), (0, r * .38), (7, r * .38), (7, r * .3), (9, r * .3), (9, 0)], 12)  # gland
    for k in (-1, 1):
        tube(a, 'Alu', add3(top, mul3(u, k * r * .5)), add3(top, add3(mul3(u, k * r * .5), mul3(s, 11))), .9, 6)
    yh = r * 1.5 + 22
    for k in (-1, 1):
        tube(a, 'KitSteel', add3(top, mul3(u, k * r * .7)), add3(top, add3(mul3(u, k * r * .7), mul3(s, yh))), 2.2, 8)
    ytop = add3(top, mul3(s, yh))
    obox(a, 'KitSteel', ytop, mul3(u, r * .7 + 3), mul3(norm3(cross3(s, u)), 4), mul3(s, 3.5))
    lathe(a, 'Alu', add3(ytop, mul3(s, 3.5)), s, [(0, 0), (0, 4), (5, 3), (5, 0)], 8)         # yoke nut
    if not actuator:
        tube(a, 'Alu', top, add3(ytop, mul3(s, 14 + r * .3)), 1.4, 8)
        handwheel(a, add3(ytop, mul3(s, 9)), s, max(10, r * .9))
        return ytop
    body = add3(ytop, mul3(s, 3.5))
    lathe(a, 'Motor', body, s, [(0, 0), (0, r * .9 + 6), (34, r * .9 + 6), (36, r * .9 + 2), (36, 0)], 20)
    for k in range(14):
        t = 2 * math.pi * k / 14
        e = add3(mul3(u, math.cos(t)), mul3(norm3(cross3(s, u)), math.sin(t)))
        obox(a, 'Motor', add3(body, add3(mul3(e, r * .9 + 8), mul3(s, 18))), mul3(e, 2), mul3(norm3(cross3(s, e)), .5), mul3(s, 13))
    v = norm3(cross3(s, u))
    sw = add3(body, add3(mul3(v, -(r * .9 + 14)), mul3(s, 20)))
    obox(a, 'PaintDark', sw, mul3(u, 9), mul3(v, 6), mul3(s, 9))                                  # limit switch box
    disk(a, lamp, add3(sw, mul3(v, -6.1)), mul3(v, -1), .3, 2.2, 10)
    lathe(a, 'Alu', add3(sw, mul3(s, 9)), s, [(0, 0), (0, 2.4), (3, 2.4), (3, 0)], 8)              # gland
    wheel = add3(body, add3(mul3(u, r * .9 + 14), mul3(s, 14)))
    tube(a, 'KitSteel', add3(body, add3(mul3(u, r * .9 + 6), mul3(s, 14))), wheel, 1.6, 8)
    handwheel(a, wheel, u, 11)
    lathe(a, 'Motor', add3(body, mul3(s, 36)), s, [(0, 0), (0, r * .6), (8, r * .5), (10, 0)], 16)  # cap
    return add3(sw, mul3(s, 12))


def flex_conduit(a, pts, r=1.8):
    polyline_tube(a, 'Rubber', pts, r, 8)
    for p in (pts[0], pts[-1]):
        lathe(a, 'Alu', p, (0, 0, 1), [(-2, 0), (-2, r + 1), (2, r + 1), (2, 0)], 8)


# ---- the shell: haunches, layered walls, coffers -----------------------------------------------------------
def slope_strip(a, mat, x0, x1, p, q, off, w):
    """A strip lying on a sloped face (in the y-z plane, extruded along x): p and q are (y, z) ends of the face,
    the strip runs along it at distance w either side of the midline, lifted off by `off` toward the hall."""
    (py, pz), (qy, qz) = p, q
    ly, lz = qy - py, qz - pz
    n = math.hypot(ly, lz)
    ty, tz = ly / n, lz / n
    ny, nz = tz, -ty
    cy, cz = (py + qy) / 2, (pz + qz) / 2
    sgn = 1 if (ny * ((YS + YN) / 2 - cy) + nz * (700 - cz)) > 0 else -1
    ny, nz = ny * sgn, nz * sgn
    pts = [(cy - ty * w + ny * off, cz - tz * w + nz * off), (cy + ty * w + ny * off, cz + tz * w + nz * off),
           (cy + ty * w + ny * (off + 1.2), cz + tz * w + nz * (off + 1.2)), (cy - ty * w + ny * (off + 1.2), cz - tz * w + nz * (off + 1.2))]
    a.xprism(mat, x0, x1, pts)


def hall_haunch(a, side, x0, x1):
    """Chamfered wall-to-ceiling haunch with a recessed light cove along its lower edge."""
    if x1 - x0 < 5:
        return
    if side == 'S':
        yb, d, lo = YS, 1, HAUNCH
        run = 160.0
    else:
        yb, d, lo = YN, -1, 1050.0
        run = 130.0
    a.xprism('Cast', x0, x1, [(yb, lo), (yb, CEIL), (yb + d * run, CEIL)])
    a.xprism('Steel', x0, x1, [(yb, lo - 12), (yb + d * 14, lo - 12), (yb + d * 14, lo - 4), (yb, lo)])
    a.box('Ink', x0, x1, *sorted((yb + d * 6, yb + d * 12)), lo - 4, lo - 3)
    a.box('Lamp', x0 + 4, x1 - 4, *sorted((yb + d * 7.5, yb + d * 10.5)), lo - 4.6, lo - 4)
    slope_strip(a, 'Graphite', x0, x1, (yb, lo), (yb + d * run, CEIL), .4, 10)


def wall_layers(a, side, x0, x1, top=HAUNCH):
    """Layered wall: ink plinth with a chamfered top, steel kick plate, a field of cast panels with shadow
    reveals, a graphite string course carrying conduit and junction boxes, and a ribbed upper band."""
    if x1 - x0 < 5:
        return
    b = nbox if side == 'N' else sbox
    y0, d = (YN, -1) if side == 'N' else (YS, 1)
    b(a, 'Ink', x0, x1, 0, 5, F, 470)
    a.xprism('Ink', x0, x1, [(y0, 470), (y0 + d * 5, 470), (y0, 480)])
    b(a, 'KitSteel', x0, x1, 5, 6.5, F + 2, F + 24)
    b(a, 'Ink', x0, x1, 0, 1, 480, top)
    n = max(1, round((x1 - x0) / 200))
    w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w + 2.5, x0 + (i + 1) * w - 2.5
        b(a, 'Cast', xa, xb, 1, 5, 484, 650)
        b(a, 'Cast', xa, xb, 1, 5, 654, 826)
    b(a, 'Graphite', x0, x1, 0, 9, 830, 866)
    b(a, 'Steel', x0, x1, 9, 10, 832, 836)
    tube(a, 'KitSteel', (x0, y0 + d * 13, 850), (x1, y0 + d * 13, 850), 2.4, 8)
    for jx in [x0 + 120 + k * 480 for k in range(int((x1 - x0 - 120) / 480) + 1)]:
        if jx > x1 - 30:
            break
        b(a, 'PaintDark', jx - 11, jx + 11, 9, 19, 800, 845)
        b(a, 'Alu', jx - 9, jx + 9, 19, 19.5, 803, 842)
        tube(a, 'KitSteel', (jx, y0 + d * 13, 800), (jx, y0 + d * 13, 760), 1.6, 6)
    if side == 'N':
        # the north wall keeps the route strip and the pipe rack: plain dark field and the old steel cornice
        b(a, 'Graphite', x0, x1, 0, 2, 866, 1040)
        b(a, 'Ink', x0, x1, 0, 1, 1040, CEIL - 20)
        b(a, 'Steel', x0, x1, 0, 6, CEIL - 20, CEIL)
        return
    b(a, 'Graphite', x0, x1, 0, 2, 866, top)
    rx = x0 + 20
    while rx < x1 - 10:
        b(a, 'Steel', rx - 3, rx + 3, 2, 6, 870, top - 4)
        rx += 60


def coffer2(a, x0, x1):
    """Stepped coffer: a cast inner ring at 1200..1330 and exposed steel I-beams across the void."""
    i = 70.0
    for bx0, bx1, by0, by1 in ((x0, x1, CY0, CY0 + i), (x0, x1, CY1 - i, CY1), (x0, x0 + i, CY0, CY1), (x1 - i, x1, CY0, CY1)):
        a.box('Cast', bx0, bx1, by0, by1, CEIL, CEIL + 130)
    # Steel facing on the ring's inner faces. 2026-12-13 (Claude): it used to sit inside the ring with its face exactly
    # on the ring's (y CY0+70 / CY1-70), and the two flickered along every coffer; it now stands 1 cm proud, and its
    # foot 1 cm above the cross beams' bottom flange that it shared a plane with.
    a.box('Steel', x0 + i - 4, x1 - i + 4, CY0 + i, CY0 + i + 1, CEIL + 3, CEIL + 130)
    a.box('Steel', x0 + i - 4, x1 - i + 4, CY1 - i - 1, CY1 - i, CEIL + 3, CEIL + 130)
    n = max(1, round((x1 - x0) / 420))
    for k in range(1, n + 1):
        bx = x0 + (x1 - x0) * k / (n + 1)
        a.box('KitSteel', bx - 11, bx + 11, CY0, CY1, CEIL + 2, CEIL + 5)
        a.box('KitSteel', bx - 1.6, bx + 1.6, CY0, CY1, CEIL + 5, CEIL + 38)
        a.box('KitSteel', bx - 11, bx + 11, CY0, CY1, CEIL + 38, CEIL + 41)
        for by in (CY0 + 120, (CY0 + CY1) / 2, CY1 - 120):
            for s in (-1, 1):
                hexnut(a, (bx + s * 7, by, CEIL + 2), (0, 0, -1), 1.2, 1.2)


# ---- portals --------------------------------------------------------------------------------------------------
PORTAL_ACCENT = {'WL': 'Glow', 'ST': 'Teal', 'EL': 'Glow'}


def portal_jambs(a, key):
    """Colliding jambs on the hall face beside an opening: chamfered nose toward the opening, steel shoe."""
    x0, x1 = PORTALS[key]
    for jx, s in ((x0, -1), (x1, 1)):
        far = jx + s * JW
        pts = [(far, YS), (jx, YS), (jx, YS + 18), (jx + s * 22, YS + JD), (far, YS + JD)]
        a.zprism('Cast', F + 30, HEAD_Z, pts)
        shoe = [(far, YS), (jx, YS), (jx, YS + 22), (jx + s * 24, YS + JD + 4), (far, YS + JD + 4)]
        a.zprism('KitSteel', F, F + 30, shoe)


def portal_dress(a, key):
    """Visual dressing of a portal: header with a chamfered underside and lamp slot, accent strips, hazard nose."""
    x0, x1 = PORTALS[key]
    acc = PORTAL_ACCENT[key]
    xa, xb = x0 - JW, x1 + JW
    a.xprism('Cast', xa, xb, [(YS, HEAD_Z), (YS + JD, HEAD_Z), (YS + JD + 30, HEAD_Z + 40), (YS + JD + 30, CEIL), (YS, CEIL)])
    # 1 cm proud of the wall plane and past each end, where it used to share the first-pass header's faces (2026-12-13, Claude)
    a.box('KitSteel', xa - 1, xb + 1, YS - 1, YS + JD + 2, HEAD_Z - 4, HEAD_Z)
    a.box('Ink', x0 + 20, x1 - 20, YS + 10, YS + 26, HEAD_Z - 5, HEAD_Z - 4)
    a.box(acc, x0 + 24, x1 - 24, YS + 14, YS + 22, HEAD_Z - 5.6, HEAD_Z - 5)
    a.box('Graphite', x0 + 40, x1 - 40, YS + JD + 30, YS + JD + 32, HEAD_Z + 52, CEIL - 12)          # sign panel
    a.box('KitSteel', x0 + 36, x1 - 36, YS + JD + 29, YS + JD + 31, HEAD_Z + 48, CEIL - 8)
    for jx, s in ((x0, -1), (x1, 1)):
        far = jx + s * JW
        fx = (far + jx + s * 22) / 2
        a.box('Ink', min(fx - 6, fx + 6), max(fx - 6, fx + 6), YS + JD, YS + JD + 1, F + 60, HEAD_Z - 60)
        a.box(acc, fx - 2, fx + 2, YS + JD + 1, YS + JD + 1.6, F + 70, HEAD_Z - 70)
        # hazard stripes on the chamfered nose
        p0, p1 = (jx, YS + 18), (jx + s * 22, YS + JD)
        nx, ny = (p1[1] - p0[1]), -(p1[0] - p0[0])
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln * s * -1, ny / ln * s * -1
        if nx * s < 0:
            nx, ny = -nx, -ny
        quad(a, 'Hazard', [(p0[0] + nx * .6, p0[1] + ny * .6, F + 30), (p1[0] + nx * .6, p1[1] + ny * .6, F + 30),
                           (p1[0] + nx * .6, p1[1] + ny * .6, F + 150), (p0[0] + nx * .6, p0[1] + ny * .6, F + 150)])
        quad(a, 'Hazard', [(p0[0] + nx * .6, p0[1] + ny * .6, F + 150), (p1[0] + nx * .6, p1[1] + ny * .6, F + 150),
                           (p1[0] + nx * .6, p1[1] + ny * .6, F + 30), (p0[0] + nx * .6, p0[1] + ny * .6, F + 30)])
    a.box('Hazard', x0, x1, YS + 2, YS + 34, F + 1, F + 1.6)


# ---- niches ---------------------------------------------------------------------------------------------------
def niche_lining(a, k):
    x0, x1, yb = NICHES[k]
    a.box('Graphite', x0, x1, yb, yb + 3, F, NICHE_TOP)
    for jx, s in ((x0, 1), (x1, -1)):
        a.box('Graphite', *sorted((jx, jx + 3 * s)), yb, YS, F, NICHE_TOP)
        a.box('KitSteel', *sorted((jx - 6 * s, jx + 4 * s)), YS - 2, YS + 6, F, NICHE_TOP + 6)
    a.box('Ink', x0, x1, yb, YS, NICHE_TOP - 3, NICHE_TOP)
    a.box('KitSteel', x0 - 6, x1 + 6, YS - 2, YS + 6, NICHE_TOP, NICHE_TOP + 12)
    a.box('Lamp', x0 + 20, x1 - 20, YS - 30, YS - 20, NICHE_TOP - 4, NICHE_TOP - 3)
    a.box('BayFloor', x0, x1, yb, YS, F + .8, F + 1.6)
    a.box('KitSteel', x0, x1, YS - 6, YS, F, F + 6)
    a.box('Hazard', x0, x1, YS, YS + 20, F + 1, F + 1.6)
    # guard rail post marks the guard plane (low, so the niche reads as a bay, not a cage)
    for px in (x0 + 12, x1 - 12):
        a.box('KitSteel', px - 3, px + 3, YS - 16, YS - 10, F + 6, F + 104)
    a.box('Yellow', x0 + 9, x1 - 9, YS - 17, YS - 9, F + 98, F + 106)


def tool_cabinet(a, x, y, w=110.0, d=50.0, h=104.0):
    """Roller cabinet against the back of a niche (front faces +y)."""
    a.box('Red', x - w / 2, x + w / 2, y, y + d, F + 12, F + h, cut=1.5)
    for k, (z0, z1) in enumerate(((F + 18, F + 36), (F + 40, F + 54), (F + 58, F + 72), (F + 76, F + 88), (F + 91, F + 100))):
        a.box('Red', x - w / 2 + 4, x + w / 2 - 4, y + d, y + d + 1.2, z0, z1)
        a.box('Alu', x - w / 2 + 14, x + w / 2 - 14, y + d + 1.2, y + d + 3, z1 - 4, z1 - 2)
    a.box('Rubber', x - w / 2 - 1, x + w / 2 + 1, y - 1, y + d + 1, F + h, F + h + 2.5)
    for cx in (x - w / 2 + 8, x + w / 2 - 8):
        for cy in (y + 8, y + d - 8):
            lathe(a, 'Rubber', (cx, cy - 4, F + 6), 'y', [(0, 0), (0, 6), (8, 6), (8, 0)], 10)
    # a few tools on top: a spanner, a torque wrench and a meter
    obox(a, 'Alu', (x - 25, y + 20, F + h + 3.5), (18, 3, 0), (-1, 2.5, 0), (0, 0, .7))
    tube(a, 'KitSteel', (x + 5, y + 14, F + h + 4), (x + 40, y + 32, F + h + 4), 1.1, 6)
    obox(a, 'Yellow', (x + 35, y + 15, F + h + 6), (6, 0, 0), (0, 4, 0), (0, 0, 3))


def gas_bottle(a, x, y, h=150.0, r=11.0, mat='PumpPaint'):
    lathe(a, mat, (x, y, F), 'z', [(0, 0), (0, r - 1), (2, r), (h - 18, r), (h - 6, r * .5), (h - 4, r * .32), (h, r * .32), (h, 0)], 16)
    lathe(a, 'Alu', (x, y, F + h), 'z', [(0, 0), (0, 2.5), (7, 2.5), (7, 0)], 10)
    tube(a, 'Alu', (x, y, F + h + 5), (x + 5, y, F + h + 5), 1, 6)


def pallet(a, x, y, w=120.0, d=100.0):
    for k in range(5):
        px = x - w / 2 + k * (w - 10) / 4
        a.box('Timber', px, px + 10, y - d / 2, y + d / 2, F + 11, F + 13.5)
    for py in (y - d / 2, y - 5, y + d / 2 - 10):
        a.box('Timber', x - w / 2, x + w / 2, py, py + 10, F, F + 11)


def spare_motor(a, x, y):
    pallet(a, x, y, 110, 90)
    z = F + 13.5
    a.box('KitSteel', x - 40, x + 40, y - 30, y + 30, z, z + 4)
    lathe(a, 'Motor', (x - 38, y, z + 44), (1, 0, 0), [(0, 0), (0, 36), (6, 38), (66, 38), (72, 32), (72, 0)], 24)
    for k in range(18):
        t = 2 * math.pi * (k + .5) / 18
        if math.sin(t) < -.6:
            continue
        obox(a, 'Motor', (x - 4, y + 41 * math.cos(t), z + 44 + 41 * math.sin(t)), (30, 0, 0),
             (0, 3 * math.cos(t), 3 * math.sin(t)), (0, -.7 * math.sin(t), .7 * math.cos(t)))
    tube(a, 'KitSteel', (x + 34, y, z + 44), (x + 52, y, z + 44), 4, 10)
    a.box('Motor', x - 15, x + 15, y - 52, y - 38, z + 58, z + 80)
    # tag
    a.box('Yellow', x + 10, x + 22, y - 39.5, y - 38.8, z + 30, z + 46)


def hose_reel(a, x, y):
    lathe(a, 'Red', (x, y, F + 70), 'y', [(0, 0), (0, 32), (2, 32), (2, 10), (16, 10), (16, 32), (18, 32), (18, 0)], 24)
    ring(a, 'Rubber', (x, y + 9, F + 70), 'y', -6, 6, 10, 24, n=24)
    a.box('KitSteel', x - 4, x + 4, y - 4, y + 22, F, F + 70)
    a.box('KitSteel', x - 30, x + 30, y - 6, y + 24, F, F + 4)


def clutter(a):
    # S1: maintenance niche between the west link and the ramp
    x0, x1, yb = NICHES['S1']
    tool_cabinet(a, x0 + 75, yb + 4)
    for k, bx in enumerate((x1 - 40, x1 - 66)):
        gas_bottle(a, bx, yb + 20, 150 - k * 8, 11, 'PumpPaint' if k == 0 else 'Red')
    a.box('KitSteel', x1 - 85, x1 - 20, yb + 3, yb + 6, F + 110, F + 116)
    tube(a, 'KitSteel', (x1 - 80, yb + 32, F + 112), (x1 - 26, yb + 32, F + 112), .6, 6)            # bottle chain
    # S3: spares bay near the valve gallery
    x0, x1, yb = NICHES['S3']
    spare_motor(a, x0 + 90, yb + 50)
    pallet(a, x0 + 250, yb + 50, 120, 80)
    gate_valve(a, (x0 + 250, yb + 50, F + 13.5 + 24), (1, 0, 0), 16, (0, 0, 1))
    hose_reel(a, x1 - 60, yb + 30)
    # spare impeller on a stand in the C1 recess, by the guard
    a.box('KitSteel', 6970, 7010, 4552, 4576, F, F + 20)
    lathe(a, 'PumpPaintWorn', (6990, 4558, F + 48), 'y', [(0, 0), (0, 28), (4, 30), (9, 18), (12, 8), (12, 0)], 20)


# ---- equipment ----------------------------------------------------------------------------------------------
def anchor_bolts(a, x, y, half, z):
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (x + sx * half, y + sy * half, z)
            lathe(a, 'KitSteel', c, 'z', [(0, 0), (0, 3.4), (1.2, 3.4), (1.2, 0)], 8)
            hexnut(a, add3(c, (0, 0, 1.2)), 'z', 2.2, 2.4)
            tube(a, 'Alu', add3(c, (0, 0, 3)), add3(c, (0, 0, 6)), 1, 6)


def pump(a, x, y, tag, fans):
    """Vertical inline centrifugal pump (pass 2): grouted plinth with anchor bolts, volute and bearing lantern,
    open coupling guard, finned motor with terminal box and flexible conduit, Y-strainer on the suction, check
    valve and a rising-stem gate valve on the discharge, gauges on both sides, a seal flush line and riser clamps."""
    a.box('Cast', x - 75, x + 75, y - 75, y + 75, F, F + 30, cut=8)
    a.box('Ink', x - 64, x + 64, y - 64, y + 64, F + 30, F + 31)
    a.box('KitSteel', x - 62, x + 62, y - 62, y + 62, F + 31, F + 38, cut=2)
    anchor_bolts(a, x, y, 52, F + 38)
    z0 = F + 38
    lathe(a, 'PumpPaintWorn', (x, y, z0), 'z', [(0, 0), (0, 40), (4, 46), (14, 54), (40, 56), (54, 50), (62, 38), (66, 0)], 28)
    ring(a, 'PumpPaint', (x, y, z0), 'z', 30, 42, 54, 60, n=28)
    bolt_ring(a, 'Alu', (x, y, z0 + 62), 'z', 44, 12, 1.4, 1.8)
    hexnut(a, (x - 40, y - 40, z0 + 2), (-.7, -.7, 0), 3, 3, 'Alu')                                # casing drain plug
    zs = z0 + 30
    back = REC_BACK[tag]
    tube(a, 'PumpPaint', (x, y + 40, zs), (x, y + 78, zs), 17, 16)
    flange(a, 'PumpPaint', (x, y + 78, zs), 'y', 17)
    # Y strainer on the suction with its basket cap and blow-down valve
    sy = y + 110
    lathe(a, 'Valve', (x, y + 80, zs), 'y', [(0, 0), (0, 19), (6, 22), (54, 22), (60, 19), (60, 0)], 18)
    tube(a, 'Valve', (x, sy, zs), (x, sy + 18, zs - 34), 13, 14)
    lathe(a, 'Valve', (x, sy + 18, zs - 34), (0, .46, -.89), [(0, 0), (0, 16), (6, 16), (6, 0)], 16)
    bolt_ring(a, 'Alu', add3((x, sy + 18, zs - 34), mul3((0, .46, -.89), 6)), (0, .46, -.89), 13, 6, 1, 1.4)
    tube(a, 'PipeCool', (x, y + 142, zs), (x, back - 3, zs), 17, 16)
    flange(a, 'PipeCool', (x, y + 142, zs), 'y', 17)
    flange(a, 'PipeCool', (x, back - 8, zs), 'y', 17)
    gauge(a, (x + 22, y + 96, zs + 28), (1, 0, 0), 6)
    tube(a, 'Alu', (x, y + 96, zs + 20), (x + 22, y + 96, zs + 28), 1, 6)
    tube(a, 'PumpPaint', (x + 40, y, zs), (x + 76, y, zs), 14, 16)
    flange(a, 'PumpPaint', (x + 76, y, zs), 'x', 14)
    # discharge: wafer check valve, elbow up, gate valve with yoke and wheel, riser into the header
    rx = x + 118
    lathe(a, 'Valve', (x + 78, y, zs), 'x', [(0, 0), (0, 15), (6, 21), (24, 21), (30, 15), (30, 0)], 18)
    bolt_ring(a, 'Alu', (x + 77, y, zs), 'x', 18, 8, 1.2, 32)
    polyline_tube(a, 'PipeCool', [(x + 108, y, zs), (rx, y, zs), (rx, y, zs + 39)], 14, 16)
    gate_valve(a, (rx, y, zs + 62), (0, 0, 1), 14, (0, -1, 0))
    tube(a, 'PipeCool', (rx, y, zs + 85), (rx, y, 905), 14, 16)
    flange(a, 'PipeCool', (rx, y, zs + 120), 'z', 14)
    polyline_tube(a, 'PipeCool', [(rx, y, 900), (rx, y, 935), (rx, back - 3, 935)], 14, 16)
    for bz in (640, 800):
        a.box('KitSteel', rx - 18, rx + 18, y + 16, back - 3, bz - 3, bz + 3)
        a.box('KitSteel', rx - 3, rx + 3, back - 12, back - 3, bz - 18, bz + 18)
        ubolt(a, (rx, y, bz + 17), 'z', 14)
    gauge(a, (rx - 22, y - 8, zs + 6), (-1, 0, 0))
    tube(a, 'Alu', (rx - 14, y, zs), (rx - 22, y - 8, zs + 6), 1.2, 6)
    # bearing lantern with an open yellow mesh coupling guard
    lz = z0 + 66
    lathe(a, 'PumpPaint', (x, y, lz), 'z', [(0, 0), (0, 34), (6, 30), (50, 30), (56, 36), (60, 36), (60, 0)], 24)
    ring(a, 'Yellow', (x, y, lz), 'z', 10, 50, 31, 32.5, 200, 340, 24)
    ring(a, 'Yellow', (x, y, lz), 'z', 10, 50, 31, 32.5, 20, 160, 24)
    for k in range(9):
        ring(a, 'Yellow', (x, y, lz), 'z', 12 + k * 4.4, 13 + k * 4.4, 30.6, 31.2, 160, 200, 6)
        ring(a, 'Yellow', (x, y, lz), 'z', 12 + k * 4.4, 13 + k * 4.4, 30.6, 31.2, 340, 380, 6)
    tube(a, 'KitSteel', (x, y, lz + 8), (x, y, lz + 52), 8, 12)
    # mechanical seal flush line from the volute to the seal chamber
    polyline_tube(a, 'Copper', [(x + 50, y + 22, z0 + 50), (x + 58, y + 22, z0 + 70), (x + 36, y + 22, lz + 6)], .8, 6)
    # motor: finned frame, terminal box with conduit, two lifting eyes, fan cowl
    mz = lz + 60
    lathe(a, 'Motor', (x, y, mz), 'z', [(0, 0), (0, 44), (8, 46), (112, 46), (118, 40), (118, 0)], 32)
    for k in range(28):
        t = 2 * math.pi * (k + .5) / 28
        c, s = math.cos(t), math.sin(t)
        obox(a, 'Motor', (x + 49 * c, y + 49 * s, mz + 58), (3.5 * c, 3.5 * s, 0), (-.8 * s, .8 * c, 0), (0, 0, 46))
    obox(a, 'Motor', (x + 58, y - 10, mz + 70), (10, 0, 0), (0, 16, 0), (0, 0, 14))
    for bx, bz in ((x + 68.2, mz + 60), (x + 68.2, mz + 80)):
        for by in (y - 22, y + 2):
            hexnut(a, (bx, by, bz), (1, 0, 0), 1, 1)
    lathe(a, 'Alu', (x + 58, y + 6, mz + 56), 'z', [(0, 0), (0, 3), (-6, 3), (-6, 0)], 8)
    flex_conduit(a, [(x + 58, y + 6, mz + 50), (x + 60, y + 30, mz + 20), (x + 64, back - 20, mz - 10), (x + 64, back - 3, mz - 10)])
    for k in (-1, 1):
        ring(a, 'KitSteel', (x + 30 * k, y, mz + 124), 'y', -1.2, 1.2, 3, 5.5, n=12)
    a.box('Alu', x - 16, x + 16, y - 54, y - 52.5, mz + 64, mz + 84)
    for bx in (x - 14, x + 14):
        for bz in (mz + 66, mz + 82):
            hexnut(a, (bx, y - 54.4, bz), (0, -1, 0), .7, .5)
    cz = mz + 118
    lathe(a, 'Motor', (x, y, cz), 'z', [(0, 0), (0, 47), (30, 47), (34, 40), (34, 0)], 32)
    disk(a, 'Grille', (x, y, cz + 34.2), 'z', .1, 39, 32)
    fans.append((x, y, cz + 26))
    ring(a, 'Steel', (x, y, cz + 34), 'z', 0, 6, 6, 8, 0, 360, 12)
    # local control station on a stand at the pump's west side, with its cable into the floor trunking
    sx, sy = x - 120, y - 20
    a.box('KitSteel', sx - 4, sx + 4, sy - 4, sy + 4, F, F + 120)
    a.box('KitSteel', sx - 18, sx + 18, sy - 18, sy + 18, F, F + 4)
    anchor_bolts(a, sx, sy, 13, F + 4)
    station(a, (sx, sy - 6, F + 150), tag)
    flex_conduit(a, [(sx + 6, sy + 2, F + 118), (sx + 10, sy + 10, F + 60), (sx + 10, sy + 40, F + 8)], 1.4)


_heat_exchanger1 = heat_exchanger


def heat_exchanger(a):
    _heat_exchanger1(a)
    x0, x1 = 7600.0, 8520.0
    y, z, r = 4632.0, 660.0, 78.0
    # saddle anchor bolts (fixed end round, sliding end slotted), earthing boss
    for sx, slot in ((x0 + 170, False), (x1 - 170, True)):
        for dy in (-70, 70):
            for dx in (-28, 28):
                c = (sx + dx, y + dy, F + 30)
                if slot:
                    a.box('Ink', c[0] - 5, c[0] + 5, c[1] - 2, c[1] + 2, F + 30, F + 30.4)
                hexnut(a, c, 'z', 2.4, 2.6)
    a.box('Copper', x0 + 180, x0 + 186, y + 84, y + 85, F + 30, F + 70)
    # channel davits: post on the saddle, arm over the channel head, hook
    for end, s in ((x0, -1), (x1, 1)):
        px = end + s * 10
        polyline_tube(a, 'KitSteel', [(px, y + 74, z + 30), (px, y + 74, z + r + 70), (end + s * 46, y + 40, z + r + 70)], 3.2, 10)
        lathe(a, 'KitSteel', (end + s * 46, y + 40, z + r + 70), (0, 0, -1), [(0, 0), (0, 2), (20, 2), (20, 0)], 8)
        ring(a, 'KitSteel', (end + s * 46, y + 40, z + r + 44), 'y', -1, 1, 3, 5, n=12)
        # vent on top, drain below each channel head
        tube(a, 'KitSteel', (end + s * 30, y - 20, z + r - 20), (end + s * 30, y - 20, z + r + 8), 2.2, 8)
        handwheel(a, (end + s * 30, y - 20, z + r + 12), 'z', 6)
        tube(a, 'KitSteel', (end + s * 30, y - 20, z - r + 20), (end + s * 30, y - 20, z - r - 12), 2.2, 8)
        handwheel(a, (end + s * 30, y - 20, z - r - 14), 'z', 6)
    # nozzle reinforcing pads and thermowells with dial thermometers
    for nx in (x0 + 120, x1 - 120):
        ring(a, 'Exchanger', (nx, y, z + r - 6), 'z', 0, 3, 18, 30, n=24)
        tube(a, 'KitSteel', (nx + 30, y - 30, z + r - 20), (nx + 34, y - 34, z + r + 4), 1.8, 8)
        gauge(a, (nx + 35, y - 35, z + r + 9), (.5, -.5, .7), 6)
    # shell sight glass: bolted window on a pad
    lathe(a, 'Exchanger', (8250, y - r + 4, z + 20), (0, -1, 0), [(0, 0), (0, 14), (7, 14), (7, 0)], 16)
    bolt_ring(a, 'Alu', (8250, y - r - 3, z + 20), (0, -1, 0), 11, 8, .9, 1.2)
    disk(a, 'ScreenCyan', (8250, y - r - 3.2, z + 20), (0, -1, 0), .1, 7.5, 16)


def valve_gallery(a):
    """Distribution manifold (pass 2): header on pipe shoes with U-bolts, four branches each through a rising-stem
    gate valve (two with electric actuators and limit switch boxes), pressure gauges with isolation cocks, tag
    plates, return lines into the back wall, flow arrows."""
    x0, x1, yb = REC['C3']
    y, hz = 4690.0, 520.0
    tube(a, 'PipeHot', (x0 + 3, y, hz), (x1 - 3, y, hz), 28, 20)
    for sx in (x0 + 120, x1 - 120, (x0 + x1) / 2):
        a.box('KitSteel', sx - 30, sx + 30, y - 40, y + 40, F + 16, hz - 34)
        a.box('KitSteel', sx - 36, sx + 36, y - 46, y + 46, hz - 34, hz - 29)
        a.box('Cast', sx - 40, sx + 40, y - 50, y + 50, F, F + 16, cut=5)
        anchor_bolts(a, sx, y, 32, F + 16)
        ubolt(a, (sx, y, hz), 'x', 28)
    for k, bx in enumerate([x0 + 170 + i * 240 for i in range(4)]):
        flange(a, 'PipeHot', (bx, y, hz + 30), 'z', 18)
        tube(a, 'PipeHot', (bx, y, hz + 26), (bx, y, 611), 18, 16)
        top = gate_valve(a, (bx, y, 640), (0, 0, 1), 20, (0, -1, 0), actuator=k in (1, 2),
                         lamp='LampGreen' if k == 1 else 'LampAmber')
        if k in (1, 2):
            flex_conduit(a, [top, (top[0], top[1] + 30, top[2] + 30), (top[0], yb - 3, top[2] + 30)], 1.4)
        # outlet: tee off the valve body sideways and back into the wall
        tube(a, 'PipeHot', (bx, y, 669), (bx, y, 700), 18, 16)
        polyline_tube(a, 'PipeHot', [(bx, y, 700), (bx, y, 740), (bx, yb - 40, 740), (bx, yb - 40, 900), (bx, yb - 3, 900)], 16, 16)
        flange(a, 'PipeHot', (bx, y, 671), 'z', 18)
        ubolt(a, (bx, yb - 40, 860), 'z', 16)
        gauge(a, (bx + 34, y - 4, 600), (0, -1, 0), 6)
        tube(a, 'KitSteel', (bx + 18, y, 596), (bx + 34, y, 596), 1.4, 6)
        lathe(a, 'Valve', (bx + 26, y, 590), 'z', [(0, 0), (0, 2.4), (6, 2.4), (6, 0)], 8)       # isolation cock
        obox(a, 'Red', (bx + 26, y - 4, 594), (.6, 0, 0), (0, 4, 0), (0, 0, .8))
        a.box('Yellow', bx - 18, bx + 18, y - 23, y - 22, 575, 588)
    for ax in [x0 + 290 + i * 240 for i in range(3)]:
        a.zprism('Light', hz + 27, hz + 29, [(ax - 30, y - 6), (ax + 10, y - 6), (ax + 10, y - 14), (ax + 30, y),
                                              (ax + 10, y + 14), (ax + 10, y + 6), (ax - 30, y + 6)])
    for bx in (x0 + 3, x1 - 3):
        flange(a, 'PipeHot', (bx + (10 if bx < 9500 else -10), y, hz), 'x', 28)
    # insulation cladding seams on the hot header
    for sx in range(int(x0 + 60), int(x1 - 40), 100):
        ring(a, 'Alu', (sx, y, hz), 'x', -1.5, 1.5, 28, 29.4, n=20)


# ---- links ------------------------------------------------------------------------------------------------------
def link(a, key, sol):
    """Busbar crossing (pass 2): haunched walls, ribbed ceiling with lamp coffers, layered walls framed around
    carved equipment bays, busbar trays hung from the ribs, threshold bulkheads."""
    x0, x1 = LINKS[key]
    ya, yb = LY0 + 160, LY1 - 60
    # haunches along both walls, with the cove lamp
    for wx, s in ((x0, 1), (x1, -1)):
        a.prism('Cast', 'y', ya, yb, [(wx, HAUNCH), (wx, CEIL), (wx + s * 150, CEIL)])
        a.prism('KitSteel', 'y', ya, yb, [(wx, HAUNCH - 12), (wx + s * 14, HAUNCH - 12), (wx + s * 14, HAUNCH - 4), (wx, HAUNCH)])
        a.box('Lamp', *sorted((wx + s * 7.5, wx + s * 10.5)), ya + 4, yb - 4, HAUNCH - 4.6, HAUNCH - 4)
    # ceiling ribs: cast beams that land on the haunches, each carrying a lamp slot on its underside
    for ry in LRIBS:
        a.prism('Cast', 'y', ry - 22, ry + 22, [(x0, HAUNCH - 20), (x0 + 150, RIB_Z), (x1 - 150, RIB_Z), (x1, HAUNCH - 20),
                                              (x1, CEIL), (x0, CEIL)])
        a.box('Ink', x0 + 150, x1 - 150, ry - 8, ry + 8, RIB_Z - 1, RIB_Z)
        a.box('Lamp', x0 + 160, x1 - 160, ry - 4, ry + 4, RIB_Z - 1.6, RIB_Z - 1)
    for k in range(len(LRIBS) - 1):
        c0, c1 = LRIBS[k] + 22, LRIBS[k + 1] - 22
        a.box('Graphite', x0 + 150, x1 - 150, c0, c1, CEIL - 2, CEIL)
        a.box('Lamp', x0 + 220, x1 - 220, c0 + 50, c1 - 50, CEIL - 2.6, CEIL - 2) if x1 - x0 > 600 else \
            a.box('Lamp', x0 + 170, x1 - 170, c0 + 60, c1 - 60, CEIL - 2.6, CEIL - 2)
    # walls: layered, framed around the carved bays
    for w, (wx, s) in (('w', (x0, 1.0)), ('e', (x1, -1.0))):
        bays = LBAYS.get((key, w), [])
        depth = 70.0 if key == 'E' else LBAY_D

        def wb(mat, d0, d1, y0, y1, z0, z1):
            a.box(mat, *sorted((wx + s * d0, wx + s * d1)), y0, y1, z0, z1)
        cuts = [(b0 - 24, b1 + 24) for b0, b1 in bays]
        segs, y = [], ya
        for c0, c1 in cuts:
            segs.append((y, c0))
            y = c1
        segs.append((y, yb))
        for s0, s1 in segs:
            if s1 - s0 < 5:
                continue
            wb('Ink', 0, 5, s0, s1, F, 470)
            wb('KitSteel', 5, 6.5, s0, s1, F + 2, F + 24)
            wb('Ink', 0, 1, s0, s1, 470, HAUNCH)
            n = max(1, round((s1 - s0) / 200))
            w2 = (s1 - s0) / n
            for i in range(n):
                q0, q1 = s0 + i * w2 + 2.5, s0 + (i + 1) * w2 - 2.5
                wb('Cast', 1, 5, q0, q1, 476, 700)
                wb('Cast', 1, 5, q0, q1, 704, 900)
            wb('Graphite', 0, 3, s0, s1, 904, HAUNCH)
        for b0, b1 in bays:
            # bay frame: steel-capped cast jambs at the wall plane, a deep head with a lamp, graphite lining
            for jy, d in ((b0, -1), (b1, 1)):
                wb('Cast', 0, 6, *sorted((jy, jy + d * 24)), F, LBAY_TOP + 20)
                wb('KitSteel', 6, 7, *sorted((jy + d * 2, jy + d * 22)), F + 30, LBAY_TOP)
                wb('Glow' if key == 'W' else 'Teal', 7, 7.6, *sorted((jy + d * 10, jy + d * 14)), F + 120, LBAY_TOP - 80)
                wb('Graphite', -depth, 0, *sorted((jy, jy - d * 3)), F, LBAY_TOP)
            wb('Cast', 0, 6, b0 - 24, b1 + 24, LBAY_TOP, LBAY_TOP + 20)
            wb('Graphite', -depth, -depth + 3, b0, b1, F, LBAY_TOP)
            wb('Ink', -depth, 0, b0, b1, LBAY_TOP - 3, LBAY_TOP)
            wb('Lamp', -depth + 10, -depth + 16, b0 + 20, b1 - 20, LBAY_TOP - 4, LBAY_TOP - 3)
            wb('BayFloor', -depth, 0, b0, b1, F + .8, F + 1.6)
            wb('Hazard', 0, 16, b0, b1, F + 1, F + 1.6)
            for k in range(int((b1 - b0) / 60) + 1):
                yy = b0 + 10 + k * 60
                if yy > b1 - 10:
                    break
                wb('KitSteel', -depth + 3, -depth + 6, yy - 2, yy + 2, F + 60, LBAY_TOP - 20)
    _link_equipment(a, key)
    # busbar runs hung from the ribs; the bars turn up into the slab at both ends
    runs = [x0 + 150, x1 - 150] if x1 - x0 > 600 else [x1 - 110]
    for rx in runs:
        r0, r1 = LY0 + 170, LY1 - 80
        a.box('KitSteel', rx - 30, rx + 30, r0, r1, 998, 1001)
        for d in (-1, 1):
            a.box('KitSteel', *sorted((rx + d * 30, rx + d * 33)), r0, r1, 998, 1020)
        for yy in LRIBS:
            a.box('KitSteel', rx - 40, rx + 40, yy - 4, yy + 4, 994, 998)
            for d in (-1, 1):
                tube(a, 'KitSteel', (rx + d * 36, yy, 994), (rx + d * 36, yy, RIB_Z), 1.4, 6)
                hexnut(a, (rx + d * 36, yy, 992), 'z', 1.6, 2)
        for yy in [r0 + 60 + i * 180 for i in range(int((r1 - r0 - 60) / 180) + 1)]:
            for k in (-1, 0, 1):
                insulator(a, 'Porcelain', (rx + k * 17, yy, 1001), (0, 0, 1), 26, 2.2, 2, 4.2, 3.4, 12)
        for k in (-1, 0, 1):
            bx = rx + k * 17
            a.box('Copper', bx - 1.2, bx + 1.2, r0 + 30, r1 - 30, 1027, 1039)
            for ye, d in ((r0 + 30, -1), (r1 - 30, 1)):
                a.box('Copper', bx - 1.2, bx + 1.2, *sorted((ye, ye + d * 3)), 1027, CEIL)
            for yy in [r0 + 200 + i * 400 for i in range(int((r1 - r0 - 200) / 400) + 1)]:
                a.box('Cobalt', bx - 1.6, bx + 1.6, yy, yy + 8, 1025, 1041)
            for yy in [r0 + 100 + i * 300 for i in range(int((r1 - r0 - 100) / 300) + 1)]:
                for e in (-1, 1):
                    hexnut(a, (bx + e * 1.6, yy, 1033), (e, 0, 0), .8, .6)
    # threshold bulkheads (frames on the wall faces and across the ceiling, nothing in the opening)
    for fy in (ya, yb):
        for wx, s in ((x0, 1), (x1, -1)):
            a.prism('Cast', 'y', fy - 34, fy + 34, [(wx, F), (wx + s * 16, F), (wx + s * 16, HAUNCH - 40), (wx + s * 40, HAUNCH),
                                                     (wx + s * 150, CEIL), (wx, CEIL)])
            a.box('Hazard', *sorted((wx + s * 16, wx + s * 16.6)), fy - 26, fy + 26, F, F + 120)
            a.box('Glow', *sorted((wx + s * 16, wx + s * 17.2)), fy - 3, fy + 3, F + 140, HAUNCH - 80)
        a.box('Cast', x0 + 150, x1 - 150, fy - 34, fy + 34, CEIL - 70, CEIL)
        a.box('KitSteel', x0 + 150, x1 - 150, fy - 36, fy + 36, CEIL - 74, CEIL - 70)
        a.box('Hazard', x0, x1, fy - 40 if fy < 2500 else fy - 20, fy + 20 if fy < 2500 else fy + 40, F + 1, F + 1.6)


def _link_equipment(a, key):
    """Equipment inside the link bays: tap-off boxes, a cable riser, a section isolator, an extinguisher point,
    and in the east link the busbar riser rising out of its trunking."""
    x0, x1 = LINKS[key]
    if key == 'W':
        # west wall (x0, s=+1): bay 0 tap-off, bay 1 cable riser, bay 2 section isolator
        tap_box(a, TAPS[0][2], 1, TAPS[0][1], 'B1-1')
        b0, b1 = LBAYS[('W', 'w')][1]
        for k in range(5):
            yy = b0 + 50 + k * 40
            tube(a, 'Rubber' if k % 2 else 'Ink', (x0 - 30 + k * 3, yy, F), (x0 - 30 + k * 3, yy, LBAY_TOP), 4 + (k % 3), 10)
        a.box('KitSteel', x0 - 52, x0 - 50, b0 + 20, b1 - 20, F + 40, LBAY_TOP - 10)
        for z in range(int(F + 80), int(LBAY_TOP - 20), 120):
            a.box('KitSteel', x0 - 50, x0 - 18, b0 + 30, b1 - 30, z, z + 4)
        isolator(a, x0 - LBAY_D + 3, 1, sum(LBAYS[('W', 'w')][2]) / 2)
        # east wall (x1, s=-1): bay 0 tap-off, bay 1 extinguisher and emergency phone
        tap_box(a, TAPS[1][2], -1, TAPS[1][1], 'B1-2')
        ey = sum(LBAYS[('W', 'e')][1]) / 2
        a.box('Red', x1 + 20, x1 + 46, ey - 60, ey - 10, F + 90, F + 190, cut=1.5)
        a.box('Glass', x1 + 19.6, x1 + 20, ey - 56, ey - 14, F + 100, F + 180)
        lathe(a, 'Red', (x1 + 34, ey - 35, F + 102), 'z', [(0, 0), (0, 8), (60, 8), (66, 4), (72, 2), (72, 0)], 14)
        a.box('Yellow', x1 + 30, x1 + 52, ey + 10, ey + 50, F + 130, F + 190, cut=1.5)
        a.box('Ink', x1 + 29.5, x1 + 30, ey + 16, ey + 44, F + 160, F + 184)
        tube(a, 'Rubber', (x1 + 30, ey + 30, F + 150), (x1 + 26, ey + 20, F + 120), 1, 6)
    else:
        # east link: one long bay on the east wall carries the busbar riser rising out of floor trunking
        b0, b1 = LBAYS[('E', 'e')][0]
        a.box('PaintDark', x1 + 20, x1 + 66, b0 + 40, b1 - 40, F, F + 60, cut=2)
        for k in (-1, 0, 1):
            by = (b0 + b1) / 2 + k * 60
            a.box('Copper', x1 + 38, x1 + 44, by - 6, by + 6, F + 60, LBAY_TOP)
            for z in range(int(F + 140), int(LBAY_TOP - 40), 160):
                insulator(a, 'Porcelain', (x1 + 66, by, z), (-1, 0, 0), 20, 2.4, 2, 4.6, 3.6, 12)
                a.box('KitSteel', x1 + 40, x1 + 46, by - 4, by + 4, z - 4, z + 4)
        a.box('Glass', x1 + 2, x1 + 2.6, b0 + 20, b1 - 20, F + 70, LBAY_TOP - 30)
        a.box('KitSteel', x1 + 1, x1 + 3, b0 + 18, b1 - 18, F + 66, F + 70)
        a.box('KitSteel', x1 + 1, x1 + 3, b0 + 18, b1 - 18, LBAY_TOP - 30, LBAY_TOP - 26)
        for yy in (b0 + 18, (b0 + b1) / 2, b1 - 22):
            a.box('KitSteel', x1 + 1, x1 + 3, yy, yy + 4, F + 66, LBAY_TOP - 26)
        tap_box(a, TAPS[2][2], 1, TAPS[2][1], 'B2-1')


def tap_box(a, wx, s, ty, tag, wall_mount=False):
    """Busbar tap-off unit: body, bezel meter, lamps, rotary isolator, placard, conduit up to the trunking."""
    def wb(mat, d0, d1, y0, y1, z0, z1):
        a.box(mat, *sorted((wx + s * d0, wx + s * d1)), y0, y1, z0, z1)
    wb('PaintDark', 0, 30, ty - 45, ty + 45, 560, 720)
    wb('KitSteel', 30, 31, ty - 46, ty + 46, 559, 721)
    face = wx + s * 31
    for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampAmber')):
        disk(a, lm, (face, ty - 20 + k * 20, 700), (s, 0, 0), .4, 3, 10)
        ring(a, 'Alu', (face, ty - 20 + k * 20, 700), (s, 0, 0), 0, .8, 3, 4, n=10)
    screen(a, 'ScreenGreen', (face + s * .3, ty, 650), (0, -s, 0), (0, 0, 1), 46, 30, (s, 0, 0))
    for bz0, bz1, by0, by1 in ((632, 635, ty - 26, ty + 26), (665, 668, ty - 26, ty + 26),
                               (635, 665, ty - 26, ty - 23), (635, 665, ty + 23, ty + 26)):
        a.box('Graphite', *sorted((face, face + s * 2)), by0, by1, bz0, bz1)
    lathe(a, 'Rubber', (face, ty, 590), (s, 0, 0), [(0, 0), (0, 9), (6, 8), (7, 0)], 16)
    obox(a, 'Yellow', (face + s * 4, ty, 590), (.1 * s, 0, 0), (0, 12, 0), (0, 0, 2.2))
    for by in (ty - 40, ty + 40):
        for bz in (566, 714):
            hexnut(a, (face, by, bz), (s, 0, 0), .9, .6)
    tube(a, 'KitSteel', (wx + s * 15, ty, 720), (wx + s * 15, ty, LBAY_TOP), 3, 8)
    a.box('Yellow', *sorted((face, face + s * .5)), ty - 40, ty + 40, 730, 752)


def isolator(a, wx, s, ty):
    """Busbar section isolator: tall cabinet, a big rotary handle with a padlock hasp, a mechanical flag."""
    a.box('PaintLight', *sorted((wx, wx + s * 36)), ty - 55, ty + 55, F + 60, F + 330, cut=2)
    face = wx + s * 36
    a.box('Ink', *sorted((face, face + s * .3)), ty - 50, ty + 50, F + 64, F + 66)
    lathe(a, 'Ink', (face, ty, F + 210), (s, 0, 0), [(0, 0), (0, 18), (3, 18), (3, 0)], 20)
    obox(a, 'Red', (face + s * 6, ty, F + 210), (s * 3, 0, 0), (0, 5, 0), (0, 0, 22))
    obox(a, 'Yellow', (face + s * 2, ty + 22, F + 186), (s * 1.5, 0, 0), (0, 3, 0), (0, 0, 5))
    a.box('LampGreen', *sorted((face, face + s * .4)), ty - 30, ty - 10, F + 280, F + 290)
    a.box('Yellow', *sorted((face, face + s * .5)), ty - 40, ty + 40, F + 300, F + 320)
    for by in (ty - 50, ty + 50):
        for bz in (F + 70, F + 320):
            hexnut(a, (face, by, bz), (s, 0, 0), .9, .6)


# ---- the ramp shaft to L0 -------------------------------------------------------------------------------------
def rake(a, mat, x0, x1, y0, y1, h0, h1):
    """A wall strip that follows the ramp: between heights h0 and h1 above the ramp surface, from y0 to y1,
    extruded across x0..x1 (x0 < x1)."""
    a.xprism(mat, x0, x1, [(y0, ramp_z(y0) + h0), (y1, ramp_z(y1) + h0), (y1, ramp_z(y1) + h1), (y0, ramp_z(y0) + h1)])


def quad2(a, mat, pts):
    quad(a, mat, pts)
    quad(a, mat, pts[::-1])


def shaft(a):
    """Ramp shaft between the pump hall (y 3500) and the coolant spine (y 2500)."""
    xa, xb = SHAFT_X
    y0, y1 = RAMP[0], RAMP[1]
    ytop = y0 + (CEIL - SOFFIT_UP - RAMP[2]) / ((RAMP[3] - RAMP[2]) / (y1 - y0))      # where the soffit meets 1200
    # walls (x = xa faces +x, x = xb faces -x)
    for wx, s in ((xa, 1), (xb, -1)):
        lo, hi = sorted((wx, wx + s * 5))
        rake(a, 'Ink', lo, hi, y0, y1, 0, 92)
        a.xprism('Ink', *sorted((wx + s * 5, wx + s * 6)), [(y0, ramp_z(y0) + 86), (y1, ramp_z(y1) + 86),
                                                             (y1, ramp_z(y1) + 92), (y0, ramp_z(y0) + 92)])
        lo, hi = sorted((wx + s * 5, wx + s * 6.5))
        rake(a, 'KitSteel', lo, hi, y0, y1, 2, 22)
        a.box('Ink', *sorted((wx, wx + s * 1)), y0, y1, 0, CEIL)
        # raking panel field: ribs every 200, panels whose lower edges follow the slope
        ry = y0
        while ry < y1 - 5:
            ry1 = min(ry + 200, y1)
            lo, hi = sorted((wx + s * 1, wx + s * 4.5))
            a.xprism('Cast', lo, hi, [(ry + 4, ramp_z(ry + 4) + 98), (ry1 - 4, ramp_z(ry1 - 4) + 98),
                                       (ry1 - 4, ramp_z(ry1 - 4) + 250), (ry + 4, ramp_z(ry + 4) + 250)])
            top = soffit_z(ry1) - 130
            a.xprism('Cast', lo, hi, [(ry + 4, ramp_z(ry + 4) + 300), (ry1 - 4, ramp_z(ry1 - 4) + 300),
                                       (ry1 - 4, max(top, ramp_z(ry1 - 4) + 310)), (ry + 4, max(soffit_z(ry) - 130, ramp_z(ry + 4) + 310))])
            lo2, hi2 = sorted((wx + s * 1, wx + s * 7))
            a.box('KitSteel', lo2, hi2, ry - 4, ry + 4, ramp_z(ry) + 92, soffit_z(ry) - 100)
            a.box('Ink', *sorted((wx + s * 7, wx + s * 7.4)), ry - 1.5, ry + 1.5, ramp_z(ry) + 140, soffit_z(ry) - 140)
            ry = ry1
        lo, hi = sorted((wx, wx + s * 9))
        rake(a, 'Graphite', lo, hi, y0, y1, 252, 298)
        lo, hi = sorted((wx + s * 9, wx + s * 10))
        rake(a, 'KitSteel', lo, hi, y0, y1, 256, 262)
        # chamfer between wall and soffit, raking
        pts = [(wx, y0, soffit_z(y0) - 130), (wx, ytop, CEIL - 130), (wx + s * 120, ytop, CEIL), (wx + s * 120, y0, soffit_z(y0))]
        quad2(a, 'Cast', pts)
        pts = [(wx, ytop, CEIL - 130), (wx, y1, CEIL - 130), (wx + s * 120, y1, CEIL), (wx + s * 120, ytop, CEIL)]
        quad2(a, 'Cast', pts)
    # services that tell the story: coolant mains down the east wall into L0, cable tray down the west wall
    for k, (dz, r, mat) in enumerate(((360, 13, 'PipeCool'), (410, 10, 'PumpPaint'))):
        px = xb - 22 - k * 4
        tube(a, mat, (px, y0, ramp_z(y0) + dz), (px, y1, ramp_z(y1) + dz), r, 16)
        for yy in range(int(y0 + 100), int(y1), 220):
            flange(a, mat, (px, yy, ramp_z(yy) + dz), (0, 1, (RAMP[3] - RAMP[2]) / (y1 - y0)), r)
    for yy in range(int(y0 + 60), int(y1), 220):
        a.box('KitSteel', xb - 40, xb - 1, yy - 3, yy + 3, ramp_z(yy) + 340, ramp_z(yy) + 346)
        ubolt(a, (xb - 22, yy, ramp_z(yy) + 360), (0, 1, .4), 13)
    tz = 330
    a.xprism('KitSteel', xa + 3, xa + 40, [(y0, ramp_z(y0) + tz), (y1, ramp_z(y1) + tz), (y1, ramp_z(y1) + tz + 3), (y0, ramp_z(y0) + tz + 3)])
    for k, col in enumerate(('Ink', 'Rubber', 'Cobalt', 'Ink', 'Rubber')):
        a.xprism(col, xa + 6 + k * 6, xa + 11 + k * 6, [(y0, ramp_z(y0) + tz + 3), (y1, ramp_z(y1) + tz + 3),
                                                        (y1, ramp_z(y1) + tz + 7), (y0, ramp_z(y0) + tz + 7)])
    # sloped soffit with raking ribs and lamp slots, ending where it meets the 12 m ceiling
    sx0, sx1 = xa + 120, xb - 120
    quad2(a, 'Graphite', [(sx0, y0, soffit_z(y0)), (sx1, y0, soffit_z(y0)), (sx1, ytop, CEIL), (sx0, ytop, CEIL)])
    ry = y0 + 115
    while ry < ytop - 20:
        a.xprism('Cast', xa, xb, [(ry - 16, soffit_z(ry - 16) - 46), (ry + 16, soffit_z(ry + 16) - 46),
                                   (ry + 16, CEIL), (ry - 16, CEIL)])
        a.xprism('Lamp', sx0 + 10, sx1 - 10, [(ry - 5, soffit_z(ry - 5) - 46.6), (ry + 5, soffit_z(ry + 5) - 46.6),
                                               (ry + 5, soffit_z(ry + 5) - 46), (ry - 5, soffit_z(ry - 5) - 46)])
        ry += 230
    # lower opening: lintel frame on this side of y 2500 (covers the dark corner artifacts), sign panel above
    a.box('Cast', xa, xb, y0, y0 + 30, 300, 430)
    a.box('KitSteel', xa, xb, y0, y0 + 34, 296, 302)
    a.box('Teal', xa + 40, xb - 40, y0 + 12, y0 + 22, 295.4, 296)
    for jx, s in ((xa, 1), (xb, -1)):
        a.box('Cast', *sorted((jx, jx + s * 16)), y0, y0 + 30, 0, 430)
        a.box('KitSteel', *sorted((jx + s * 16, jx + s * 18)), y0, y0 + 34, 0, 300)
        a.box('Hazard', *sorted((jx + s * 16, jx + s * 16.6)), y0 + 4, y0 + 30, 0, 110)
    a.box('Ink', xa, xb, y0, y0 + 2, 430, soffit_z(y0))
    a.box('Graphite', xa + 110, xb - 110, y0 + 2, y0 + 4, 470, 600)
    a.box('KitSteel', xa + 106, xb - 106, y0 + 1.6, y0 + 3.6, 466, 604)
    a.box('Teal', xa + 120, xb - 120, y0 + 4, y0 + 4.6, 474, 478)
    # ramp surface: tread plates with teal lane lines and descending chevrons, hazard nosing at the top
    for k in range(10):
        p0, p1 = y0 + k * 100 + 1, y0 + (k + 1) * 100 - 1
        a.xprism('Walk', xa + 30, xb - 30, [(p0, ramp_z(p0) + .6), (p1, ramp_z(p1) + .6), (p1, ramp_z(p1) + 1.4), (p0, ramp_z(p0) + 1.4)])
    for lx in (xa + 60, xb - 60):
        a.xprism('Teal', lx - 2, lx + 2, [(y0 + 40, ramp_z(y0 + 40) + 1.4), (y1 - 40, ramp_z(y1 - 40) + 1.4),
                                          (y1 - 40, ramp_z(y1 - 40) + 1.9), (y0 + 40, ramp_z(y0 + 40) + 1.9)])
    for cy in range(int(y0 + 150), int(y1 - 100), 200):
        xm = (xa + xb) / 2
        for side in (-1, 1):
            pts = [(cy + 30, xm + side * 70), (cy - 10, xm + side * 2), (cy, xm + side * 2), (cy + 40, xm + side * 70)]
            zt = ramp_z(cy) + 1.6
            quad2(a, 'Teal', [(px, py, ramp_z(py) + 1.7) for py, px in pts])
    a.box('Hazard', xa, xb, y1 - 40, y1, F + 1, F + 1.6)


# ---- materials -------------------------------------------------------------------------------------------------
_extra_materials1 = extra_materials


def extra_materials():
    out = _extra_materials1()
    _mi = FD['_mi']
    kp = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_08')
    kit = dict(DUST_INTENSITY=.3, DIRT_INTENSITY=.65, NORMAL_UV=8., ROU_UV=4., COLOR_VAR_UV=2.,
               PATTERN_NORMAL_INTENSITY=0., SECOND_COLOR_INTENSITY=.7, ROU_MIN=.34)
    out['PumpPaintWorn'] = _mi('MI_PH_PumpPaintWorn', kp, kit, dict(BASE_COLOR=(.03, .1, .115, 1), SECOND_COLOR=(.05, .1, .1, 1)))
    out['Timber'] = _mi('MI_PH_PalletPaint', kp, dict(kit, DIRT_INTENSITY=.4), dict(BASE_COLOR=(.2, .12, .06, 1), SECOND_COLOR=(.24, .15, .08, 1)))
    out['KitSteel'] = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05')
    out['BayFloor'] = ue.load_asset('/Game/SciFi_Cliff/Materials/Tiled/MI_floor')
    out['Mesh'] = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05')
    lamp_parent = FD['materials'](False)['LampGreen'].get_editor_property('parent')
    out['Teal'] = _mi('MI_PH_TealSignal', lamp_parent, dict(Rate=0., Gain=4.5), dict(Col=(.12, .95, .8, 1)))
    return out


# ---- assembly overrides ----------------------------------------------------------------------------------------


def architecture(a):
    for x in PIL:
        pilaster(a, 'N', x)
    for key in PORTALS:
        portal_jambs(a, key)


def finishes(a):
    """Pass 2: layered walls and haunches on every stretch that is not a recess, niche, opening or jamb."""
    cuts = sorted([(x - PW - 4, x + PW + 4) for x in PIL] + [(x0, x1) for x0, x1, _ in REC.values()])
    x = XW + 470
    for c0, c1 in cuts:
        wall_layers(a, 'N', x, c0)
        x = c1
    wall_layers(a, 'N', x, XE)
    scuts = sorted([(p0 - JW, p1 + JW) for p0, p1 in PORTALS.values()] + [(SIDE[0] - 60, SIDE[1] + 60)] +
                   [(n0 - 6, n1 + 6) for n0, n1, _ in NICHES.values()])
    hcuts = sorted([(p0 - JW, p1 + JW) for p0, p1 in PORTALS.values()] + [(SIDE[0] - 60, SIDE[1] + 60)])
    for s0, s1 in SOUTH_SOLID:
        x = max(s0, XW + 470)
        for c0, c1 in scuts:
            if s0 < c1 and c0 < s1:
                wall_layers(a, 'S', x, min(c0, s1))
                x = max(x, c1)
        wall_layers(a, 'S', x, s1)
    x = XW + 470
    for c0, c1 in hcuts:
        hall_haunch(a, 'S', x, c0)
        x = c1
    hall_haunch(a, 'S', x, XE)
    for k, (x0, x1) in COF.items():
        coffer(a, x0, x1)
        coffer2(a, x0, x1)
    for k in REC:
        recess_lining(a, k)
    for k in NICHES:
        niche_lining(a, k)
    for key in PORTALS:
        portal_dress(a, key)
    end_wall(a)
    a.prism('Cast', 'y', YS, YN, [(XE, HAUNCH), (XE, CEIL), (XE - 160, CEIL)])
    side_portal(a)


# the Blue Fidelity route deck (BF_Floors_BlueRouteDecks) runs into the hall's west half: plates up to z 403.0, edge
# strip 403.4, from x 4600 to 7440. Overlays over it sit on the deck, the rest on the slab.
DECK_X1, DECK_TOP = 7440.0, 403.4


def floor_detail(a):
    """Drain channel along the north wall, inspection hatches; every overlay sits 0.5 cm or more over whatever floor
    is under it (the slab, or the route deck in the west half), so nothing z-fights or hides under the deck."""
    def runs(x0, x1):
        return [(x0, min(x1, DECK_X1), DECK_TOP), (max(x0, DECK_X1), x1, F)] if x0 < DECK_X1 < x1 else \
            [(x0, x1, DECK_TOP if x1 <= DECK_X1 else F)]
    for x0, x1, f in runs(XW + 470, XE - 10):
        a.box('Ink', x0, x1, YN - 60, YN - 30, f + .5, f + 1.0)
        a.box('KitSteel', x0, x1, YN - 62, YN - 60, f + .5, f + 1.6)
        a.box('KitSteel', x0, x1, YN - 30, YN - 28, f + .5, f + 1.6)
    for gx in range(int(XW + 480), int(XE - 20), 100):
        f = DECK_TOP if gx + 98 <= DECK_X1 else F
        if gx < DECK_X1 < gx + 98:
            continue                                   # the grate that would straddle the deck edge is left out
        a.box('Grille', gx, gx + 98, YN - 59, YN - 31, f + 1.0, f + 1.4)
    for hx, hy in ((6350, 3800), (8050, 4100), (9700, 3800)):
        f = DECK_TOP if hx + 60 <= DECK_X1 else F
        a.box('KitSteel', hx - 60, hx + 60, hy - 60, hy + 60, f + .5, f + 1.1)
        a.box('Ink', hx - 56, hx + 56, hy - 56, hy + 56, f + 1.1, f + 1.3)
        a.box('KitSteel', hx - 54, hx + 54, hy - 54, hy + 54, f + 1.3, f + 1.6)
        a.box('Yellow', hx - 10, hx + 10, hy + 40, hy + 46, f + 1.6, f + 1.8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                hexnut(a, (hx + sx * 48, hy + sy * 48, f + 1.6), 'z', 1.2, .4)


_recess_lining1 = recess_lining


def recess_lining(a, k):
    _recess_lining1(a, k)
    x0, x1, yb = REC[k]
    a.box('BayFloor', x0 + 3, x1 - 3, YN + 24, yb - 3, F + 1.5, F + 2.3)       # industrial floor over the old grille


def extra_groups(groups, fans):
    a = Asm('Shaft', (7550, 3000, 500))
    shaft(a)
    groups.append((a, True))
    c = Asm('Clutter', (8000, 3450, 450))
    clutter(c)
    groups.append((c, True))


def kit_fit(rec, label, path, x, y_back, yaw, face=1, scale=(1, 1, 1)):
    """Place a kit mesh standing on the floor with its back against y_back (face=+1: it stands in front of
    y_back toward +y)."""
    k = kit(rec, label, path, (x, y_back, F), yaw, scale)
    o, e = k.get_actor_bounds(False)
    k.set_actor_location(ue.Vector(k.get_actor_location().x + (x - o.x),
                                   k.get_actor_location().y + (y_back + face * e.y - o.y),
                                   k.get_actor_location().z + (F - (o.z - e.z))), False, False)
    return k


def kit_pieces2(rec, fm):
    kit_pieces(rec, fm)
    cl = '/Game/SciFi_Cliff/Meshes/Crates/'
    x0, x1, yb = NICHES['S3']
    kit_fit(rec, 'S3Crate1', cl + 'SM_crate_01', x0 + 410, yb + 4, 0)
    c = kit_fit(rec, 'S3Crate4', cl + 'SM_crate_04', x0 + 400, yb + 4, 0)
    c.set_actor_location(c.get_actor_location() + ue.Vector(0, 0, 96), False, False)
    x0, x1, yb = NICHES['S2']
    d = kit_fit(rec, 'S2Diag', KIT + 'PROP/COMPUTER/SM_COMPUTER_02', (x0 + x1) / 2, yb + 3, 0, scale=(.95, .95, .95))
    repaint(d, fm['ScreenGreen'])
    b = kit(rec, 'S2Box', KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_OPEN', ((x0 + x1) / 2, yb + 20, 800), yaw=180, roll=-90)
    SOLID['seat'](b, 'y', yb + 3.2, -1)              # upright on the niche lining (the pack models it lying down)


# ---- lights ------------------------------------------------------------------------------------------------------
TEAL = (110, 235, 210)


def lights2(rec):
    """Pass-1 lights minus the old link tap lamps, plus a distinct destination at each portal, cove washes under the
    south haunch, niche work lamps, the link bays and the descent to L0 shifting from hall blue to coolant teal."""
    lights(rec)
    labels = own()
    for key in LINKS:
        for ty in (2550.0, 2950.0):
            l = P + 'Tap%s%d' % (key, ty)
            if l in labels:
                eas.destroy_actor(labels[l])
                rec['spawned'].remove(l)
    for key, ty, wx, s, tag in TAPS:
        light(rec, ue.PointLight, 'Tap%s%d' % (key, ty), (wx + s * 75, ty, 660), (0, 0), (140, 255, 170), 1.2, 160)
    # portals: a downlight from each header onto the threshold, coloured by where it leads
    acc = {'WL': (190, 210, 255), 'ST': TEAL, 'EL': (190, 210, 255)}
    for key, (x0, x1) in PORTALS.items():
        light(rec, ue.RectLight, 'Portal' + key, ((x0 + x1) / 2, YS + 18, HEAD_Z - 8), (-90, 0), acc[key], 40 if key == 'ST' else 30,
              700, False, source_width=x1 - x0 - 60, source_height=16, barn_door_angle=60, barn_door_length=10)
    # cove washes along the south haunch (one per run of cove)
    for x0, x1 in ((6900.0, 7200.0), (7900.0, 8100.0), (9260.0, XE)):
        # the east run sits over the core-access passage: shadowed, so it does not light that passage through the wall
        light(rec, ue.RectLight, 'Cove%d' % x0, ((x0 + x1) / 2, YS + 9, HAUNCH - 6), (-90, 0), STEEL, 10, 500, x0 == 9260.0,
              source_width=x1 - x0 - 20, source_height=4)
    # niches
    for k, col, cd in (('S1', WARM, 12), ('S2', (150, 255, 190), 8), ('S3', STEEL, 10)):
        x0, x1, yb = NICHES[k]
        light(rec, ue.PointLight, 'Niche' + k, ((x0 + x1) / 2, YS - 30, NICHE_TOP - 40), (0, 0), col, cd, 320)
    # link wall bays: a low wash in each
    for (key, w), bays in LBAYS.items():
        wx, s = _wall_of((key, w))
        for i, (b0, b1) in enumerate(bays):
            light(rec, ue.PointLight, 'LBay%s%s%d' % (key, w, i), (wx - s * 30, (b0 + b1) / 2, LBAY_TOP - 40), (0, 0),
                  (150, 200, 255) if key == 'W' else TEAL, 4, 280)
    # descent: blue at the top, teal toward L0, and the lintel downlight that marks the way out at the foot
    for k, (yy, col) in enumerate(((3250.0, (150, 200, 255)), (2950.0, (130, 215, 240)), (2650.0, TEAL))):
        light(rec, ue.PointLight, 'Shaft%d' % k, (7550, yy, soffit_z(yy) - 60), (0, 0), col, 9, 650)
    light(rec, ue.SpotLight, 'ShaftFoot', (7550, 2540, 290), (-80, -90), TEAL, 30, 600, False,
          inner_cone_angle=30., outer_cone_angle=55.)


def rebake_in_place(name='Finishes', fn=None, origin=(7800, 4000, 800)):
    """Rebuild one baked group (SM_PH_<name>) into its existing asset: the placed actor, its transform, its collision
    profile and the level are left alone, and materials come from the asset's own slots. Complex-as-simple collision
    follows the new render mesh. Returns (triangles before, triangles after)."""
    fn = fn or globals()[name.lower()]
    path = MESH_DIR + '/SM_PH_' + name
    sm = ue.load_asset(path)
    assert sm, path
    slots = {str(s.material_slot_name): s.material_interface for s in sm.get_editor_property('static_materials')}
    a = Asm(name, origin)
    fn(a)
    missing = [k for k in a.parts if k not in slots]
    assert not missing, missing
    mesh = ue.DynamicMesh()
    for index, (key, (verts, norms, uvs, tris)) in enumerate(a.parts.items()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs, triangles=tris), index)
    before = sm.get_num_triangles(0)
    opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False, enable_recompute_tangents=True,
                                                   replace_materials=True, new_materials=[slots[k] for k in a.parts])
    _, outcome = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD(), False)
    assert outcome == ue.GeometryScriptOutcomePins.SUCCESS, str(outcome)
    sm.set_editor_property('static_materials', [ue.StaticMaterial(material_interface=slots[k], material_slot_name=k) for k in a.parts])
    assert db.save_loaded_asset(sm)
    return before, sm.get_num_triangles(0)
