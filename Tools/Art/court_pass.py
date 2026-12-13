"""Court pass: the Induction midfield as one engineered geothermal distribution court.

Works only in /Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CourtPass (a copy of the approved midfield
structures level; the milestone copy is Lvl_BRInduction_Milestone_Midfield). Run it again to rebuild.

The idea. The launch table is the well head of the induction plant. Heat is drawn up from the two
side channels, gathered at the well and sent out along two distribution mains to the base gates.
Everything on the floor says that:
  * Well head (ball platform): a 32-sided cast drum with steel vent pilasters, a brass band, a steel
    coping with a heat line, a tread-plate deck and a steel iris round the ball. A single team light
    faces each base.
  * Well apron: radial precast paving, a dark collar and a brass ring round the drum.
  * Distribution mains: barred service trenches with a heat bed, from the well to each canyon gate,
    and feeders from the well to each side channel. Branches run to the two valve chests.
  * Court field: 5 m precast panels in three close tones, a graphite lip band at each channel edge, a
    graphite threshold band with a team stripe in front of each base, team chevrons along each main.
  * Side channels: lined cast retaining walls with pilasters behind every stepping stone, a heat
    main on brackets, a glowing heat bed at the hazard surface and an outer weir wall.
  * Stepping stones: cast caissons with a steel rim and tread-plate top.
  * Cover: the two valve chests and the two exchanger units, detailed inside their collision boxes.

Gameplay envelope: every collision box stays exactly as it is. Blockout that is replaced is only made
invisible. The floor, rims and tops are flush with the collision surfaces; nothing new stands proud of
a walkable surface by more than a centimetre, and everything new has no collision.
"""
import importlib
import math
import sys

sys.path.insert(0, r'C:/Dev/BombingRun/Tools/Art')
import induction_kit as K  # noqa: E402
importlib.reload(K)

import unreal as ue  # noqa: E402

MAP = 'Lvl_BRInduction_CourtPass'
ASSETS = '/Game/BombingRun/Induction/Court'
P = K.Pass(MAP, ASSETS, 'Prototype/Court', 'CourtPass', 'Court_')
Asm = K.Asm

# ---- materials -------------------------------------------------------------------------------------
RELAY = '/Game/BombingRun/Induction/Surfaces/MI_RelayCast'
FOUNDRY = '/Game/BombingRun/Materials/Foundry/M_BRFoundry'
TILED_METAL = '/Game/SciFi_Cliff/Materials/Tiled/MI_metal'
CORR = '/Game/Fab/Megascans/Surfaces/Corrugated_Metal_Sheet_vlxldfs/Raw/vlxldfs_tier_0/Textures/T_vlxldfs_8k_'


def court_materials():
    m = {}
    for key, tint, tile in (('CastA', (0.80, 0.84, 0.88), 470.0),
                            ('CastB', (0.72, 0.76, 0.80), 560.0),
                            ('CastC', (0.86, 0.88, 0.90), 520.0)):
        m[key] = K.make_mi(ASSETS, 'MI_Court' + key, RELAY, scalars={'FloorTile': tile, 'WallTile': tile},
                           vectors={'FloorTint': tint, 'WallTint': tint})
    m['TeamR'] = K.make_mi(ASSETS, 'MI_PaintRed', TILED_METAL,
                           vectors={'Base Color': (0.30, 0.025, 0.02)}, scalars={'Global_roughness': 0.5})
    m['Heat'] = K.ue.load_asset('/Game/BombingRun/Induction/Materials/MI_Heat')
    m['TeamB'] = K.ue.load_asset('/Game/BombingRun/Induction/Materials/MI_Cobalt')
    m['Corr'] = K.make_mi(ASSETS, 'MI_Corrugated', FOUNDRY,
                          scalars={'WallTile': 180.0, 'FloorTile': 180.0, 'WearAmount': 0.0, 'TopThreshold': 0.6,
                                   'WallMetalBias': 0.0, 'FloorMetalBias': 0.0},
                          vectors={'WallTint': (0.55, 0.58, 0.60), 'FloorTint': (0.55, 0.58, 0.60),
                                   'WallRoughMask': (0, 1, 0), 'WallMetalMask': (0, 0, 1),
                                   'FloorRoughMask': (0, 1, 0), 'FloorMetalMask': (0, 0, 1)},
                          textures={'WallColor': CORR + 'B', 'WallNormal': CORR + 'N', 'WallRough': CORR + 'ORM',
                                    'FloorColor': CORR + 'B', 'FloorNormal': CORR + 'N', 'FloorRough': CORR + 'ORM'})
    return m


