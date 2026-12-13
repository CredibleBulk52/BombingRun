"""L4-B busbar links and L4-C Pump Hall (blue base, Induction).

Works in /Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity. Never touches the Lvl_BRInduction_SpatialArt sublevel.
Milestone before this pass: Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreLinksPumpHall.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/PumpHall/pump_hall.py', init_globals={'STAGES': ['carve', 'build']})

Stages
  carve    split the collision blocks: open three machinery recesses in the pump hall's north wall and a coffer in
           each bay's ceiling. The recesses are open to players (decision b2 of the collision pass; their guard
           planes are no longer made). Walls, door openings and the floor keep their places; the bay ceilings move
           up (1200 -> 1500).
  Collision: architecture, beams, rack, finishes, machinery, links, shaft and clutter are baked with their own
           triangles as collision and every kit piece is placed solid (Tools/Art/Collision/solid.py), so a rebuild
           recreates it all. Floor overlays, fan rotors, text and lights have none.
  build    hide the old side-corridor dressing and lights, bake the new architecture and machinery, place kit
           pieces, signage and lights (re-runnable: clears its own previous build first)
  revert   undo build and carve, restoring every block, actor and light to its recorded state

Plan (world cm, floor z 400, old ceiling 1200, roof slab 1200..2000)
  L4-C pump hall  x 5300..10300, y 3500 (south wall) .. 4500 (north wall). Three bays split by cast pilasters and
                  ceiling beams: C1 intake pumps (x 5800..7210), C2 heat exchange (7290..8830), C3 valve gallery
                  (8910..10300). Light runs cool steel-blue at the D3 end and warms toward the core side entry.
  L4-B links      west x 5800..6800 and east x 8200..8600, y 1900..3500: busbar crossings under a dropped soffit
                  (z 1040) in the middle of each link; both ends keep the full 8 m opening.
  Kept as is      the D3 vestibule (Induction_SideHallIntake), the L0-D stair (x 7300..7800) up to its top landing,
                  the blue route glow on the north wall and every gameplay marker.
"""
import json
import math
import os
import runpy
import traceback
from pathlib import Path

import unreal as ue

HERE = Path(__file__).parent
TH_DIR = HERE.parent / 'TransformerHall'
LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
MESH_DIR = '/Game/BombingRun/Induction/PumpHall'
RECORD = str(HERE / 'record.json')
OUT = 'C:/Dev/BombingRun/Saved/pump_hall_out.txt'
FOLDER = 'Induction/PumpHall'
P = 'PH_'
KIT = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
TH = runpy.run_path(str(TH_DIR / 'transformer_hall.py'), init_globals={'STAGES': []})
FD = runpy.run_path(str(TH_DIR / 'fidelity.py'))
Asm, subtract, MATS, amber = TH['Asm'], TH['subtract'], TH['MATS'], TH['amber']
SOLID = TH['SOLID']                       # Tools/Art/Collision/solid.py: collision that rebuilds with the art
BEAM_LIFT = 90.0                          # decision a1 (collision pass): the beams sit in slots cut into the ceiling slab
lathe, tube, ring, disk, obox, quad, screen = (FD[k] for k in ('lathe', 'tube', 'ring', 'disk', 'obox', 'quad', 'screen'))
insulator, polyline_tube, bolt_ring, bolt_row = FD['insulator'], FD['polyline_tube'], FD['bolt_ring'], FD['bolt_row']
add3, mul3 = FD['add'], FD['mul']

# ---- the envelope ----------------------------------------------------------------------------------
F, CEIL, COFFER = 400.0, 1200.0, 1500.0
YS, YN = 3500.0, 4500.0                   # pump hall south and north wall planes
XW, XE = 5300.0, 10300.0                  # D3 face and the east end wall
PIL = [5760.0, 7250.0, 8870.0]            # bay boundaries (pilasters and beams)
PW = 40.0                                 # pilaster half width
BAYS = [('C1', 5800.0, 7210.0), ('C2', 7290.0, 8830.0), ('C3', 8910.0, XE)]
REC = {'C1': (5950.0, 7060.0, 4800.0), 'C2': (7450.0, 8700.0, 4760.0), 'C3': (9080.0, 10140.0, 4760.0)}
RHEAD = 980.0                             # recess head
COF = {k: (x0 + 90, x1 - 90 if k != 'C3' else x1 - 160) for k, x0, x1 in BAYS}
CY0, CY1 = 3700.0, 4300.0                 # coffer y range
LINKS = {'W': (5800.0, 6800.0), 'E': (8200.0, 8600.0)}
LY0, LY1 = 1900.0, 3500.0                 # link span (hall north wall to pump hall south wall)
SOF = (2250.0, 3250.0, 1120.0)            # dropped soffit y range and underside (visual only: jumps keep the 1200 ceiling)
DZ = 80.0                                 # busbar run lift that goes with the soffit
SIDE = (8900.0, 9200.0)                   # side entry gap in the south wall
STAIR = (7300.0, 7800.0)                  # L0-D stair arrives here (left alone)
SOUTH_SOLID = [(XW, 5800.0), (6800.0, 7300.0), (7800.0, 8200.0), (8600.0, 8900.0), (9200.0, XE)]

CARVES = [('rec_' + k, (x0, x1, YN, yb, F, RHEAD)) for k, (x0, x1, yb) in REC.items()] + \
         [('cof_' + k, (x0, x1, CY0, CY1, CEIL, COFFER)) for k, (x0, x1) in COF.items()]
CARVE_BLOCKS = ['Block_206', 'Block_269', 'Block_265', 'Block_270', 'Block_267', 'Block_271', 'Block_266',
                'Block_272', 'Block_268', 'Block_273']
GUARDS = {'Guard_' + k: (x0, x1, YN, YN + 20, F, RHEAD) for k, (x0, x1, yb) in REC.items()}
OLD_ART = ['Induction_SideHallGallery', 'Induction_SideHallTransfer']
OLD_LIGHTS = ['Induction_GalleryTurn', 'Induction_GalleryEnd', 'Induction_GalleryTransfer', 'Blue_Light_SideCorridor']


# ---- helpers -----------------------------------------------------------------------------------------
def ensure_level():
    if les.get_current_level().get_outermost().get_name() != LEVEL:
        assert les.load_level(LEVEL)
    assert les.get_current_level().get_outermost().get_name() == LEVEL


def own():
    lvl = les.get_current_level()
    return {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_level() == lvl}


def load_record():
    return json.load(open(RECORD)) if os.path.exists(RECORD) else {}


def save_record(r):
    json.dump(r, open(RECORD, 'w'), indent=1)


def block_box(a):
    l, s = a.get_actor_location(), a.get_actor_scale3d()
    return [l.x - 50 * s.x, l.x + 50 * s.x, l.y - 50 * s.y, l.y + 50 * s.y, l.z - 50 * s.z, l.z + 50 * s.z]


def spawn_box(mesh, box, label, mat=None, visible=True, profile='BlockAll'):
    loc = ue.Vector((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, (box[4] + box[5]) / 2)
    a = eas.spawn_actor_from_object(mesh, loc)
    a.set_actor_scale3d(ue.Vector((box[1] - box[0]) / 100, (box[3] - box[2]) / 100, (box[5] - box[4]) / 100))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + '/Blocks')
    c = a.static_mesh_component
    if mat:
        c.set_material(0, mat)
    c.set_collision_profile_name(profile)
    if not visible:
        c.set_visibility(False, True)
        a.set_actor_hidden_in_game(True)
    return a


def hide(rec, a):
    l = a.get_actor_label()
    if l in rec['hidden']:
        return
    rec['hidden'][l] = dict(hidden_in_game=a.hidden, visible=a.root_component.is_visible(),
                            collision=a.get_actor_enable_collision())
    a.modify()
    a.root_component.set_visibility(False, True)
    a.set_actor_hidden_in_game(True)


def restore_hidden(labels, hidden):
    for l, r in hidden.items():
        a = labels.get(l)
        if a:
            a.modify()
            a.root_component.set_visibility(r['visible'], True)
            a.set_actor_hidden_in_game(r['hidden_in_game'])
            a.set_actor_enable_collision(r['collision'])