K.load_mats(court_materials())

# ---- the court plan (world coordinates; blue base at +x) -----------------------------------------
CX0, CX1 = -4600.0, 5300.0      # the court slab blockout (Block_15) spans this in x
CY = 3500.0                     # court edge at each side channel
GATE = 3600.0                   # gate fronts / canyon mouths
CANYON = 300.0                  # canyon mouth half width
APRON = 1500.0                  # well apron half size
WELL = 875.0                    # ball platform radius (collision)
COLLAR, BRASS = 1150.0, 1166.0
TW = 60.0                       # trench half width
LIP = 120.0                     # graphite lip band at each channel edge
THR0, THR1 = 3380.0, 3600.0     # threshold band in front of each base
CHEST = (1290.0, 1730.0, 370.0, 950.0, 496.0)   # blue-frame valve chest box
EXCH = (2800.0, 3300.0, 2500.0, 3000.0, 400.0)  # blue-frame exchanger box
STONES = (0.0, 1600.0, -1600.0, 3300.0, -3300.0)
SY, SR = 4000.0, 250.0
BED = -600.0                    # hazard surface (top of the side pit kill zones)


def both(r):
    return [r, K.mirror_rect(r)]


MAIN = (BRASS, GATE, -TW, TW)
FEED = (-TW, TW, BRASS, CY)
BRANCH = (1450.0, 1570.0, TW, CHEST[2])
CUTS = ([(-APRON, APRON, -APRON, APRON)] + both((APRON, GATE, -TW, TW)) + both((-TW, TW, APRON, CY))
        + both(BRANCH) + both((-6000.0, 6000.0, CY - LIP, CY)) + both((THR0, THR1, -CY, CY))
        + both((GATE, 6000.0, -CANYON, CANYON)))


# ---- floor -----------------------------------------------------------------------------------------
def court_floor():
    a = Asm('CourtField', (0.0, 0.0, 0.0), team='auto')
    # Dark bed under every joint, so the joints read as real gaps.
    a.box('Ink', CX0, CX1, -CY, CY, -12.0, -5.5)
    xs = [CX0] + [x for x in range(-4500, 5300, 500)] + [CX1]
    ys = [-CY] + [y for y in range(-3000, 3500, 500)] + [CY]
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            for r in K.subtract_all([(x0, x1, y0, y1)], CUTS):
                h = K.hashf(i, j)
                mat = 'CastA' if h < .5 else ('CastB' if h < .78 else 'CastC')
                a.rect_slab(mat, r[0], r[1], r[2], r[3], -6.0, 0.0)
    # Graphite lip bands at both channel edges, jointed every 1 m, cut by the feeders.
    for y0, y1 in ((CY - LIP, CY), (-CY, -CY + LIP)):
        x = CX0
        while x < CX1:
            for r in K.subtract_all([(x, min(x + 100.0, CX1), y0, y1)], both(FEED)):
                a.rect_slab('Graphite', r[0], r[1], r[2], r[3], -6.0, 0.0)
            x += 100.0
    # Threshold bands in front of each base: graphite, jointed every 1 m, with a team stripe.
    for s in (1, -1):
        y = -CY + LIP
        while y < CY - LIP:
            for r in K.subtract_all([(THR0 + 16.0, THR1, y, min(y + 100.0, CY - LIP))], both((GATE - 300, 6000.0, -CANYON, CANYON))):
                rr = (r[0], r[1], r[2], r[3]) if s > 0 else K.mirror_rect(r)
                a.rect_slab('Graphite', rr[0], rr[1], rr[2], rr[3], -6.0, 0.0)
            y += 100.0
        for r in K.subtract_all([(THR0, THR0 + 16.0, -CY + LIP, CY - LIP)], [(0, 9999, -CANYON, CANYON)]):
            rr = r if s > 0 else K.mirror_rect(r)
            a.rect_slab('Team', rr[0], rr[1], rr[2], rr[3], -6.0, 0.0, gap=0.5, bevel=0.5)
    # Steel nosing angles on both channel edges, lapping 6 cm over the wall face.
    for s in (1, -1):
        a.box('Trim', CX0, CX1, *sorted((s * (CY - 6.0), s * (CY + 6.0))), -10.0, 0.0)
    P.bake(a)


def apron():
    """Radial paving round the well: dark collar, brass ring, cast outer paving to the square edge"""
    a = Asm('WellApron', (0.0, 0.0, 0.0))
    step = 11.25
    for k in range(32):
        a0, a1 = (k - .5) * step, (k + .5) * step
        a.ring_seg('Graphite', 0, 0, WELL, COLLAR, a0, a1, -6.0, 0.0, gap=0.75)
        a.ring_seg('Brass', 0, 0, COLLAR, BRASS, a0, a1, -6.0, 0.0, gap=0.0)
        half = math.radians(step) / 2.0
        inner = [K.chord_pt(0, 0, BRASS, a0, half), K.chord_pt(0, 0, BRASS, a1, half)]

        def sq(deg):
            c, s = K.dirv(deg)
            t = APRON / max(abs(c), abs(s))
            return (c * t, s * t)
        outer = [sq(a1)]
        for corner in (45.0, 135.0, 225.0, 315.0, -45.0, -135.0):
            if a0 < corner < a1:
                c, s = K.dirv(corner)
                outer.append((APRON * (1 if c > 0 else -1), APRON * (1 if s > 0 else -1)))
        outer.append(sq(a0))
        poly = inner + outer
        pieces = [poly]
        if k in (0, 16):
            pieces = [K.clip(poly, 0, 1, -TW), K.clip(poly, 0, -1, -TW)]
        elif k in (8, 24):
            pieces = [K.clip(poly, 1, 0, -TW), K.clip(poly, -1, 0, -TW)]
        for p in pieces:
            if p:
                a.slab('CastA' if k % 2 else 'CastC', p, -6.0, 0.0)
    P.bake(a)


def trench(a, x0, x1, y0, y1, along_x=True):
    """A barred service trench, flush with the floor: steel lips, steel bars every 60 cm and a
    glowing heat bed 9 cm down"""
    a.box('HotSeam', x0, x1, y0, y1, -12.0, -9.0)
    if along_x:
        a.box('Ink', x0, x1, y0, y0 + 3.0, -12.0, -3.0)
        a.box('Ink', x0, x1, y1 - 3.0, y1, -12.0, -3.0)
        a.box('Trim', x0, x1, y0, y0 + 5.0, -4.0, 0.0)
        a.box('Trim', x0, x1, y1 - 5.0, y1, -4.0, 0.0)
        x = x0 + 15.0
        while x + 30.0 < x1 - 5.0:
            a.box('Trim', x, x + 30.0, y0 + 5.0, y1 - 5.0, -4.0, 0.0)
            x += 60.0
        a.box('Trim', x0, x0 + 6.0, y0, y1, -12.0, 0.0)
        a.box('Trim', x1 - 6.0, x1, y0, y1, -12.0, 0.0)
    else:
        a.box('Ink', x0, x0 + 3.0, y0, y1, -12.0, -3.0)
        a.box('Ink', x1 - 3.0, x1, y0, y1, -12.0, -3.0)
        a.box('Trim', x0, x0 + 5.0, y0, y1, -4.0, 0.0)
        a.box('Trim', x1 - 5.0, x1, y0, y1, -4.0, 0.0)
        y = y0 + 15.0
        while y + 30.0 < y1 - 5.0:
            a.box('Trim', x0 + 5.0, x1 - 5.0, y, y + 30.0, -4.0, 0.0)
            y += 60.0
        a.box('Trim', x0, x1, y0, y0 + 6.0, -12.0, 0.0)
        a.box('Trim', x0, x1, y1 - 6.0, y1, -12.0, 0.0)