# ---- carve ---------------------------------------------------------------------------------------------
def stage_carve():
    ensure_level()
    full = load_record()
    assert 'carve' not in full, 'already carved; run revert first'
    labels = own()
    rec = dict(spawned=[], hidden={}, pieces={})
    full['carve'] = rec
    try:
        for name in CARVE_BLOCKS:
            a = labels[name]
            c = a.static_mesh_component
            solids = [block_box(a)]
            for _, cb in CARVES:
                solids = [p for s in solids for p in subtract(s, cb)]
            rec['pieces'][name] = solids
            for i, s in enumerate(solids):
                p = spawn_box(c.static_mesh, s, P + '%s_%d' % (name, i), c.get_material(0))
                rec['spawned'].append(p.get_actor_label())
            hide(rec, a)
            a.set_actor_enable_collision(False)
        # decision b2 (collision pass): no guard planes; GUARDS kept for reference
    finally:
        save_record(full)
    les.save_current_level()
    return {k: len(v) for k, v in rec['pieces'].items()}


# ---- small geometry helpers ------------------------------------------------------------------------------
def nbox(a, mat, x0, x1, d0, d1, z0, z1):
    """Box against the north wall: d is the distance out from the wall plane into the hall (y = YN - d)."""
    a.box(mat, x0, x1, YN - d1, YN - d0, z0, z1)


def sbox(a, mat, x0, x1, d0, d1, z0, z1):
    """Box against the south wall (y = YS + d)."""
    a.box(mat, x0, x1, YS + d0, YS + d1, z0, z1)


def wall_clad(a, side, x0, x1, top=CEIL):
    """Wall cladding on a stretch of the north or south wall: ink plinth, two courses of cast panels over dark
    backing (joints read as shadow gaps) and a steel cornice. 4 cm proud at most."""
    if x1 - x0 < 5:
        return
    b = nbox if side == 'N' else sbox
    b(a, 'Ink', x0, x1, 0, 1, 480, top - 20)
    b(a, 'Ink', x0, x1, 0, 4, F, 480)
    n = max(1, round((x1 - x0) / 240))
    w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w + 1.5, x0 + (i + 1) * w - 1.5
        b(a, 'Cast', xa, xb, 0, 3, 482, 838)
        b(a, 'Cast', xa, xb, 0, 3, 842, top - 22)
    b(a, 'Steel', x0, x1, 0, 6, top - 20, top)


def pilaster(a, side, x, top=CEIL):
    """Cast pilaster at a bay boundary: steel shoe, chamfered shaft, haunch into the ceiling beam."""
    b = nbox if side == 'N' else sbox
    b(a, 'Steel', x - PW - 4, x + PW + 4, 0, 34, F, F + 30)
    b(a, 'Cast', x - PW, x + PW, 0, 30, F + 30, top - 120)
    b(a, 'Ink', x - 6, x + 6, 30, 31, F + 60, top - 160)
    b(a, 'Glow', x - 2, x + 2, 31, 32, F + 80, top - 180)
    y0, d = (YN, -1) if side == 'N' else (YS, 1)
    a.xprism('Cast', x - PW, x + PW, [(y0, top - 120), (y0 + d * 30, top - 120), (y0 + d * 70, top - 80),
                                      (y0 + d * 70, top), (y0, top)])


def beam(a, x):
    """Ceiling beam spanning the hall at a bay boundary (bottom 1120), with a lamp slot on its underside."""
    z = BEAM_LIFT                       # lifted into its ceiling slot (bottom 1210, top 1290; slot 1200..1292)
    a.box('Cast', x - PW + 5, x + PW - 5, YS + 70, YN - 70, 1120 + z, CEIL + z)
    a.box('Ink', x - 10, x + 10, YS + 90, YN - 90, 1119 + z, 1120 + z)
    a.box('Lamp', x - 4, x + 4, YS + 110, YN - 110, 1118.5 + z, 1119 + z)


def coffer(a, x0, x1):
    """Lining of a ceiling coffer (1200 -> 1500): steel lip, graphite sides, ink top with a lamp panel."""
    a.box('Steel', x0 - 12, x1 + 12, CY0 - 12, CY0, CEIL - 8, CEIL)
    a.box('Steel', x0 - 12, x1 + 12, CY1, CY1 + 12, CEIL - 8, CEIL)
    a.box('Steel', x0 - 12, x0, CY0, CY1, CEIL - 8, CEIL)
    a.box('Steel', x1, x1 + 12, CY0, CY1, CEIL - 8, CEIL)
    a.box('Graphite', x0, x1, CY0, CY0 + 3, CEIL, COFFER)
    a.box('Graphite', x0, x1, CY1 - 3, CY1, CEIL, COFFER)
    a.box('Graphite', x0, x0 + 3, CY0, CY1, CEIL, COFFER)
    a.box('Graphite', x1 - 3, x1, CY0, CY1, CEIL, COFFER)
    a.box('Ink', x0, x1, CY0, CY1, COFFER - 3, COFFER)
    n = max(1, round((x1 - x0) / 300))
    w = (x1 - x0) / n
    for i in range(n + 1):
        rx = x0 + i * w
        a.box('Steel', rx - 6, rx + 6, CY0 + 3, CY1 - 3, COFFER - 40, COFFER - 3)
    for i in range(n):
        a.box('Lamp', x0 + i * w + 40, x0 + (i + 1) * w - 40, CY0 + 120, CY1 - 120, COFFER - 4, COFFER - 3)


def recess_lining(a, k):
    x0, x1, yb = REC[k]
    a.box('Graphite', x0, x1, yb - 3, yb, F, RHEAD)
    for rx in [x0 + (x1 - x0) * i / 5 for i in range(1, 5)]:
        a.box('Steel', rx - 8, rx + 8, yb - 14, yb - 3, F + 55, RHEAD - 10)
    for jx, s in ((x0, 1), (x1, -1)):
        a.box('Graphite', *sorted((jx, jx + 3 * s)), YN, yb, F, RHEAD)
        a.zprism('Cast', F, RHEAD, [(jx, YN), (jx + 30 * s, YN), (jx, YN + 30)] if s > 0 else
                 [(jx, YN), (jx, YN + 30), (jx - 30, YN)])
        a.box('Glow', *sorted((jx + 3 * s, jx + 4.5 * s)), YN + 64, YN + 70, F + 70, RHEAD - 60)
    a.box('Ink', x0, x1, YN, yb, RHEAD - 4, RHEAD)
    a.box('Graphite', x0 - 30, x1 + 30, YN - 6, YN, RHEAD, RHEAD + 40)               # lintel band
    a.box('Light', x0 - 30, x1 + 30, YN - 8, YN - 6, RHEAD + 2, RHEAD + 8)
    a.box('Lamp', x0 + 40, x1 - 40, YN + 30, YN + 44, RHEAD - 6, RHEAD - 4)
    # recess floor: steel grating over a dark trench, kerb and hazard edge at the guard line
    a.box('Ink', x0, x1, YN, yb, F - 1, F)
    a.box('Grille', x0 + 3, x1 - 3, YN + 24, yb - 3, F, F + 1.5)
    a.box('Steel', x0, x1, YN, YN + 24, F, F + 12)
    a.box('Hazard', x0, x1, YN - 30, YN, F, F + .6)
    # yellow guard rail on posts (marks the invisible guard plane)
    n = max(2, round((x1 - x0 - 60) / 160))
    for i in range(n + 1):
        px = x0 + 30 + (x1 - x0 - 60) * i / n
        a.box('Steel', px - 3, px + 3, YN + 6, YN + 12, F + 12, F + 106)
    a.box('Yellow', x0 + 27, x1 - 27, YN + 5, YN + 13, F + 98, F + 106)
    a.box('Steel', x0 + 27, x1 - 27, YN + 7, YN + 11, F + 52, F + 57)


def flange(a, mat, c, axis, r, thick=4.0, bolts=8):
    d = FD['basis'](axis)[0] if isinstance(axis, tuple) else FD['AX'][axis]
    lathe(a, mat, c, axis, [(-thick / 2, 0), (-thick / 2, r + 8), (thick / 2, r + 8), (thick / 2, 0)], 20)
    bolt_ring(a, 'Alu', add3(c, mul3(d, thick / 2)), axis, r + 4.5, bolts, 1.4, 1.6)


def gauge(a, c, out, r=7.0):
    lathe(a, 'Steel', c, out, [(0, 0), (0, r), (2.5, r), (2.5, r - 1.2), (1, r - 1.2)], 16)
    disk(a, 'Dial', c, out, 1.2, r - 1.2, 16)


def handwheel(a, c, axis, r, mat='Yellow'):
    ring(a, mat, c, axis, -1.6, 1.6, r - 2.4, r, n=28)
    u, v = FD['basis'](FD['AX'][axis] if isinstance(axis, str) else axis)[1:]
    for k in range(4):
        t = math.pi / 2 * k + math.pi / 4
        e = add3(mul3(u, math.cos(t)), mul3(v, math.sin(t)))
        tube(a, mat, add3(c, mul3(e, 3)), add3(c, mul3(e, r - 2)), 1.0, 6)
    lathe(a, mat, add3(c, mul3(FD['AX'][axis] if isinstance(axis, str) else axis, -2)), axis,
          [(0, 0), (0, 4), (4, 4), (4, 0)], 10)


# ---- machinery -----------------------------------------------------------------------------------------
def pump(a, x, y, tag, fans):
    """Vertical inline centrifugal pump on a cast plinth: volute casing, bearing lantern with a yellow coupling
    guard, finned motor with a fan cowl (rotor spins under the grille), suction from the back wall and a
    discharge riser through a check valve and gate valve up into the overhead header."""
    a.box('Cast', x - 75, x + 75, y - 75, y + 75, F, F + 30, cut=8)
    a.box('Steel', x - 62, x + 62, y - 62, y + 62, F + 30, F + 38)
    bolt_ring(a, 'Alu', (x, y, F + 38), 'z', 80, 4, 2.2, 3, phase=.5)
    z0 = F + 38
    lathe(a, 'PumpPaint', (x, y, z0), 'z', [(0, 0), (0, 40), (4, 46), (14, 54), (40, 56), (54, 50), (62, 38), (66, 0)], 28)
    # volute scroll lip and casing bolts
    ring(a, 'PumpPaint', (x, y, z0), 'z', 30, 42, 54, 60, n=28)
    bolt_ring(a, 'Alu', (x, y, z0 + 62), 'z', 44, 12, 1.4, 1.8)
    # nozzles: suction toward the back wall (+y), discharge sideways (+x), both flanged
    zs = z0 + 30
    tube(a, 'PumpPaint', (x, y + 40, zs), (x, y + 78, zs), 17, 16)
    flange(a, 'PumpPaint', (x, y + 78, zs), 'y', 17)
    tube(a, 'PipeCool', (x, y + 80, zs), (x, REC_BACK[tag] - 3, zs), 17, 16)
    flange(a, 'PipeCool', (x, REC_BACK[tag] - 8, zs), 'y', 17)
    tube(a, 'PumpPaint', (x + 40, y, zs), (x + 76, y, zs), 14, 16)
    flange(a, 'PumpPaint', (x + 76, y, zs), 'x', 14)
    # discharge: check valve body, elbow up, gate valve with handwheel, up to the header
    rx = x + 118
    lathe(a, 'PumpPaint', (x + 78, y, zs), 'x', [(0, 0), (0, 15), (6, 20), (24, 20), (30, 15), (30, 0)], 18)
    obox(a, 'PumpPaint', (x + 93, y, zs + 22), (8, 0, 0), (0, 8, 0), (0, 0, 4))
    polyline_tube(a, 'PipeCool', [(x + 108, y, zs), (rx, y, zs), (rx, y, zs + 40)], 14, 16)
    flange(a, 'PipeCool', (rx, y, zs + 42), 'z', 14)
    vz = zs + 70
    lathe(a, 'PumpPaint', (rx, y, zs + 44), 'z', [(0, 0), (0, 16), (6, 22), (46, 22), (52, 16), (52, 0)], 18)
    obox(a, 'PumpPaint', (rx, y - 20, vz), (14, 0, 0), (0, 8, 0), (0, 0, 14))
    tube(a, 'PumpPaint', (rx, y - 28, vz), (rx, y - 58, vz), 6, 12)
    tube(a, 'Alu', (rx, y - 58, vz), (rx, y - 80, vz), 1.6, 8)
    handwheel(a, (rx, y - 76, vz), 'y', 20)
    flange(a, 'PipeCool', (rx, y, zs + 98), 'z', 14)
    tube(a, 'PipeCool', (rx, y, zs + 100), (rx, y, 905), 14, 16)
    polyline_tube(a, 'PipeCool', [(rx, y, 900), (rx, y, 935), (rx, REC_BACK[tag] - 3, 935)], 14, 16)
    for bz in (620, 800):
        a.box('Steel', rx - 18, rx + 18, y + 14, REC_BACK[tag] - 3, bz - 3, bz + 3)
    gauge(a, (rx - 16, y, zs + 6), (-1, 0, 0))
    tube(a, 'Alu', (rx - 14, y, zs), (rx - 16, y, zs + 6), 1.2, 6)
    # bearing lantern and yellow coupling guard
    lz = z0 + 66
    lathe(a, 'PumpPaint', (x, y, lz), 'z', [(0, 0), (0, 34), (6, 30), (50, 30), (56, 36), (60, 36), (60, 0)], 24)
    obox(a, 'Yellow', (x, y - 31, lz + 28), (18, 0, 0), (0, 2, 0), (0, 0, 18))
    obox(a, 'Yellow', (x, y + 31, lz + 28), (18, 0, 0), (0, 2, 0), (0, 0, 18))
    tube(a, 'Steel', (x, y, lz + 8), (x, y, lz + 52), 8, 12)
    # motor: finned frame, terminal box, fan cowl with grille, lifting eye
    mz = lz + 60
    lathe(a, 'Motor', (x, y, mz), 'z', [(0, 0), (0, 44), (8, 46), (112, 46), (118, 40), (118, 0)], 32)
    for k in range(28):
        t = 2 * math.pi * (k + .5) / 28
        c, s = math.cos(t), math.sin(t)
        obox(a, 'Motor', (x + 49 * c, y + 49 * s, mz + 58), (3.5 * c, 3.5 * s, 0), (-.8 * s, .8 * c, 0), (0, 0, 46))
    obox(a, 'Motor', (x + 58, y - 10, mz + 70), (10, 0, 0), (0, 16, 0), (0, 0, 14))
    obox(a, 'Steel', (x + 69, y - 10, mz + 60), (1.5, 0, 0), (0, 4, 0), (0, 0, 4))
    a.box('Alu', x - 16, x + 16, y - 54, y - 52.5, mz + 64, mz + 84)                       # nameplate on the fin tips
    cz = mz + 118
    lathe(a, 'Motor', (x, y, cz), 'z', [(0, 0), (0, 47), (30, 47), (34, 40), (34, 0)], 32)
    disk(a, 'Grille', (x, y, cz + 34.2), 'z', .1, 39, 32)
    fans.append((x, y, cz + 26))
    ring(a, 'Steel', (x, y, cz + 34), 'z', 0, 6, 6, 8, 0, 360, 12)
    # local control station on a stand at the pump's west side: bezelled display, lamps, start/stop, e-stop
    sx, sy = x - 120, y - 20
    a.box('Steel', sx - 4, sx + 4, sy - 4, sy + 4, F, F + 120)
    a.box('Steel', sx - 18, sx + 18, sy - 18, sy + 18, F, F + 4)
    station(a, (sx, sy - 6, F + 150), tag)