def mains():
    for mir in (False, True):
        a = Asm('Mains_' + ('R' if mir else 'B'), (0.0, 0.0, 0.0), mir=mir)
        trench(a, MAIN[0], MAIN[1], MAIN[2], MAIN[3], along_x=True)
        trench(a, FEED[0], FEED[1], FEED[2], FEED[3] - 6.0, along_x=False)
        trench(a, BRANCH[0], BRANCH[1], BRANCH[2], BRANCH[3], along_x=False)
        # Team chevrons on the field either side of the main, pointing to this side's gate.
        for x in (2050.0, 2400.0, 2750.0):
            for s in (1, -1):
                poly = [(x, s * 320.0), (x + 60.0, s * 320.0), (x + 60.0 + 190.0, s * 100.0), (x + 190.0, s * 100.0)]
                a.prism('Team', poly, -1.0, 0.35)
        P.bake(a)


def footings():
    """Cast base plates round the relay piers, laid on the paving"""
    for mir in (False, True):
        a = Asm('PierFooting_' + ('R' if mir else 'B'), (1300.0, -2500.0, 0.0), mir=mir)
        a.ring('Graphite', 1300.0, -2500.0, 250.0, 400.0, 0.0, 0.8, n=24, turn=0.0, gap=0.6)
        a.ring('Brass', 1300.0, -2500.0, 400.0, 410.0, 0.0, 0.9, n=24, turn=0.0)
        a.ring('Ink', 1300.0, -2500.0, 410.0, 418.0, 0.0, 0.5, n=24, turn=0.0)
        P.bake(a)


# ---- well head (ball platform) ----------------------------------------------------------------------
def well_head():
    a = Asm('WellHead', (0.0, 0.0, 0.0), team='auto')
    step = 11.25
    a.ring('Ink', 0, 0, 0.0, WELL - 12.0, 0.0, 244.0)                     # core and shadow plinth
    for k in range(32):
        a0, a1 = (k - .5) * step, (k + .5) * step
        pil = k % 4 == 0
        a.ring_seg('Steel' if pil else 'CastC', 0, 0, WELL - 45.0, WELL, a0, a1, 10.0, 232.0, gap=1.2)
        if pil:
            for z in (58.0, 96.0, 134.0, 172.0):
                a.ring_seg('Ink', 0, 0, WELL - 2.0, WELL + 0.8, a0 + 2.0, a1 - 2.0, z, z + 12.0)
        if k in (0, 16):
            # One team light per base, on the pilaster facing that base's gate.
            a.ring_seg('Glow', 0, 0, WELL, WELL + 1.0, -0.45 + k * step, 0.45 + k * step, 40.0, 200.0)
    a.ring('Brass', 0, 0, WELL - 2.0, WELL + 1.0, 196.0, 206.0, skip=(0, 4, 8, 12, 16, 20, 24, 28))
    # Coping: steel nosing ring wrapping the top arris, an ink slot with a heat line inside it.
    a.ring('Trim', 0, 0, 820.0, WELL + 2.0, 232.0, 250.0)
    a.ring('Ink', 0, 0, 806.0, 820.0, 240.0, 249.4)
    a.ring('HotSeam', 0, 0, 810.0, 816.0, 240.0, 249.6)
    # Tread-plate deck in sixteen leaves, brass ring, dark iris with steel blades round the ball.
    a.ring('Walk', 0, 0, 520.0, 806.0, 240.0, 250.0, n=16, turn=-11.25, gap=1.0)
    a.ring('Brass', 0, 0, 500.0, 520.0, 240.0, 250.0)
    a.ring('Ink', 0, 0, 0.0, 500.0, 236.0, 248.6)
    for k in range(8):
        a.ring_seg('Steel', 0, 0, 150.0, 480.0, k * 45.0 + 8.0, k * 45.0 + 37.0, 244.0, 249.8)
    a.ring('Lamp', 0, 0, 104.0, 124.0, 240.0, 249.4)
    a.ring('Trim', 0, 0, 124.0, 150.0, 240.0, 249.8)
    # Team arrows on the deck, pointing to each gate.
    for s in (1, -1):
        a.prism('Team', [(s * 600.0, 70.0), (s * 600.0, -70.0), (s * 770.0, 0.0)], 248.0, 250.35)
    P.bake(a)