def station(a, c, tag, mat='ScreenGreen'):
    """Control station box facing -y: body, raised bezel with a recessed display, lamp row, buttons, e-stop."""
    x, y, z = c
    a.box('PaintDark', x - 22, x + 22, y - 6, y + 8, z - 30, z + 30)
    a.box('Steel', x - 23, x + 23, y - 7, y - 6, z - 31, z + 31)
    a.box('PaintDark', x - 25, x + 25, y - 12, y + 8, z + 30, z + 34)                     # rain hood
    for bx0, bx1, bz0, bz1 in ((x - 17, x + 17, z + 2, z + 5), (x - 17, x + 17, z + 24, z + 27),
                               (x - 17, x - 14, z + 5, z + 24), (x + 14, x + 17, z + 5, z + 24)):
        a.box('Graphite', bx0, bx1, y - 9, y - 7, bz0, bz1)
    a.box('Ink', x - 14, x + 14, y - 7, y - 5, z + 5, z + 24)
    screen(a, mat, (x, y - 7.3, z + 14.5), (1, 0, 0), (0, 0, 1), 26, 17, (0, -1, 0))
    for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampAmber')):
        lx = x - 12 + k * 8
        lathe(a, 'Steel', (lx, y - 7, z - 6), (0, -1, 0), [(0, 0), (0, 2.8), (1.2, 2.8), (1.2, 0)], 10)
        disk(a, lm, (lx, y - 7, z - 6), (0, -1, 0), 1.4, 2, 10)
    for k, m in enumerate(('LampGreen', 'Rubber')):
        lathe(a, 'Steel', (x - 10 + k * 10, y - 7, z - 20), (0, -1, 0), [(0, 0), (0, 3.6), (1, 3.6), (1, 0)], 10)
        lathe(a, m, (x - 10 + k * 10, y - 8, z - 20), (0, -1, 0), [(0, 0), (0, 2.8), (1.6, 2.6), (1.8, 0)], 10)
    lathe(a, 'Yellow', (x + 14, y - 7, z - 18), (0, -1, 0), [(0, 0), (0, 7), (1, 7), (1, 0)], 16)
    lathe(a, 'Red', (x + 14, y - 8, z - 18), (0, -1, 0), [(0, 0), (0, 3), (2, 3), (3.5, 5), (5, 4.6), (5.4, 0)], 16)
    tube(a, 'Steel', (x, y + 2, z - 30), (x, y + 2, z - 50), 2.2, 8)


def heat_exchanger(a):
    """Shell-and-tube heat exchanger E-201 on two saddles in the C2 recess: bolted channel heads with domed
    covers, insulation bands, four nozzles piped into the header and back wall, thermowells and a relief valve."""
    x0, x1 = 7600.0, 8520.0
    y, z, r = 4632.0, 660.0, 78.0
    lathe(a, 'Exchanger', (x0, y, z), 'x', [(0, 0), (0, r), (x1 - x0, r), (x1 - x0, 0)], 36)
    for xx in [x0 + 70 + i * 130 for i in range(7)]:
        ring(a, 'Alu', (xx, y, z), 'x', -3, 3, r - 1, r + 1.6, n=36)
    for end, s in ((x0, -1), (x1, 1)):
        flange(a, 'Exchanger', (end + s * 3, y, z), 'x', r, 8, 24)
        lathe(a, 'Exchanger', (end + s * 7, y, z), (s, 0, 0), [(0, 0), (0, r - 2), (30, r - 2), (44, r - 22), (52, 0)], 36)
        flange(a, 'Exchanger', (end + s * 37, y, z), 'x', r - 4, 6, 20)
        lathe(a, 'Exchanger', (end + s * 40, y, z), (s, 0, 0), [(0, 0), (0, r - 6), (10, r - 14), (20, r - 34), (24, 0)], 36)
        lathe(a, 'Steel', (end + s * 64, y, z), (s, 0, 0), [(0, 0), (0, 6), (4, 6), (4, 0)], 10)   # lifting lug
        # channel nozzle down and back into the wall
        nx = end + s * 22
        tube(a, 'Exchanger', (nx, y, z - r + 6), (nx, y, z - r - 26), 16, 16)
        flange(a, 'PipeCool', (nx, y, z - r - 28), 'z', 16)
        polyline_tube(a, 'PipeCool', [(nx, y, z - r - 30), (nx, y, 500), (nx, 4757, 500)], 16, 16)
        a.box('Steel', nx - 22, nx + 22, y - 22, 4757, F, 480)
    for sx in (x0 + 170, x1 - 170):                                                  # saddles on cast pads
        a.box('Cast', sx - 40, sx + 40, y - 90, y + 90, F, F + 24, cut=6)
        a.xprism('Steel', sx - 14, sx + 14, [(y - 80, F + 24), (y + 80, F + 24), (y + 80, z - 40), (y + 60, z - r + 10),
                                              (y - 60, z - r + 10), (y - 80, z - 40)])
        a.box('Steel', sx - 20, sx + 20, y - 84, y + 84, F + 24, F + 30)
    for nx, dz in ((x0 + 120, 1), (x1 - 120, 1)):                                    # shell nozzles up into the header
        tube(a, 'Exchanger', (nx, y, z + r - 6), (nx, y, z + r + 30), 18, 16)
        flange(a, 'PipeHot', (nx, y, z + r + 32), 'z', 18)
        polyline_tube(a, 'PipeHot', [(nx, y, z + r + 34), (nx, y, 935), (nx, 4757, 935)], 18, 16)
    lathe(a, 'Yellow', (8060, y, z + r - 2), 'z', [(0, 0), (0, 7), (14, 7), (16, 10), (24, 10), (26, 4), (40, 4), (40, 0)], 12)
    for tx in (x0 + 260, x1 - 260):
        gauge(a, (tx, y - r - 6, z + 10), (0, -1, 0), 9)
        tube(a, 'Steel', (tx, y - r + 2, z + 10), (tx, y - r - 5, z + 10), 2, 8)
    a.box('Alu', 8000, 8120, y - r - 1.5, y - r + 6, z - 18, z + 22)                    # nameplate on a doubler
    # sight glass and drain on the shell bottom
    tube(a, 'Steel', (8250, y, z - r + 4), (8250, y, z - r - 22), 4, 10)
    handwheel(a, (8250, y, z - r - 24), 'z', 7, 'Yellow')
    station(a, (7520, 4560, F + 150), 'C2', 'ScreenCyan')
    a.box('Steel', 7516, 7524, 4566, 4574, F, F + 120)


def valve_gallery(a):
    """Distribution manifold in the C3 recess: a header with four branches, each through a gate valve (two with
    motor actuators) into the back wall, flow arrows, gauges and a bypass loop."""
    x0, x1, yb = REC['C3']
    y, hz = 4690.0, 520.0
    tube(a, 'PipeHot', (x0 + 3, y, hz), (x1 - 3, y, hz), 28, 20)
    for sx in (x0 + 120, x1 - 120, (x0 + x1) / 2):
        a.box('Steel', sx - 30, sx + 30, y - 40, y + 40, F, hz - 26)
        a.box('Cast', sx - 40, sx + 40, y - 50, y + 50, F, F + 16, cut=5)
    for k, bx in enumerate([x0 + 170 + i * 240 for i in range(4)]):
        flange(a, 'PipeHot', (bx, y, hz + 30), 'z', 18)
        tube(a, 'PipeHot', (bx, y, hz + 26), (bx, y, 600), 18, 16)
        flange(a, 'PipeHot', (bx, y, 602), 'z', 18)
        obox(a, 'Valve', (bx, y, 640), (26, 0, 0), (0, 22, 0), (0, 0, 36))                  # gate valve body
        flange(a, 'Valve', (bx, y, 678), 'z', 22)
        lathe(a, 'Valve', (bx, y, 680), 'z', [(0, 0), (0, 14), (60, 12), (64, 16), (70, 16), (70, 0)], 16)   # bonnet
        if k in (1, 2):
            obox(a, 'Motor', (bx, y, 785), (20, 0, 0), (0, 18, 0), (0, 0, 32))                  # motor actuator
            obox(a, 'Motor', (bx - 24, y - 4, 790), (4, 0, 0), (0, 12, 0), (0, 0, 14))
            disk(a, 'LampGreen' if k == 1 else 'LampAmber', (bx, y - 18, 800), (0, -1, 0), .4, 2.6, 10)
            tube(a, 'Steel', (bx + 20, y, 770), (bx + 34, y, 770), 2, 8)
            handwheel(a, (bx + 36, y, 770), 'x', 14)
            tube(a, 'Steel', (bx, y + 18, 800), (bx, yb - 3, 800), 2.4, 8)                    # conduit to wall
        else:
            tube(a, 'Alu', (bx, y, 750), (bx, y, 820), 2.2, 8)                                  # rising stem
            handwheel(a, (bx, y, 800), 'z', 26)
        polyline_tube(a, 'PipeHot', [(bx, y + 24, 640), (bx, yb - 40, 640), (bx, yb - 40, 900), (bx, yb - 3, 900)], 16, 16)
        flange(a, 'PipeHot', (bx, y + 30, 640), 'y', 16)
        gauge(a, (bx + 30, y - 2, 610), (0, -1, 0), 6)
        tube(a, 'Steel', (bx + 18, y, 610), (bx + 30, y, 610), 1.4, 6)
        a.box('Yellow', bx - 18, bx + 18, y - 23, y - 22, 655, 668)                          # tag plate
    for ax in [x0 + 290 + i * 240 for i in range(3)]:                                         # flow arrows
        a.zprism('Light', hz + 27, hz + 29, [(ax - 30, y - 6), (ax + 10, y - 6), (ax + 10, y - 14), (ax + 30, y),
                                              (ax + 10, y + 14), (ax + 10, y + 6), (ax - 30, y + 6)])
    for bx in (x0 + 3, x1 - 3):
        flange(a, 'PipeHot', (bx + (10 if bx < 9500 else -10), y, hz), 'x', 28)


def overhead_rack(a):
    """Pipe rack along the north wall above the recess heads: cooling supply, hot return and an instrument air
    line on cantilever brackets. Runs the full hall below the blue route strip (z 1070..1130)."""
    xs = [5420.0] + [x for x in range(5600, 10200, 250)] + [10260.0]
    for x in xs:
        if any(abs(x - p) < 70 for p in PIL):
            continue
        nbox(a, 'Steel', x - 4, x + 4, 0, 175, 975, 985)
        a.xprism('Steel', x - 3, x + 3, [(YN, 900), (YN, 975), (YN - 90, 975)])
        nbox(a, 'Steel', x - 10, x + 10, 0, 3, 890, 990)
    for (d, r, z, mat) in ((40, 22, 1010, 'PipeCool'), (100, 26, 1014, 'PipeHot'), (152, 9, 997, 'Alu')):
        tube(a, mat, (XW + 2, YN - d, z), (XE - 2, YN - d, z), r, 20)
    for x in range(5700, 10300, 600):
        for d, r, z, mat in ((40, 22, 1010, 'Cobalt'), (100, 26, 1014, 'Light')):
            ring(a, mat, (x, YN - d, z), 'x', -12, 12, r, r + .8, n=20)
    for x in range(5650, 10300, 1200):
        a.zprism('Bone', 1039.5, 1041, [(x - 40, YN - 46), (x + 10, YN - 46), (x + 10, YN - 54), (x + 30, YN - 40),
                                        (x + 10, YN - 26), (x + 10, YN - 34), (x - 40, YN - 34)])


def side_portal(a):
    """Core access portal on the south wall at the side entry: steel jambs with amber chevron lights, hazard
    edges and floor chevrons leading in. The opening keeps its full 3 m width and height."""
    x0, x1 = SIDE
    for jx, s in ((x0, -1), (x1, 1)):
        xa, xb = sorted((jx, jx + 60 * s))
        sbox(a, 'Steel', xa, xb, 0, 26, F, CEIL)
        sbox(a, 'Graphite', xa + 6, xb - 6, 26, 28, F + 40, CEIL - 60)
        for k in range(6):
            cz = 520 + k * 100
            xm = (xa + xb) / 2
            quad(a, 'Amber', [(xm - 16, YS + 28.6, cz - 6), (xm, YS + 28.6, cz + 10), (xm + 16, YS + 28.6, cz - 6),
                              (xm + 16, YS + 28.6, cz - 6)], (0, 1, 0))
            quad(a, 'Ink', [(xm - 10, YS + 28.4, cz - 8), (xm, YS + 28.4, cz + 2), (xm + 10, YS + 28.4, cz - 8),
                            (xm + 10, YS + 28.4, cz - 8)], (0, 1, 0))
        a.box('Hazard', min(xa, xb), max(xa, xb), YS + 26, YS + 27, F, F + 60)
    # floor chevrons pointing into the side entry (toward -y)
    for k in range(3):
        cy = YS + 90 + k * 90
        xm = (x0 + x1) / 2
        a.zprism('Amber', F, F + .6, [(xm - 90, cy + 30), (xm - 60, cy + 30), (xm, cy - 20), (xm + 60, cy + 30),
                                      (xm + 90, cy + 30), (xm, cy - 50)])
    a.box('Hazard', x0, x1, YS - 40, YS, F, F + .6)


def end_wall(a):
    """East end wall (x 10300): clad, with a chevron panel that points back along the hall to the core access."""
    x = XE
    a.box('Ink', x - 1, x, YS, YN, 480, CEIL - 20)
    a.box('Ink', x - 4, x, YS, YN, F, 480)
    for i in range(4):
        ya, yb = YS + i * 250 + 1.5, YS + (i + 1) * 250 - 1.5
        a.box('Cast', x - 3, x, ya, yb, 482, 838)
        a.box('Cast', x - 3, x, ya, yb, 842, CEIL - 22)
    a.box('Steel', x - 6, x, YS, YN, CEIL - 20, CEIL)
    a.box('Graphite', x - 10, x - 3, 3800, 4200, 620, 860, cut=20)
    a.box('Steel', x - 11, x - 10, 3810, 4190, 630, 850, cut=16)
    for cy in (3930, 4070):                                                         # chevrons pointing -y (core)
        a.xprism('Glow', x - 12, x - 11, [(cy + 30, 680), (cy + 55, 680), (cy + 5, 740), (cy + 55, 800), (cy + 30, 800),
                                          (cy - 20, 740)])