# ---- side channels -----------------------------------------------------------------------------------
def channel(mir):
    side = 'S' if mir else 'N'
    a = Asm('Channel_' + side, (0.0, 4000.0, -600.0), mir=mir)
    X0, X1 = -5300.0, 5300.0
    W = CY  # wall face
    # Backing so no joint ever shows the void behind, then the cast cladding in 8 m bays.
    a.box('Graphite', X0, X1, W - 40.0, W + 1.0, BED - 30.0, -10.0)
    bays = [X0] + list(range(-4800, 5300, 800)) + [X1]
    for x0, x1 in zip(bays, bays[1:]):
        a.box('Cast', x0 + .75, x1 - .75, W, W + 5.0, BED + 130.0, -40.0)
        a.box('Graphite', x0 + .75, x1 - .75, W, W + 9.0, BED, BED + 128.0)
    a.box('Ink', X0, X1, W, W + 2.0, -40.0, -30.0)
    a.box('Cast', X0, X1, W, W + 4.0, -30.0, -10.0)
    a.box('Heat', X0, X1, W, W + 11.0, BED - 2.0, BED + 3.0)
    # Pilasters behind every stepping stone, with a steel cap.
    for sx in STONES:
        a.chamfer_post('Cast', sx - 100.0, sx + 100.0, W, W + 40.0, BED, -62.0, 6.0)
        a.box('Steel', sx - 104.0, sx + 104.0, W, W + 44.0, -62.0, -50.0)
        a.box('Heat', sx - 104.0, sx + 104.0, W, W + 50.0, BED - 2.0, BED + 3.0)
    # Heat main on brackets every 4 m.
    bx = X0 + 200.0
    while bx < X1:
        if all(abs(bx - sx) > 160.0 for sx in STONES):
            a.box('Steel', bx - 6.0, bx + 6.0, W, W + 100.0, -372.0, -358.0)
            a.box('Steel', bx - 14.0, bx + 14.0, W, W + 3.0, -385.0, -345.0)
        bx += 400.0
    # Heat bed at the hazard surface, and the outer weir wall that closes the channel.
    a.box('Ember', X0, X1, W, 4560.0, BED - 20.0, BED)
    # Glowing fissures in the crust: wandering cracks along the channel, so the bed reads as hot.
    for n, y in enumerate((3620.0, 3810.0, 4180.0, 4380.0)):
        x, yy = X0, y
        while x < X1:
            ln = 120.0 + 260.0 * K.hashf(n, int(x), 1)
            dy = (K.hashf(n, int(x), 2) - .5) * 90.0
            ny = min(4470.0, max(3530.0, yy + dy))
            w = 3.0 + 6.0 * K.hashf(n, int(x), 3)
            if K.hashf(n, int(x), 4) > .18:
                a.prism('Heat', [(x, yy - w), (x + ln, ny - w), (x + ln, ny + w), (x, yy + w)], BED - 1.0, BED + 0.6)
            x, yy = x + ln, ny
    a.box('Cast', X0, X1, 4500.0, 4560.0, -1500.0, -560.0)
    a.box('Trim', X0, X1, 4496.0, 4564.0, -560.0, -552.0)
    for x0, x1 in zip(bays, bays[1:]):
        a.box('Ink', x0 - .75, x0 + .75, 4499.0, 4500.0, BED, -560.0)
    P.bake(a)
    # The pipe itself: Sci-Fi Cliff pipe segments.
    x, i = X0 + 20.0, 0
    while x < X1 - 40.0:
        ln = min(960.0, X1 - 20.0 - x)
        P.kit('HeatMain_%s_%02d' % (side, i), K.CL + 'Pipes/SM_pipe_02', (x, W + 66.0 + 4.0, -330.0), yaw=-90,
              scale=(.42, ln / 481.0, .42), mir=mir)
        x += ln + 8.0
        i += 1
    # A warm glow off the heat bed onto the walls and stones.
    for lx in (-4000.0, -2400.0, -800.0, 800.0, 2400.0, 4000.0):
        P.light('ChannelGlow_%s_%d' % (side, lx), (lx, 4000.0, -430.0), 2600.0, 1500.0, (255, 120, 45),
                shadows=False, mir=mir)