def link(a, key, sol):
    """Busbar crossing: wall cladding with cable ladders, a dropped soffit carrying lamp slots, copper busbar runs
    on porcelain stand-offs in steel trays, tap-off boxes, end frames and hazard bands at both thresholds."""
    x0, x1 = LINKS[key]
    s0, s1, sz = SOF
    # dropped soffit (collides) with chamfered ends and a lamp slot down the middle
    sol.box('Cast', x0, x1, s0, s1, sz, CEIL)
    for ye, d in ((s0, -1), (s1, 1)):
        sol.box('Steel', x0, x1, *sorted((ye, ye + d * 6)), sz - 6, CEIL)
    a.box('Ink', x0 + 40, x1 - 40, s0 + 30, s1 - 30, sz - 1, sz)
    for i in range(int((s1 - s0 - 60) / 200)):
        ya = s0 + 40 + i * 200
        for lx in ([x0 + (x1 - x0) * .5] if x1 - x0 < 600 else [x0 + (x1 - x0) * .33, x0 + (x1 - x0) * .67]):
            a.box('Lamp', lx - 6, lx + 6, ya + 20, ya + 170, sz - 1.5, sz - 1)
    # walls: cladding on both faces (4 cm), cable ladder along each wall, tray brackets
    for wx, s in ((x0, 1), (x1, -1)):
        def wb(mat, d0, d1, ya, yb, z0, z1):
            a.box(mat, *sorted((wx + s * d0, wx + s * d1)), ya, yb, z0, z1)
        wb('Ink', 0, 1, LY0 + 160, LY1 - 60, 480, CEIL - 20)
        wb('Ink', 0, 4, LY0 + 160, LY1 - 60, F, 480)
        n = max(1, round((LY1 - LY0 - 220) / 240))
        w = (LY1 - LY0 - 220) / n
        for i in range(n):
            ya, yb = LY0 + 160 + i * w + 1.5, LY0 + 160 + (i + 1) * w - 1.5
            wb('Cast', 0, 3, ya, yb, 482, 838)
            wb('Cast', 0, 3, ya, yb, 842, CEIL - 22)
        wb('Steel', 0, 6, LY0 + 160, LY1 - 60, CEIL - 20, CEIL)
        wb('Steel', 3, 12, LY0 + 200, LY1 - 100, 860, 863)                                   # cable ladder rails
        wb('Steel', 3, 12, LY0 + 200, LY1 - 100, 890, 893)
        for yy in range(int(LY0 + 210), int(LY1 - 100), 30):
            wb('Steel', 4, 10, yy, yy + 2, 863, 890)
        for k, col in enumerate(('Ink', 'Rubber', 'Ink', 'Cobalt', 'Rubber')):
            a.box(col, *sorted((wx + s * (5 + k * 1.4), wx + s * (6.2 + k * 1.4))), LY0 + 200, LY1 - 100, 865 + k * 4, 868 + k * 4)
        # tap-off box with lamps and a bezel meter
        ty = 2550.0 if s > 0 else 2950.0
        wb('PaintDark', 4, 34, ty - 45, ty + 45, 560, 720)
        wb('Steel', 34, 35, ty - 46, ty + 46, 559, 721)
        face = wx + s * 35
        for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampAmber')):
            disk(a, lm, (face, ty - 20 + k * 20, 700), (s, 0, 0), .4, 3, 10)
        screen(a, 'ScreenGreen', (face + s * .3, ty, 650), (0, -s, 0), (0, 0, 1), 46, 30, (s, 0, 0))
        for bz0, bz1, by0, by1 in ((632, 635, ty - 26, ty + 26), (665, 668, ty - 26, ty + 26),
                                   (635, 665, ty - 26, ty - 23), (635, 665, ty + 23, ty + 26)):
            a.box('Graphite', *sorted((face, face + s * 2)), by0, by1, bz0, bz1)
        lathe(a, 'Rubber', (face, ty, 590), (s, 0, 0), [(0, 0), (0, 9), (6, 8), (7, 0)], 16)
        obox(a, 'Yellow', (face + s * 4, ty, 590), (.1 * s, 0, 0), (0, 12, 0), (0, 0, 2.2))
        tube(a, 'Steel', (wx + s * 18, ty, 720), (wx + s * 18, ty, 860), 3, 8)
        a.box('Yellow', *sorted((face, face + s * .5)), ty - 40, ty + 40, 730, 752)          # placard
    # busbar runs: steel tray on drop rods from the soffit, three copper bars on porcelain stand-offs; at both
    # ends the bars turn up into the slab where the ceiling is still 8 m
    runs = [x0 + 150, x1 - 150] if x1 - x0 > 600 else [x1 - 90]
    for rx in runs:
        ya, yb = LY0 + 170, LY1 - 80
        sol.box('Steel', rx - 30, rx + 30, ya, yb, 918 + DZ, 921 + DZ)
        for d in (-1, 1):
            sol.box('Steel', *sorted((rx + d * 30, rx + d * 33)), ya, yb, 918 + DZ, 940 + DZ)
        for yy in [ya + 60 + i * 180 for i in range(int((yb - ya - 60) / 180) + 1)]:
            a.box('Steel', rx - 40, rx + 40, yy - 4, yy + 4, 914 + DZ, 918 + DZ)
            for d in (-1, 1):
                zt = sz if s0 <= yy <= s1 else CEIL
                tube(a, 'Steel', (rx + d * 36, yy, 914 + DZ), (rx + d * 36, yy, zt), 1.4, 6)
            for k in (-1, 0, 1):
                insulator(a, 'Porcelain', (rx + k * 17, yy, 921 + DZ), (0, 0, 1), 26, 2.2, 2, 4.2, 3.4, 12)
        for k in (-1, 0, 1):
            bx = rx + k * 17
            a.box('Copper', bx - 1.2, bx + 1.2, ya + 30, yb - 30, 947 + DZ, 959 + DZ)
            for ye, d in ((ya + 30, -1), (yb - 30, 1)):
                a.box('Copper', bx - 1.2, bx + 1.2, *sorted((ye, ye + d * 3)), 947 + DZ, CEIL)
            for yy in [ya + 200 + i * 400 for i in range(int((yb - ya - 200) / 400) + 1)]:
                a.box('Cobalt', bx - 1.6, bx + 1.6, yy, yy + 8, 945 + DZ, 961 + DZ)                    # phase marker sleeves
    # bulkhead frames at both thresholds (on the wall faces and the ceiling, nothing in the opening)
    for fy in (LY0 + 160, LY1 - 60):
        for wx, s in ((x0, 1), (x1, -1)):
            a.box('Steel', *sorted((wx, wx + s * 14)), fy - 30, fy + 30, F, CEIL)
            a.box('Hazard', *sorted((wx + s * 14, wx + s * 15)), fy - 24, fy + 24, F, F + 120)
            a.box('Glow', *sorted((wx + s * 14, wx + s * 15.5)), fy - 4, fy + 4, F + 140, CEIL - 60)
        a.box('Steel', x0, x1, fy - 30, fy + 30, CEIL - 14, CEIL)
        a.box('Hazard', x0, x1, fy - 40 if fy < 2500 else fy - 20, fy + 20 if fy < 2500 else fy + 40, F, F + .6)


def floor_detail(a):
    """Pump hall floor: drain channel along the north wall, warm walkway band, inspection hatches."""
    a.box('Ink', XW + 470, XE - 10, YN - 60, YN - 30, F - .5, F + .2)
    a.box('Grille', XW + 474, XE - 14, YN - 57, YN - 33, F + .2, F + .8)
    for hx, hy in ((6350, 3800), (8050, 4100), (9700, 3800)):
        a.box('Steel', hx - 60, hx + 60, hy - 60, hy + 60, F, F + .6)
        a.box('Ink', hx - 56, hx + 56, hy - 56, hy + 56, F + .6, F + .8)
        a.box('Steel', hx - 54, hx + 54, hy - 54, hy + 54, F + .8, F + 1)
        a.box('Yellow', hx - 10, hx + 10, hy + 40, hy + 46, F + 1, F + 1.2)


def fan_rotor_z(a):
    lathe(a, 'FanZ', (0, 0, 0), 'z', [(0, 0), (0, 8), (6, 8), (9, 4), (10, 0)], 14)
    for k in range(6):
        t = 2 * math.pi * k / 6
        e, g = (math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0)
        p = [add3(add3(mul3(e, 7), mul3(g, 5)), (0, 0, 6)), add3(add3(mul3(e, 7), mul3(g, -5)), (0, 0, 2)),
             add3(add3(mul3(e, 36), mul3(g, -9)), (0, 0, 3)), add3(add3(mul3(e, 36), mul3(g, 9)), (0, 0, 7))]
        quad(a, 'FanZ', p)
        quad(a, 'FanZ', p[::-1])


REC_BACK = {'C1': REC['C1'][2], 'C2': REC['C2'][2], 'C3': REC['C3'][2]}


# ---- assembly groups ------------------------------------------------------------------------------------
def architecture(a):
    for x in PIL:
        pilaster(a, 'N', x)
        if any(s0 <= x - PW and x + PW <= s1 for s0, s1 in SOUTH_SOLID):
            pilaster(a, 'S', x)


def beams(a):
    for x in PIL:
        beam(a, x)


def finishes(a):
    """Cladding on every stretch of wall that is not a recess, an opening or a pilaster."""
    cuts = sorted([(x - PW - 4, x + PW + 4) for x in PIL] + [(x0, x1) for x0, x1, _ in REC.values()])
    x = XW + 470
    for c0, c1 in cuts:
        wall_clad(a, 'N', x, c0)
        x = c1
    wall_clad(a, 'N', x, XE)
    for s0, s1 in SOUTH_SOLID:
        segs, x = [], max(s0, XW + 470)
        for c0, c1 in [(p - PW - 4, p + PW + 4) for p in PIL] + [(SIDE[0] - 60, SIDE[1] + 60)]:
            if s0 < c1 and c0 < s1:
                segs.append((x, min(c0, s1)))
                x = max(x, c1)
        segs.append((x, s1))
        for p0, p1 in segs:
            if p1 - p0 > 5:
                wall_clad(a, 'S', p0, p1)
    for k, (x0, x1) in COF.items():
        coffer(a, x0, x1)
    for k in REC:
        recess_lining(a, k)
    end_wall(a)
    side_portal(a)


def machinery(a, fans):
    pump(a, 6230, 4640, 'C1', fans)
    pump(a, 6790, 4640, 'C1', fans)
    # the C1 recess also carries the suction header the pumps draw from
    tube(a, 'PipeCool', (REC['C1'][0] + 3, REC['C1'][2] - 40, 468), (REC['C1'][1] - 3, REC['C1'][2] - 40, 468), 24, 20)
    heat_exchanger(a)
    valve_gallery(a)


# ---- materials -------------------------------------------------------------------------------------------
def extra_materials():
    _mi, _surface = FD['_mi'], FD['_surface']
    kp = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_08')
    kit = dict(DUST_INTENSITY=.12, DIRT_INTENSITY=.25, NORMAL_UV=8., ROU_UV=4., COLOR_VAR_UV=2.,
               PATTERN_NORMAL_INTENSITY=0., SECOND_COLOR_INTENSITY=.7, ROU_MIN=.28)
    out = {}
    out['PumpPaint'] = _mi('MI_PH_PumpPaint', kp, kit, dict(BASE_COLOR=(.035, .12, .14, 1), SECOND_COLOR=(.045, .14, .16, 1)))
    out['Motor'] = _mi('MI_PH_MotorPaint', kp, kit, dict(BASE_COLOR=(.16, .17, .18, 1), SECOND_COLOR=(.19, .2, .21, 1)))
    out['Exchanger'] = _mi('MI_PH_ExchangerPaint', kp, kit, dict(BASE_COLOR=(.34, .35, .34, 1), SECOND_COLOR=(.38, .39, .38, 1)))
    out['Valve'] = _mi('MI_PH_ValvePaint', kp, kit, dict(BASE_COLOR=(.03, .035, .045, 1), SECOND_COLOR=(.05, .055, .065, 1)))
    out['PipeCool'] = _mi('MI_PH_PipeCool', kp, kit, dict(BASE_COLOR=(.06, .17, .11, 1), SECOND_COLOR=(.07, .19, .13, 1)))
    out['PipeHot'] = _mi('MI_PH_PipeHot', kp, kit, dict(BASE_COLOR=(.42, .43, .44, 1), SECOND_COLOR=(.46, .47, .48, 1)))
    out['Red'] = _surface('MI_PH_SignalRed', 'MI_S2_Structural', (.5, .03, .02, 1), RoughMul=.25, RoughAdd=.3)
    return out


# ---- build -----------------------------------------------------------------------------------------------
def bake(asm, mats, rec, collide, spawn=True):
    path = MESH_DIR + '/SM_PH_' + asm.name
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    mesh = ue.DynamicMesh()
    slots = []
    for index, (name, (verts, norms, uvs, tris)) in enumerate(asm.parts.items()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs, triangles=tris), index)
        slots.append(ue.StaticMaterial(material_interface=mats[name], material_slot_name=name))
    opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=collide, enable_nanite=False,
                                                            enable_recompute_normals=False, enable_recompute_tangents=True)
    if collide:
        opts.set_editor_property('collision_mode', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm, str(outcome)
    sm.set_editor_property('static_materials', slots)
    assert db.save_loaded_asset(sm)
    rec['assets'].append(path)
    if not spawn:
        return sm
    act = eas.spawn_actor_from_object(sm, ue.Vector(*asm.origin))
    act.set_actor_label(P + asm.name)
    act.set_folder_path(FOLDER)
    c = act.static_mesh_component
    if collide:
        c.set_collision_profile_name('BlockAll')
    else:
        act.set_actor_enable_collision(False)
        c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(act.get_actor_label())
    return act


def kit(rec, label, path, loc, yaw=0, scale=(1, 1, 1), roll=0, solid=True):
    """Place a pack mesh. solid: it collides, through its fitted-collision copy (Collision/solid.py)."""
    m = ue.load_asset(path)
    assert m, path
    a = eas.spawn_actor_from_object(m, ue.Vector(*loc), ue.Rotator(roll=roll, pitch=0, yaw=yaw))
    a.set_actor_scale3d(ue.Vector(*scale))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + '/Kit')
    if solid:
        SOLID['make_solid'](a)
    else:
        a.set_actor_enable_collision(False)
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(a.get_actor_label())
    return a


def repaint(actor, screen_mat=None):
    paint = [ue.load_asset(MATS['Struct']), ue.load_asset(MATS['Steel']), ue.load_asset(MATS['Light'])]
    c = actor.static_mesh_component
    for i, mat in enumerate(c.get_materials()):
        nm = mat.get_name().lower() if mat else ''
        if 'emis' in nm or 'screen' in nm:
            if screen_mat:
                c.set_material(i, screen_mat)
        elif not any(k in nm for k in ('light', 'glow', 'glass', 'decal')):
            c.set_material(i, paint[i % 3])