def stones(mir):
    side = 'S' if mir else 'N'
    a = Asm('Stones_' + side, (0.0, SY, -300.0), mir=mir)
    for sx in STONES:
        a.lathe('Graphite', sx, SY, [(BED - 40.0, 236.0), (-120.0, 236.0)])
        for z in (-480.0, -360.0, -240.0):
            a.lathe('Ink', sx, SY, [(z, 238.0), (z + 4.0, 238.0)])
        a.lathe('Heat', sx, SY, [(BED - 4.0, 240.0), (BED + 3.0, 240.0)])
        a.lathe('Cast', sx, SY, [(-124.0, 246.0), (-24.0, 246.0)])
        a.lathe('Ink', sx, SY, [(-24.0, 240.0), (-14.0, 240.0)])
        a.ring('Trim', sx, SY, 232.0, SR, -14.0, 0.0)
        a.ring('CastC', sx, SY, 0.0, 232.0, -8.0, 0.0)
        a.box('Ink', sx - 232.0, sx + 232.0, SY - .8, SY + .8, -8.0, 0.15)
        a.box('Ink', sx - .8, sx + .8, SY - 232.0, SY + 232.0, -8.0, 0.15)
        a.ring('Brass', sx, SY, 0.0, 24.0, -7.0, 0.3)
    P.bake(a)


# ---- cover ------------------------------------------------------------------------------------------
def valve_chest(mir):
    x0, x1, y0, y1, zt = CHEST
    a = Asm('ValveChest_' + ('R' if mir else 'B'), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), mir=mir)
    a.chamfer_block('Graphite', x0, x1, y0, y1, 0.0, 36.0, 8.0, top=3.0)
    a.box('Ink', x0 + 6, x1 - 6, y0 + 6, y1 - 6, 36.0, 46.0)
    a.chamfer_block('CastC', x0 + 2, x1 - 2, y0 + 2, y1 - 2, 46.0, 404.0, 12.0)
    # Heat-exchanger fins on the two short faces, valve bays on the two long faces.
    for fy, d in ((y0 + 2, -1), (y1 - 2, 1)):
        x = x0 + 60.0
        while x < x1 - 50.0:
            a.box('Ink', x, x + 8.0, *sorted((fy, fy + d * 0.8)), 80.0, 370.0)
            x += 40.0
    for fx, d in ((x0 + 2, -1), (x1 - 2, 1)):
        xa, xb = sorted((fx, fx + d * 0.6))
        a.box('Graphite', xa, xb, y0 + 110.0, y1 - 110.0, 110.0, 350.0)
        xa, xb = sorted((fx, fx + d * 1.4))
        for zz in ((104.0, 110.0), (350.0, 356.0)):
            a.box('Trim', xa, xb, y0 + 104.0, y1 - 104.0, zz[0], zz[1])
        for yy in ((y0 + 104.0, y0 + 110.0), (y1 - 110.0, y1 - 104.0)):
            a.box('Trim', xa, xb, yy[0], yy[1], 104.0, 356.0)
    for zz in (300.0,):
        a.box('Brass', x0 + 1.5, x1 - 1.5, y0 + 14, y1 - 14, zz, zz + 10.0)
        a.box('Brass', x0 + 14, x1 - 14, y0 + 1.5, y1 - 1.5, zz, zz + 10.0)
    a.box('Ink', x0 + 8, x1 - 8, y0 + 8, y1 - 8, 404.0, 414.0)
    a.chamfer_block('Trim', x0, x1, y0, y1, 414.0, zt - 8.0, 10.0)
    a.chamfer_block('Steel', x0 + 1, x1 - 1, y0 + 1, y1 - 1, zt - 8.0, zt, 10.0, top=1.5)
    a.box('Ink', x0 + 120, x1 - 120, y0 + 160, y1 - 160, zt - 1.0, zt + 0.3)
    P.bake(a)
    cx = x0 + 0.3
    for py in (y0 + 200.0, y1 - 200.0):
        P.kit('ChestPanel_%s_%d' % ('R' if mir else 'B', py), K.MB + 'PROP/OTHERS/SM_PANEL_01',
              (cx, py, 230.0), yaw=90.0, mir=mir)


def exchanger(mir):
    x0, x1, y0, y1, zt = EXCH
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a = Asm('Exchanger_' + ('R' if mir else 'B'), (cx, cy, 0.0), mir=mir)
    a.chamfer_block('Graphite', x0, x1, y0, y1, 0.0, 30.0, 6.0, top=3.0)
    a.box('Ink', x0 + 6, x1 - 6, y0 + 6, y1 - 6, 30.0, 40.0)
    a.box('Corr', x0 + 8, x1 - 8, y0 + 8, y1 - 8, 40.0, 330.0)
    for px, py in ((x0, y0), (x1 - 24, y0), (x0, y1 - 24), (x1 - 24, y1 - 24)):
        a.chamfer_post('Steel', px, px + 24, py, py + 24, 30.0, 344.0, 4.0)
    for z in (40.0, 182.0, 318.0):
        a.box('Steel', x0 + 2, x1 - 2, y0 + 2, y1 - 2, z, z + 12.0)
    a.box('Steel', x0, x1, y0, y1, 330.0, 344.0)
    a.box('Ink', x0 + 4, x1 - 4, y0 + 4, y1 - 4, 344.0, 352.0)
    # Cast cap with two square fan wells; each well has a round steel shroud and six blades.
    cells = [(cx - 235.0, cx - 15.0, cy - 110.0, cy + 110.0), (cx + 15.0, cx + 235.0, cy - 110.0, cy + 110.0)]
    for r in K.subtract_all([(x0, x1, y0, y1)], cells):
        a.box('Cast', r[0], r[1], r[2], r[3], 352.0, zt)
    for c in cells:
        fx, fy = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
        a.box('Ink', c[0], c[1], c[2], c[3], 352.0, 378.0)
        a.ring('Steel', fx, fy, 100.0, 110.0, 378.0, zt - 0.5, n=24)
        for k in range(6):
            a.ring_seg('Trim', fx, fy, 16.0, 96.0, k * 60.0, k * 60.0 + 24.0, 384.0, 388.0)
        a.ring('Brass', fx, fy, 0.0, 16.0, 380.0, 390.0, n=12)
    P.bake(a)
    P.kit('ExchPanel_%s' % ('R' if mir else 'B'), K.MB + 'PROP/OTHERS/SM_PANEL_01', (cx, y0 + 7.0, 200.0),
          yaw=0.0, mir=mir)


# ---- shared art and blockout this pass takes over ------------------------------------------------
HIDE = ['Block_15', 'CentrePlatform', 'Study_ValveChest-1', 'Study_ValveChest1', 'Block_65', 'Block_95',
        'Blue_SteppingStone_-1600', 'Blue_SteppingStone_0', 'Blue_SteppingStone_1600',
        'Red_SteppingStone_-1600', 'Red_SteppingStone_0', 'Red_SteppingStone_1600',
        'Study_Stepping-1_-1760', 'Study_Stepping-1_1760', 'Study_Stepping1_-1760', 'Study_Stepping1_1760',
        'Induction_LaunchTable', 'Mid_FlankKept']


def hide_hazard_sheets():
    for lab in ('Blue_SidePit', 'Red_SidePit'):
        act = P.find(lab)
        for c in act.get_components_by_class(ue.StaticMeshComponent):
            c.modify()
            c.set_visibility(False)


def build():
    P.clear()
    report = {}
    report['apron'] = P.keep_parts('Mid_ApronKept', 'ApronTall', lambda x0, x1, y0, y1, z0, z1: z1 > 6.0)
    # the piers, plinth and lintel round the balcony bays stand proud of the blockout wall: they collide as their own
    # triangles (Collision/exterior_fit.py, 2026-12-13)
    import os
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['Court_ApronTall'], save=False)

    def relays(x0, x1, y0, y1, z0, z1):
        xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
        if abs(yc) > 4600:
            return False          # catwalk rail pieces: the catwalk has its own rails now
        if 1240 < abs(xc) < 1780 and 320 < abs(yc) < 1000:
            return False          # the old valve chest dressing
        return True
    report['relays'] = P.keep_parts('Study_CourtRelays', 'CourtRelaysKept', relays)
    P.hide_visual(HIDE)
    hide_hazard_sheets()
    court_floor()
    apron()
    mains()
    footings()
    well_head()
    for mir in (False, True):
        channel(mir)
        stones(mir)
        valve_chest(mir)
        exchanger(mir)
    assert K.les.save_current_level()
    return report


REPORT = build()