def kit_pieces(rec, fm):
    # valve gallery supervisory terminal and pump-bay junction boxes (all behind the recess guards)
    t = kit(rec, 'C3Terminal', KIT + 'PROP/COMPUTER/SM_COMPUTER_01', (10070, 4600, F + 78), yaw=90)
    repaint(t, fm['ScreenCyan'])
    # the pack models this box lying on its back (local +z is its door): roll -90 stands it on the recess back wall
    # facing the hall, seated on the 3 cm lining
    for i, (x, k) in enumerate(((6010, 'C1'), (7500, 'C2'), (9130, 'C3'))):
        b = kit(rec, 'Box%d' % i, KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', (x, REC[k][2] - 20, 760), yaw=0, roll=-90)
        SOLID['seat'](b, 'y', REC[k][2] - 3.2, 1)
    cb = kit(rec, 'C1Cables', KIT + 'CABLE_PIPE/SM_CABLE_MASS_02', (7000, 4760, 470), yaw=180, scale=(.7, .7, .7))


def light(rec, cls, label, loc, rot, color, intensity, radius, shadows=False, **extra):
    a = eas.spawn_actor_from_class(cls, ue.Vector(*loc), ue.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + '/Lights')
    c = a.light_component
    c.set_editor_property('intensity_units', ue.LightUnits.CANDELAS)
    c.set_intensity(intensity)
    c.set_light_color(ue.LinearColor(*[v / 255 for v in color], 1))
    c.set_editor_property('attenuation_radius', radius)   # set_attenuation_radius() does not stick in the editor (stayed 1000)
    c.set_cast_shadows(shadows)
    for k, v in extra.items():
        c.set_editor_property(k, v)
    rec['spawned'].append(a.get_actor_label())
    return a


COOL = (170, 200, 255)
STEEL = (205, 215, 240)
WARM = (255, 200, 150)
AMBER = (255, 168, 92)


def lights(rec):
    cols = {'C1': COOL, 'C2': STEEL, 'C3': WARM}
    for k, (x0, x1) in COF.items():
        light(rec, ue.RectLight, 'Coffer' + k, ((x0 + x1) / 2, (CY0 + CY1) / 2, COFFER - 8), (-90, 0), cols[k], 70, 1500,
              True, source_width=x1 - x0 - 80, source_height=CY1 - CY0 - 240, barn_door_angle=70, barn_door_length=20)
    for k, (x0, x1, yb) in REC.items():
        light(rec, ue.RectLight, 'Recess' + k, ((x0 + x1) / 2, YN + 37, RHEAD - 12), (-75, 90), cols[k] if k != 'C1' else (150, 205, 255),
              45, 700, True, source_width=x1 - x0 - 100, source_height=12)
    for x in PIL:
        light(rec, ue.PointLight, 'Beam%d' % x, (x, (YS + YN) / 2, 1100), (0, 0), (150, 185, 255), 10, 500)
    light(rec, ue.PointLight, 'CoreAccess', ((SIDE[0] + SIDE[1]) / 2, YS + 120, 1000), (0, 0), AMBER, 30, 650)
    light(rec, ue.PointLight, 'EndWall', (XE - 120, 4000, 760), (0, 0), (120, 170, 255), 8, 400)
    for key, (x0, x1) in LINKS.items():
        light(rec, ue.RectLight, 'Link' + key, ((x0 + x1) / 2, (SOF[0] + SOF[1]) / 2, SOF[2] - 4), (-90, 0), (190, 210, 255),
              35, 900, True, source_width=max(100, x1 - x0 - 200), source_height=SOF[1] - SOF[0] - 100)
        for ty, s in ((2550.0, 1), (2950.0, -1)):
            wx = x0 if s > 0 else x1
            light(rec, ue.PointLight, 'Tap%s%d' % (key, ty), (wx + s * 70, ty, 660), (0, 0), (140, 255, 170), 1.2, 160)


def signage(rec):
    labels = own()
    ref = labels.get('Induction_UpperGateMark')
    rc = ref.text_render if ref else None
    DARK, BONE = (18, 18, 20), (225, 228, 230)
    def slope(x, t):                                        # a point on the south haunch face, 1 cm proud
        return (x, YS + 160 * t + .78, 1000 + 200 * t - .62)
    pitch = {'Mark_C1': -38.7, 'Mark_C2': -38.7, 'Mark_C3': -38.7, 'Mark_Core': -38.7}
    hy = YS + JD + 32.5
    items = [
        ('Mark_C1', 'C1   INTAKE PUMPS', slope(7050, .5), 90, 20, None),
        ('Mark_C2', 'C2   HEAT EXCHANGE', slope(8000, .5), 90, 15, None),
        ('Mark_C3', 'C3   VALVE GALLERY', slope(9750, .62), 90, 30, None),
        ('Mark_Core', 'CORE ACCESS  N-2   <', slope(9750, .25), 90, 20, None),
        ('Mark_Hall', 'PUMP HALL', (XE - 13, 4000, 920), 180, 34, None),
        ('Mark_LinkW', 'B-1   BUSBAR CROSSING', (6300, hy, (HEAD_Z + 52 + CEIL - 12) / 2), 90, 26, None),
        ('Mark_LinkE', 'B-2', (8400, hy, (HEAD_Z + 52 + CEIL - 12) / 2), 90, 30, None),
        ('Mark_L0', 'L0   COOLANT EXCHANGE', (7550, hy, (HEAD_Z + 52 + CEIL - 12) / 2), 90, 22, (110, 235, 205)),
        ('Mark_L0Foot', 'L0   COOLANT EXCHANGE', (7550, 2504.8, 548), 90, 17, (110, 235, 205)),
        ('Mark_L0Foot2', 'SECONDARY LOOP  /  FILTRATION', (7550, 2504.8, 516), 90, 9, (200, 210, 215)),
    ]
    # placards and plates (dark text on yellow / aluminium)
    for key, ty, wx, s, tag in TAPS:
        face = wx + s * 31.7
        items.append(('Tap%s%d_0' % (key, ty), 'DANGER  11 kV', (face, ty, 745), 0 if s > 0 else 180, 5.6, DARK))
        items.append(('Tap%s%d_1' % (key, ty), 'TAP-OFF  ' + tag, (face, ty, 736), 0 if s > 0 else 180, 4.2, DARK))
    for name, text, loc in (('P101', 'P-101   COOLING WATER', (6230, 4640 - 54.3, 638)),
                            ('P102', 'P-102   COOLING WATER', (6790, 4640 - 54.3, 638))):
        items.append((name, text.split('   ')[0], (loc[0], loc[1], loc[2] + 4), -90, 4.6, DARK))
        items.append((name + 'b', '75 kW   1480 RPM', (loc[0], loc[1], loc[2] - 4), -90, 2.6, DARK))
    items.append(('E201', 'E-201', (8060, 4632 - 79.7, 670), -90, 9, DARK))
    items.append(('E201b', 'COOLING WATER  /  BRINE', (8060, 4632 - 79.7, 656), -90, 3.6, DARK))
    for k, bx in enumerate([REC['C3'][0] + 170 + i * 240 for i in range(4)]):
        items.append(('V%d' % k, 'V-30%d' % (4 - k), (bx, 4690 - 23.3, 581.5), -90, 7, DARK))
    out = []
    for name, text, loc, yaw, size, col in items:
        a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(*loc), ue.Rotator(roll=0, pitch=pitch.get(name, 0), yaw=yaw))
        a.set_actor_label(P + name)
        a.set_folder_path(FOLDER + '/Labels')
        t = a.text_render
        t.set_text(text)
        t.set_world_size(size)
        t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if rc:
            t.set_text_material(rc.text_material)
            t.set_font(rc.font)
            if col is None:
                t.set_text_render_color(rc.text_render_color)
        if col is not None:
            t.set_text_render_color(ue.Color(r=col[0], g=col[1], b=col[2], a=255))
        t.set_collision_profile_name('NoCollision')
        t.set_cast_shadow(False)
        rec['spawned'].append(P + name)
        out.append(name)
    return out


def clear_build(full):
    b = full.get('build')
    if not b:
        return
    labels = own()
    spawned = set(b['spawned'])
    for act in eas.get_all_level_actors():
        if act.get_actor_label() in spawned and str(act.get_folder_path()).startswith(FOLDER):
            eas.destroy_actor(act)
    for p in b['assets']:
        if p.startswith(MESH_DIR + '/') and db.does_asset_exist(p):
            db.delete_asset(p)
    restore_hidden(labels, b['hidden'])
    full.pop('build')


def stage_build():
    ensure_level()
    full = load_record()
    assert 'carve' in full, 'carve first'
    clear_build(full)
    rec = dict(spawned=[], assets=[], hidden={})
    full['build'] = rec
    try:
        labels = own()
        for l in OLD_ART + OLD_LIGHTS:
            if l in labels:
                hide(rec, labels[l])
        mats = {k: ue.load_asset(p) for k, p in MATS.items()}
        mats['Amber'] = amber()
        fm = FD['materials'](False)
        mats.update(fm)
        mats.update(extra_materials())
        mats['Cast'] = ue.load_asset('/Game/BombingRun/Induction/Surfaces2/MI_S2_CastLight') or mats['Cast']
        assert all(mats.values()), [k for k, v in mats.items() if not v]
        o = (7800, 4000, 800)
        groups = []
        fans = []
        for name, fn, collide in (('Architecture', architecture, True), ('Beams', beams, True), ('Rack', overhead_rack, True),
                                  ('Finishes', finishes, True), ('Floor', floor_detail, False)):
            a = Asm(name, o)
            fn(a)
            groups.append((a, collide))
        a = Asm('Machinery', (8000, 4650, 600))
        machinery(a, fans)
        groups.append((a, True))
        for key in LINKS:
            o2 = ((LINKS[key][0] + LINKS[key][1]) / 2, 2700, 800)
            a, sol = Asm('Link' + key, o2), Asm('Link' + key + 'Solid', o2)
            link(a, key, sol)
            groups += [(a, True), (sol, True)]
        extra_groups(groups, fans)
        for a, collide in groups:
            if a.parts:
                bake(a, mats, rec, collide)
        fa = Asm('FanRotorZ', (0, 0, 0))
        fan_rotor_z(fa)
        fsm = bake(fa, mats, rec, False, spawn=False)
        for i, p in enumerate(fans):
            act = eas.spawn_actor_from_object(fsm, ue.Vector(*p))
            act.set_actor_label(P + 'Fan%d' % i)
            act.set_folder_path(FOLDER + '/Fans')
            act.set_actor_enable_collision(False)
            act.static_mesh_component.set_collision_profile_name('NoCollision')
            rec['spawned'].append(act.get_actor_label())
        kit_pieces2(rec, fm)
        signage(rec)
        lights2(rec)
    finally:
        save_record(full)
    les.save_current_level()
    return dict(spawned=len(rec['spawned']), assets=len(rec['assets']), hidden=list(rec['hidden']))


def stage_revert():
    ensure_level()
    full = load_record()
    clear_build(full)
    c = full.get('carve')
    if c:
        labels = own()
        for l in c['spawned']:
            if l in labels:
                eas.destroy_actor(labels[l])
        restore_hidden(labels, c['hidden'])
        for name in c['pieces']:
            if name in labels:
                labels[name].set_actor_enable_collision(True)
        full.pop('carve')
    save_record(full)
    les.save_current_level()
    return 'reverted'


exec(open(str(HERE / 'fidelity2.py'), encoding='utf-8').read(), globals())     # second fidelity pass

result = {}
try:
    for s in globals().get('STAGES', []):
        result[s] = globals()['stage_' + s]()
    open(OUT, 'w').write('ok ' + json.dumps(result))
except Exception:
    open(OUT, 'w').write(traceback.format_exc())
    raise
