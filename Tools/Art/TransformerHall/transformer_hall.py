"""L4-A Transformer Hall: architectural development of the mid hall behind Gate 01 (blue base, Induction).

Works in /Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity. Never touches the Lvl_BRInduction_SpatialArt sublevel.
Milestone before this pass: Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreTransformerHall.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': ['carve', 'build']})

Stages
  carve    split the collision blocks around L4-A: raise the ceiling into the roof slab over x 5750..8600 and open
           the machinery recesses. Every recess is sealed at the old wall plane by an invisible guard, so walls,
           door openings and floor stay exactly where they were for players. Only the ceiling actually moves.
  build    hide the old L4-A dressing and lights, bake the new architecture and machinery, place kit pieces,
           signage and lights (re-runnable: clears its own previous build first)
  revert   undo build and carve, restoring every block, actor and light to its recorded state

Section (world cm): floor z 400, old ceiling 1200, roof slab top 2000. The new vault springs from the old ceiling
line (z 1200) at both walls and rises to 1805 (spine slot 1845); a 150 cm slab (z 1850..2000) stays under the roof
deck. Gate 01 (x 5300, y 900..1900, z 400..1200), the west link (x 5800..6800) and the east link (x 8200..8600)
keep their exact openings.
"""
import json
import math
import os
import runpy
import traceback
from pathlib import Path

import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
MESH_DIR = '/Game/BombingRun/Induction/TransformerHall'
RECORD = 'C:/Dev/BombingRun/Tools/Art/TransformerHall/record.json'
OUT = 'C:/Dev/BombingRun/Saved/transformer_hall_out.txt'
FOLDER = 'Induction/TransformerHall'
KIT = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
BC = '/Game/SF_Brutalist_city/Meshes/'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
ProfileAssembly = runpy.run_path(str(Path(__file__).parent.parent / 'induction_geometry.py'))['ProfileAssembly']

# ---- the envelope ----------------------------------------------------------------------------------
F, SPRING, CAP = 400.0, 1200.0, 1850.0
YS, YN = 900.0, 1900.0            # south and north wall planes
XG, XE = 5300.0, 8600.0           # Gate 01 face and east (core) wall
RIBS = [5750.0, 6850.0, 7300.0, 8150.0]
RW = 40.0                         # rib half width
T1 = (5850.0, 6750.0, 650.0)      # crossing transformer recess: x0, x1, back wall y
T2 = (7400.0, 8050.0, 450.0)      # great bay transformer recess
SG = (7375.0, 8075.0, 2050.0, 900.0)   # north switchgear recess: x0, x1, back y, head z
DN = (6960.0, 7200.0, 1940.0, 660.0)   # north door niche
RING = (6300.0, 1400.0)           # crossing ring centre

CARVES = [
    ('vault', (5750, 8600, 900, 1900, 1200, 1850)),
    ('t1', (T1[0], T1[1], T1[2], 900, 400, 1200)),
    ('t2', (T2[0], T2[1], T2[2], 900, 400, 1200)),
    ('switchgear', (SG[0], SG[1], 1900, SG[2], 400, SG[3])),
    ('door', (DN[0], DN[1], 1900, DN[2], 400, DN[3])),
]
CARVE_BLOCKS = ['Block_261', 'Block_180', 'Block_173', 'Block_192']
GUARDS = {
    'Guard_T1': (T1[0], T1[1], 880, 900, 400, 1200),
    'Guard_T2': (T2[0], T2[1], 880, 900, 400, 1200),
    'Guard_Switchgear': (SG[0], SG[1], 1900, 1920, 400, SG[3]),
    'Guard_Door': (DN[0], DN[1], 1900, 1920, 400, DN[3]),
}
OLD_ART = ['Induction_ReceiverPassage', 'Induction_ServiceBay', 'Induction_ServiceBayShutter', 'Induction_GateLuminaire2']
OLD_LIGHTS = ['Blue_Light_MidHall', 'Induction_UpperHall', 'Induction_PassageWorklight0', 'Induction_PassageWorklight1',
              'Induction_PassageWorklight2']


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


def subtract(b, c):
    """Box b minus box c, as up to six boxes. Boxes are [x0, x1, y0, y1, z0, z1]."""
    if c[0] >= b[1] or c[1] <= b[0] or c[2] >= b[3] or c[3] <= b[2] or c[4] >= b[5] or c[5] <= b[4]:
        return [b]
    out = []
    x0, x1 = max(b[0], c[0]), min(b[1], c[1])
    y0, y1 = max(b[2], c[2]), min(b[3], c[3])
    if b[0] < x0:
        out.append([b[0], x0, b[2], b[3], b[4], b[5]])
    if x1 < b[1]:
        out.append([x1, b[1], b[2], b[3], b[4], b[5]])
    if b[2] < y0:
        out.append([x0, x1, b[2], y0, b[4], b[5]])
    if y1 < b[3]:
        out.append([x0, x1, y1, b[3], b[4], b[5]])
    if b[4] < c[4]:
        out.append([x0, x1, y0, y1, b[4], c[4]])
    if c[5] < b[5]:
        out.append([x0, x1, y0, y1, c[5], b[5]])
    return out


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
                p = spawn_box(c.static_mesh, s, 'TH_%s_%d' % (name, i), c.get_material(0))
                rec['spawned'].append(p.get_actor_label())
            hide(rec, a)
            a.set_actor_enable_collision(False)
        cube = labels['Block_261'].static_mesh_component.static_mesh
        for g, box in GUARDS.items():
            p = spawn_box(cube, box, 'TH_' + g, visible=False, profile='InvisibleWall')
            rec['spawned'].append(p.get_actor_label())
    finally:
        save_record(full)
    les.save_current_level()
    return {k: len(v) for k, v in rec['pieces'].items()}


# ---- geometry --------------------------------------------------------------------------------------------
class Asm(ProfileAssembly):
    """ProfileAssembly with world-space boxes, cylinders and a north mirror (y -> 2800 - y)."""

    @staticmethod
    def my(y, m):
        return 2800.0 - y if m else y

    def box(self, mat, x0, x1, y0, y1, z0, z1, m=False, cut=0):
        y0, y1 = sorted((self.my(y0, m), self.my(y1, m)))
        if x1 - x0 < .01 or y1 - y0 < .01 or z1 - z0 < .01:
            return
        self.panel(mat, 'z', z0, z1, x0, x1, y0, y1, cut)

    def xprism(self, mat, x0, x1, pts, m=False):
        self.prism(mat, 'x', x0, x1, [(self.my(y, m), z) for y, z in pts])

    def zprism(self, mat, z0, z1, pts, m=False):
        self.prism(mat, 'z', z0, z1, [(x, self.my(y, m)) for x, y in pts])

    def cyl(self, mat, axis, lo, hi, cu, cv, r, n=16, m=False):
        if axis == 'z':
            cv = self.my(cv, m)
        elif axis == 'x':
            cu = self.my(cu, m)
        else:
            lo, hi = sorted((self.my(lo, m), self.my(hi, m)))
        self.prism(mat, axis, lo, hi, [(cu + r * math.cos(2 * math.pi * (i + .5) / n),
                                        cv + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)])


# vault half profile, d = distance in from the wall plane
VAULT_D = [(0, 1200), (190, 1470), (280, 1470), (280, 1730), (380, 1805), (460, 1805), (460, 1845)]
RIB_D = [(40, 1150), (215, 1400), (320, 1400), (320, 1670), (420, 1745)]


def profile(half):
    pts = [(YS + d, z) for d, z in half]
    return pts + [(YN - (y - YS), z) for y, z in reversed(pts)]


def vault(a):
    a.xprism('Cast', RIBS[0], XE, profile(VAULT_D) + [(YN, CAP), (YS, CAP)])


def ribs(a):
    for i, x in enumerate(RIBS):
        x0, x1 = x - RW, x + RW
        if i == 0:   # proscenium over the narthex: flat soffit on the old ceiling line
            pts = [(YS, F), (YS + 40, F), (YS + 40, SPRING), (YN - 40, SPRING), (YN - 40, F), (YN, F), (YN, CAP), (YS, CAP)]
        else:
            pts = [(YS, F)] + profile([(40, F)] + RIB_D) + [(YN, F), (YN, CAP), (YS, CAP)]
        a.xprism('Graphite', x0, x1, pts)


def rib_dressing(a):
    """Integrated amber light slots in each rib leg (the old amber columns, now part of the structure),
    ink plinths and a steel nosing on the rib arris."""
    for i, x in enumerate(RIBS):
        for m in (False, True):
            if m and i == 0:
                pass
            a.box('Ink', x - RW - 2, x + RW + 2, YS + 40, YS + 43, F, 480, m)          # plinth face
            a.box('Ink', x - 14, x + 14, YS + 40, YS + 42, 540, 1090, m)              # slot surround
            a.box('Amber', x - 6, x + 6, YS + 42, YS + 43.5, 556, 1074, m)             # amber slot
            a.box('Light', x - RW - 1, x - RW + 3, YS + 36, YS + 41, 480, 1140, m)    # nosing on both arrises
            a.box('Light', x + RW - 3, x + RW + 1, YS + 36, YS + 41, 480, 1140, m)
    # designation band on the east face of the proscenium
    a.box('Ink', RIBS[0] + RW, RIBS[0] + RW + 3, 1050, 1750, 1240, 1330)
    a.box('Cobalt', RIBS[0] + RW + 3, RIBS[0] + RW + 4, 1050, 1750, 1236, 1242)


def clerestory(a):
    """Artificial clerestory: a glowing amber band on each vault riser behind dark steel louvres, broken by the ribs.
    A warm-white linear slot runs under each light shelf and along the spine."""
    bays = [(RIBS[i] + RW, RIBS[i + 1] - RW) for i in range(len(RIBS) - 1)] + [(RIBS[-1] + RW, XE)]
    yr = YS + 280
    for x0, x1 in bays:
        for m in (False, True):
            a.box('Ink', x0, x1, yr, yr + 1, 1470, 1730, m)
            a.box('Amber', x0 + 20, x1 - 20, yr + 1, yr + 2, 1500, 1700, m)
            for z in range(1510, 1700, 24):
                a.xprism('Steel', x0 + 10, x1 - 10, [(yr + 1, z), (yr + 16, z - 7), (yr + 16, z - 3), (yr + 1, z + 4)], m)
            a.box('Lamp', x0 + 30, x1 - 30, YS + 222, YS + 240, 1467, 1469, m)       # shelf soffit slot
            a.box('Steel', x0, x1, YS - 1, YS + 6, 1188, 1206, m)                      # spring-line angle
        a.box('Lamp', x0, x1, 1385, 1415, 1843, 1844.5)                                # spine


def conductors(a):
    """Three-phase bus trunking along each haunch, a collector header and the core feed ring on the end wall,
    and the induction ring suspended over the crossing."""
    for m in (False, True):
        a.box('Light', RIBS[0] + RW, XE - 60, YS + 140, YS + 195, 1405, 1466, m)
        for x in range(int(RIBS[0] + 200), int(XE - 100), 260):
            a.box('Brass', x, x + 12, YS + 134, YS + 201, 1399, 1468, m)
        a.box('Cobalt', RIBS[0] + RW, XE - 60, YS + 195, YS + 196, 1420, 1426, m)
        # the trunk turns down the end wall into the header
        a.box('Light', XE - 60, XE, YS + 140, YS + 195, 1330, 1466, m)
    a.box('Steel', XE - 60, XE, YS + 140, YN - 140, 1330, 1395)                         # header
    a.box('Brass', XE - 64, XE - 60, YS + 160, YN - 160, 1350, 1375)
    yc, zc = 1400.0, 930.0
    a.sector('Steel', 'x', XE - 55, XE, yc, zc, 300, 385, 0, 360)                      # core feed ring
    a.sector('Cobalt', 'x', XE - 58, XE - 55, yc, zc, 372, 382, 0, 360)
    a.cyl('Ink', 'x', XE - 20, XE, yc, zc, 300, 48)
    a.sector('Heat', 'x', XE - 22, XE - 20, yc, zc, 70, 290, 0, 360)
    for k in range(16):                                                               # radial grille
        ang = 2 * math.pi * k / 16
        a.prism('Steel', 'x', XE - 40, XE - 22, [(yc + r * math.cos(ang + s * .03), zc + r * math.sin(ang + s * .03))
                                                 for r, s in ((70, -1), (295, -.25), (295, .25), (70, 1))])
    a.cyl('Brass', 'x', XE - 45, XE - 20, yc, zc, 70, 24)
    for k in range(8):
        ang = 2 * math.pi * (k + .5) / 8
        cy, cz = yc + 342 * math.cos(ang), zc + 342 * math.sin(ang)
        a.box('Brass', XE - 62, XE - 55, cy - 14, cy + 14, cz - 14, cz + 14)
    a.box('Light', XE - 50, XE, yc - 35, yc + 35, zc + 385, 1340)                        # riser from header to ring
    # induction ring over the crossing
    rx, ry = RING
    a.sector('Steel', 'z', 1500, 1560, rx, ry, 300, 360, 0, 360)
    a.sector('Amber', 'z', 1497, 1500, rx, ry, 318, 342, 0, 360)
    a.sector('Cobalt', 'z', 1560, 1562, rx, ry, 352, 360, 0, 360)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        cx, cy = rx + 330 * math.cos(ang), ry + 330 * math.sin(ang)
        a.box('Steel', cx - 5, cx + 5, cy - 5, cy + 5, 1560, 1806)
        a.box('Brass', cx - 16, cx + 16, cy - 16, cy + 16, 1540, 1572)


def clad(a, x0, x1, m=False, top=SPRING, slots=()):
    """Wall cladding on a stretch of the old wall plane: ink plinth, two courses of form-concrete panels over a dark
    backing (so the joints read as shadow gaps), and a steel cornice on the spring line. Max 4 cm proud."""
    if x1 - x0 < 5:
        return
    a.box('Ink', x0, x1, YS, YS + 1, 480, top - 20, m)
    a.box('Ink', x0, x1, YS, YS + 4, F, 480, m)
    n = max(1, round((x1 - x0) / 240))
    w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w + 1.5, x0 + (i + 1) * w - 1.5
        a.box('Cast', xa, xb, YS, YS + 3, 482, 878, m)
        a.box('Cast', xa, xb, YS, YS + 3, 882, top - 22, m)
    a.box('Steel', x0, x1, YS, YS + 6, top - 20, top, m)
    for sx in slots:
        a.box('Ink', sx - 14, sx + 14, YS + 3, YS + 4, 540, 1090, m)
        a.box('Amber', sx - 6, sx + 6, YS + 4, YS + 5, 556, 1074, m)


def walls(a):
    # south wall stretches between ribs and recesses
    for x0, x1, slots in ((XG + 60, RIBS[0] - RW, (5450, 5600)), (RIBS[0] + RW, T1[0], ()), (T1[1], RIBS[1] - RW, ()),
                          (RIBS[1] + RW, RIBS[2] - RW, ()), (RIBS[2] + RW, T2[0], ()), (T2[1], RIBS[3] - RW, ()),
                          (RIBS[3] + RW, XE, ())):
        clad(a, x0, x1, False, slots=slots)
    # north wall stretches (the links stay open)
    for x0, x1, slots in ((XG + 60, RIBS[0] - RW, (5450, 5600)), (RIBS[1] + RW, DN[0], ()), (DN[1], RIBS[2] - RW, ()),
                          (RIBS[2] + RW, SG[0], ()), (SG[1], RIBS[3] - RW, ())):
        clad(a, x0, x1, True, slots=slots)
    # end (core) wall, facing -x: same coursing, full height to the cap behind the vault
    a.panel('Ink', 'x', XE - 1, XE, YS, YN, 480, CAP)
    a.panel('Ink', 'x', XE - 4, XE, YS, YN, F, 480)
    for i in range(4):
        ya, yb = YS + i * 250 + 1.5, YS + (i + 1) * 250 - 1.5
        a.panel('Cast', 'x', XE - 3, XE, ya, yb, 482, 878)
        a.panel('Cast', 'x', XE - 3, XE, ya, yb, 882, CAP)
    # narthex soffit (old ceiling, kept at z 1200): ink panel with three transverse lamp slots
    a.box('Ink', XG + 60, RIBS[0] - RW, YS, YN, SPRING - 4, SPRING)
    for x in (5430, 5540, 5650):
        a.box('Lamp', x - 5, x + 5, YS + 60, YN - 60, SPRING - 5, SPRING - 4)
    # threshold liners in the two link openings (jambs flush, soffit band, blue reveal)
    for lx0, lx1 in ((5800.0, 6800.0), (8200.0, 8600.0)):
        for jx, face in ((lx0, 1), (lx1, -1)):
            a.box('Graphite', *sorted((jx, jx + 3 * face)), YN, YN + 120, F, SPRING)
            a.box('Glow', *sorted((jx + 3 * face, jx + 4 * face)), YN + 20, YN + 26, 460, 1150)
        a.box('Ink', lx0, lx1, YN, YN + 120, SPRING - 4, SPRING)
        a.box('Lamp', lx0 + 40, lx1 - 40, YN + 50, YN + 62, SPRING - 5, SPRING - 4)
        a.box('Glow', lx0 + 20, lx1 - 20, YN + 110, YN + 113, SPRING - 6, SPRING - 4)


def recess_frame(a, x0, x1, yb, head=SPRING, m=False):
    """Lining of a machinery recess: graphite back wall with steel ribs, chamfered cast jambs with blue reveals,
    a dropped lintel and an ink soffit with a lamp slot that lights the machine."""
    a.box('Graphite', x0, x1, yb, yb + 3, F, head, m)
    for rx in [x0 + (x1 - x0) * k / 6 for k in range(1, 6)]:
        a.box('Steel', rx - 8, rx + 8, yb + 3, yb + 14, F + 55, head - 10, m)
    for jx, s in ((x0, 1), (x1, -1)):
        a.box('Graphite', *sorted((jx, jx + 3 * s)), yb, YS, F, head, m)
        a.zprism('Cast', F, head, [(jx, YS), (jx, YS - 30), (jx + 30 * s, YS)] if s > 0 else
                 [(jx, YS), (jx - 30, YS), (jx, YS - 30)], m)
        a.box('Glow', *sorted((jx + 3 * s, jx + 4.5 * s)), YS - 70, YS - 64, F + 70, head - 60, m)
    a.box('Ink', x0, x1, yb, YS, head - 4, head, m)
    a.box('Graphite', x0, x1, YS - 30, YS, head - 50, head, m)
    a.box('Light', x0, x1, YS - 3, YS, head - 54, head - 48, m)
    a.box('Lamp', x0 + 40, x1 - 40, YS - 48, YS - 34, head - 52, head - 50, m)


def transformer(a, x0, x1, yb, back_radiators=False):
    """Oil-filled power transformer on a cast plinth inside its recess, front behind the old wall plane."""
    W = x1 - x0
    xc = (x0 + x1) / 2
    yf = 840.0
    td = min(yf - yb - 20, 180.0)
    tw = min(W * (0.6 if back_radiators else 0.44), 420.0)
    ty0 = yf - td
    # plinth with chamfered front and steel nosing
    a.xprism('Cast', x0 + 6, x1 - 6, [(yb + 3, F), (YS - 5, F), (YS - 5, 440), (YS - 20, 455), (yb + 3, 455)])
    a.box('Light', x0 + 6, x1 - 6, YS - 7, YS - 3, 436, 446)
    # cable trench grille in the plinth front
    a.box('Ink', x0 + 40, x1 - 40, YS - 60, YS - 25, 455, 456)
    # tank
    a.box('Ink', xc - tw / 2 - 10, xc + tw / 2 + 10, ty0 - 10, yf + 10, 455, 475, cut=6)
    a.panel('Struct', 'z', 475, 800, xc - tw / 2, xc + tw / 2, ty0, yf, 18)
    for z in (540, 620, 700):
        a.panel('Steel', 'z', z, z + 10, xc - tw / 2 - 3, xc + tw / 2 + 3, ty0 - 3, yf + 3, 20)
    a.panel('Steel', 'z', 800, 812, xc - tw / 2 - 8, xc + tw / 2 + 8, ty0 - 8, yf + 8, 22)
    a.box('Ink', xc - 70, xc + 70, yf, yf + 3, 640, 760)
    a.box('Cobalt', xc - 70, xc + 70, yf + 3, yf + 4, 742, 750)
    a.box('Ink', xc - tw / 2 + 20, xc - tw / 2 + 90, yf, yf + 16, 490, 580)              # cable box
    # radiators
    if back_radiators:
        banks = [(x0 + 50, x1 - 50, yb + 40, ty0 - 40)]
    else:
        bw = min((W - tw) / 2 - 70, 190)
        banks = [(xc + tw / 2 + 30, xc + tw / 2 + 30 + bw, ty0 + 10, yf - 20),
                 (xc - tw / 2 - 30 - bw, xc - tw / 2 - 30, ty0 + 10, yf - 20)]
    for bx0, bx1, by0, by1 in banks:
        if by1 - by0 < 40:
            continue
        a.box('Ink', bx0, bx1, by0, by1, 455, 478)
        fx = bx0 + 4
        while fx < bx1 - 6:
            a.panel('Steel', 'x', fx, fx + 4, by0 + 5, by1 - 5, 485, 772, 0)
            fx += 15
        for zh in (478, 778):
            a.cyl('Light', 'x', bx0 - 4, bx1 + 4, (by0 + by1) / 2, zh, 9, 10)
        if not back_radiators:
            near = bx0 if bx0 > xc else bx1
            a.cyl('Light', 'x', *sorted((near, xc + (tw / 2 if bx0 > xc else -tw / 2))), (by0 + by1) / 2, 778, 7, 10)
            a.cyl('Light', 'x', *sorted((near, xc + (tw / 2 if bx0 > xc else -tw / 2))), (by0 + by1) / 2, 500, 7, 10)
        else:
            for px in (bx0 + 60, (bx0 + bx1) / 2, bx1 - 60):
                a.cyl('Light', 'y', by1, ty0, px, 778, 7, 10)
    # HV bushings with brass busbars rising into the recess head
    by = yf - td * 0.55
    for k in (-1, 0, 1):
        bx = xc + k * tw * 0.3
        a.cyl('Steel', 'z', 812, 832, bx, by, 24)
        a.cyl('Bone', 'z', 832, 1040, bx, by, 14)
        for z in range(842, 1030, 21):
            a.cyl('Bone', 'z', z, z + 7, bx, by, 25)
        a.cyl('Brass', 'z', 1040, 1060, bx, by, 18)
        a.cyl('Brass', 'z', 1060, 1085, bx, by, 8)
        a.box('Brass', bx - 5, bx + 5, by - 5, by + 5, 1085, SPRING)
        a.cyl('Bone', 'z', 1120, 1135, bx, by, 13)
    # LV bushings along the front edge
    for k in (-1, 0, 1):
        lx = xc + k * 50
        a.cyl('Bone', 'z', 812, 860, lx, yf - 22, 8)
        for z in (822, 838):
            a.cyl('Bone', 'z', z, z + 5, lx, yf - 22, 13)
        a.cyl('Brass', 'z', 860, 870, lx, yf - 22, 9)
    # conservator on brackets, behind the bushings
    cy = ty0 + 20 if back_radiators else ty0 + 18
    cl0, cl1 = xc - tw * 0.4, xc + tw * 0.4
    a.cyl('Light', 'x', cl0, cl1, cy, 930, 26, 18)
    for ex in (cl0 - 4, cl1):
        a.cyl('Steel', 'x', ex, ex + 4, cy, 930, 29, 18)
    for ex in (cl0 + 30, cl1 - 30):
        a.box('Steel', ex - 6, ex + 6, cy - 6, cy + 6, 812, 906)
    a.cyl('Steel', 'z', 812, 905, cl0 + 70, cy + 10, 5, 8)
    # front railing (on the plinth, behind the guard plane)
    px = x0 + 40
    while px <= x1 - 39:
        a.box('Light', px - 3, px + 3, YS - 17, YS - 11, 455, 566)
        px += (x1 - x0 - 80) / max(1, round((x1 - x0 - 80) / 150))
    a.box('Bone', x0 + 37, x1 - 37, YS - 18, YS - 10, 558, 566)
    a.box('Light', x0 + 37, x1 - 37, YS - 16, YS - 12, 508, 513)


def switchgear_frame(a):
    x0, x1, yb, head = SG
    # north recess (mirrored helpers: build as if on the south wall, depth 150)
    recess_frame(a, x0, x1, 2800 - yb, head, m=True)
    a.box('Ink', x0 + 20, x1 - 20, YS - 150 + 3, YS - 140, F, F + 40, m=True)
    # door niche: graphite surround on the wall plane, lamp over the door
    dx0, dx1, dyb, dh = DN
    a.box('Graphite', dx0 - 30, dx0, YS, YS + 4, F, dh + 30, m=True)
    a.box('Graphite', dx1, dx1 + 30, YS, YS + 4, F, dh + 30, m=True)
    a.box('Graphite', dx0 - 30, dx1 + 30, YS, YS + 4, dh, dh + 30, m=True)
    a.box('Glow', dx0, dx1, YS + 4, YS + 5, dh + 8, dh + 12, m=True)
    a.box('Ink', dx0, dx1, 2800 - dyb, 2800 - dyb + 2, F, dh, m=True)
    a.box('Ink', dx0, dx1, 2800 - dyb, YS, dh - 3, dh, m=True)


def floor(a):
    """Floor plates continue the exterior ramp paving: steel plates, a cast margin at each wall, the ramp's central
    tread strip, blue runway lines that turn north into the east link, and cable trench grilles at the recesses."""
    x0, x1 = XG + 62, XE
    a.box('Walk', x0, x1, YS, YN, 398, 403)
    for m in (False, True):
        a.box('Graphite', x0, x1, YS, YS + 70, 398, 403.4, m)
        a.box('Steel', x0, x1, YS + 70, YS + 76, 398, 403.6, m)
    for rx0, rx1 in ((T1[0], T1[1]), (T2[0], T2[1])):
        a.box('Ink', rx0 + 10, rx1 - 10, YS, YS + 64, 398, 403.6)
        a.box('Grille', rx0 + 20, rx1 - 20, YS + 6, YS + 58, 398, 403.9)
    # central tread strip (as on the ramp), ending in a north-pointing arrow at the junction
    sx1 = 8250.0
    a.box('Ink', x0, sx1, 1345, 1455, 398, 403.7)
    x = x0 + 20
    i = 0
    while x < sx1 - 40:
        a.box('Trim', x, x + 22, 1352, 1448, 403.7, 404.4)
        if i % 2 == 0:
            a.box('Lamp', x + 27, x + 31, 1360, 1440, 403.7, 404.0)
        x += 40
        i += 1
    a.zprism('Bone', 403.7, 404.4, [(8300, 1360), (8460, 1360), (8460, 1300), (8560, 1400), (8460, 1500), (8460, 1440), (8300, 1440)][::1])
    # runway lines: y 1150 and 1650, turning north into the east link
    for ly, tx in ((1150.0, 8520.0), (1650.0, 8280.0)):
        a.box('Glow', x0, tx - 40, ly - 2, ly + 2, 403, 403.9)
        a.zprism('Glow', 403, 403.9, [(tx - 40, ly - 2), (tx - 40, ly + 2), (tx - 2, ly + 40), (tx + 2, ly + 40), (tx + 2, ly + 36), (tx - 36, ly - 2)])
        a.box('Glow', tx - 2, tx + 2, ly + 38, YN + 8, 403, 403.9)
    # threshold sills at both links and the gate: ink plate with bone dashes
    for lx0, lx1 in ((5800.0, 6800.0), (8200.0, 8600.0)):
        a.box('Ink', lx0, lx1, YN - 30, YN + 30, 398, 404.0)
        xx = lx0 + 20
        while xx < lx1 - 40:
            a.zprism('Bone', 404.0, 404.5, [(xx, YN - 20), (xx + 30, YN - 20), (xx + 50, YN + 20), (xx + 20, YN + 20)])
            xx += 80


def signage(rec):
    labels = own()
    ref = labels.get('Induction_UpperGateMark')
    rc = ref.text_render if ref else None
    out = []
    for name, text, loc, yaw, size in (
            ('TH_Mark_Hall', 'TRANSFORMER HALL  B', (RIBS[0] + RW + 5, 1400, 1268), 0, 62),
            ('TH_Mark_T1', 'T1', ((T1[0] + T1[1]) / 2, 845, 680), 90, 60),
            ('TH_Mark_T2', 'T2', ((T2[0] + T2[1]) / 2, 845, 680), 90, 60),
            ('TH_Mark_Core', 'CORE FEED  02', (XE - 6, 1400, 1450), 180, 56),
            ('TH_Mark_Switch', 'B-02  SWITCHROOM', ((DN[0] + DN[1]) / 2, YN - 6, DN[3] + 60), -90, 22)):
        a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(*loc), ue.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label(name)
        a.set_folder_path(FOLDER)
        t = a.text_render
        t.set_text(text)
        t.set_world_size(size)
        t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if rc:
            t.set_text_material(rc.text_material)
            t.set_font(rc.font)
            t.set_text_render_color(rc.text_render_color)
        t.set_collision_profile_name('NoCollision')
        rec['spawned'].append(name)
        out.append(name)
    return out


MATS = dict(
    Cast='/Game/BombingRun/Induction/Surfaces2/MI_S2_CastLight', Form='/Game/BombingRun/Induction/Surfaces2/MI_S2_FormConcrete_Authored',
    Graphite='/Game/BombingRun/Induction/Surfaces2/MI_S2_Graphite_Authored', Steel='/Game/BombingRun/Induction/Surfaces2/MI_S2_SteelDark',
    Light='/Game/BombingRun/Induction/Surfaces2/MI_S2_SteelLight', Struct='/Game/BombingRun/Induction/Surfaces2/MI_S2_Structural',
    Ink='/Game/BombingRun/Induction/Surfaces2/MI_S2_Ink', Cobalt='/Game/BombingRun/Induction/Surfaces2/MI_S2_Cobalt',
    Bone='/Game/BombingRun/Induction/Surfaces2/MI_S2_Bone', Brass='/Game/BombingRun/Induction/Materials/MI_Brass',
    Lamp='/Game/BombingRun/Induction/Materials/MI_Lamp', Heat='/Game/BombingRun/Induction/Materials/MI_Heat',
    Glow='/Game/BombingRun/Materials/Art/MI_emissive_Blue', Walk='/Game/SciFi_Cliff/Materials/Tiled/MI_floor',
    Trim='/Game/SF_Brutalist_city/Materials/MI_trim_01', Grille='/Game/Metal_Grille_Materials/Materials/M_Metal_Grille_3')


def bake(asm, mats, rec, collide):
    path = MESH_DIR + '/SM_TH_' + asm.name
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
    act = eas.spawn_actor_from_object(sm, ue.Vector(*asm.origin))
    act.set_actor_label('TH_' + asm.name)
    act.set_folder_path(FOLDER)
    c = act.static_mesh_component
    if collide:
        c.set_collision_profile_name('BlockAll')
    else:
        act.set_actor_enable_collision(False)
        c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(act.get_actor_label())
    rec['assets'].append(path)
    return act


def kit(rec, label, path, loc, yaw=0, scale=(1, 1, 1), pitch=0, roll=0):
    m = ue.load_asset(path)
    assert m, path
    a = eas.spawn_actor_from_object(m, ue.Vector(*loc), ue.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_scale3d(ue.Vector(*scale))
    a.set_actor_label('TH_' + label)
    a.set_folder_path(FOLDER + '/Kit')
    a.set_actor_enable_collision(False)
    for c in a.get_components_by_class(ue.StaticMeshComponent):
        c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(a.get_actor_label())
    return a


def kit_pieces(rec):
    # switchgear: the audition's winning combination, a kit machine wall inside a concrete recess
    x0, x1, yb, head = SG
    sw = kit(rec, 'SwitchgearWall', KIT + 'SRTUCTURE/WALL/SM_WALL_10', ((x0 + x1) / 2, yb - 28, F), yaw=180, scale=(0.98, 1, 1.12))
    # the kit's khaki paint fights the palette: repaint it in the hall's own steels, keep any glow slots
    paint = [ue.load_asset(MATS['Struct']), ue.load_asset(MATS['Steel'])]
    c = sw.static_mesh_component
    for i, mat in enumerate(c.get_materials()):
        nm = mat.get_name().lower() if mat else ''
        if not any(k in nm for k in ('emis', 'light', 'glow', 'glass')):
            c.set_material(i, paint[i % 2])
    kit(rec, 'SwitchgearTruss', KIT + 'PROP/OTHERS/SM_STEEL_01', ((x0 + x1) / 2, YN + 20, head - 4), yaw=0, scale=(1.36, 1, 1.4))
    # the BC door from the old service bay, now in its own niche
    kit(rec, 'SwitchroomDoor', BC + 'Door/SM_door', ((DN[0] + DN[1]) / 2, DN[2] - 18, F), yaw=0, scale=(0.95, 1, 1.0))
    # cable masses leaving each transformer into the trench, and control boxes on the recess jambs
    for tag, (rx0, rx1, yb2) in (('T1', T1), ('T2', T2)):
        xc = (rx0 + rx1) / 2
        kit(rec, tag + 'Cables', KIT + 'CABLE_PIPE/SM_CABLE_MASS_02', (xc - 150, 860, 470), yaw=90, scale=(0.8, 0.8, 0.8))
        kit(rec, tag + 'BoxL', KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', (rx0 + 4, 780, 640), yaw=90)
        kit(rec, tag + 'BoxR', KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', (rx1 - 4, 780, 640), yaw=-90)


def light(rec, cls, label, loc, rot, color, intensity, radius, shadows=False, **extra):
    a = eas.spawn_actor_from_class(cls, ue.Vector(*loc), ue.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
    a.set_actor_label('TH_' + label)
    a.set_folder_path(FOLDER + '/Lights')
    c = a.light_component
    c.set_editor_property('intensity_units', ue.LightUnits.CANDELAS)
    c.set_intensity(intensity)
    c.set_light_color(ue.LinearColor(*[v / 255 for v in color], 1))
    c.set_attenuation_radius(radius)
    c.set_cast_shadows(shadows)
    for k, v in extra.items():
        c.set_editor_property(k, v)
    rec['spawned'].append(a.get_actor_label())
    return a


AMBER = (255, 168, 92)
WARM = (255, 214, 170)
BLUE = (110, 160, 255)


def lights(rec):
    bays = [(RIBS[i] + RW, RIBS[i + 1] - RW) for i in range(len(RIBS) - 1)] + [(RIBS[-1] + RW, XE)]
    for i, (x0, x1) in enumerate(bays):
        for side, y in (('S', YS + 231), ('N', YN - 231)):
            light(rec, ue.RectLight, 'Shelf%d%s' % (i, side), ((x0 + x1) / 2, y, 1462), (-90, 0), AMBER, 110, 1700,
                  source_width=x1 - x0 - 60, source_height=20, barn_door_angle=60, barn_door_length=20)
    light(rec, ue.RectLight, 'Narthex', (5540, 1400, 1192), (-90, 0), WARM, 80, 1500, source_width=260, source_height=800)
    for tag, (x0, x1, yb) in (('T1', T1), ('T2', T2)):
        light(rec, ue.RectLight, tag + 'Wash', ((x0 + x1) / 2, YS - 40, 1140), (-62, -90), WARM, 120, 1200, True,
              source_width=x1 - x0 - 100, source_height=20)
        light(rec, ue.PointLight, tag + 'Glow', ((x0 + x1) / 2, yb + 60, 700), (0, 0), BLUE, 12, 500)
    light(rec, ue.PointLight, 'Ring', (RING[0], RING[1], 1440), (0, 0), AMBER, 160, 1700, True)
    light(rec, ue.PointLight, 'Spine', (7700, 1400, 1700), (0, 0), WARM, 70, 1800)
    light(rec, ue.PointLight, 'Core', (XE - 160, 1400, 930), (0, 0), (255, 120, 50), 90, 900)
    for lx in (6300.0, 8400.0):
        light(rec, ue.PointLight, 'Link%d' % lx, (lx, YN + 40, 1140), (0, 0), BLUE, 25, 650)
    light(rec, ue.RectLight, 'Switchgear', ((SG[0] + SG[1]) / 2, YN + 30, SG[3] - 12), (-60, 90), WARM, 50, 700,
          source_width=SG[1] - SG[0] - 80, source_height=15)


def clear_build(full):
    b = full.get('build')
    if not b:
        return
    labels = own()
    for l in b['spawned']:
        if l in labels:
            eas.destroy_actor(labels[l])
    for p in b['assets']:
        if db.does_asset_exist(p):
            db.delete_asset(p)
    restore_hidden(labels, b['hidden'])
    full.pop('build')


def amber():
    path = MESH_DIR + '/MI_TH_Amber'
    if not db.does_asset_exist(path):
        mi = ue.AssetToolsHelpers.get_asset_tools().create_asset('MI_TH_Amber', MESH_DIR, ue.MaterialInstanceConstant,
                                                                 ue.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property('parent', ue.load_asset('/Game/BombingRun/Materials/M_BRGlow'))
        ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, 'Color', ue.LinearColor(2.4, 1.0, 0.26, 1))
        ue.MaterialEditingLibrary.update_material_instance(mi)
        db.save_loaded_asset(mi)
    return ue.load_asset(path)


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
        assert all(mats.values()), [k for k, v in mats.items() if not v]
        o = (7000, 1400, 1000)
        groups = []
        for name, fn, collide in (('Vault', vault, True), ('Ribs', ribs, True), ('Conductors', conductors, True),
                                  ('RibDressing', rib_dressing, False), ('Clerestory', clerestory, False),
                                  ('Walls', walls, False), ('Floor', floor, False)):
            a = Asm(name, o)
            fn(a)
            groups.append((a, collide))
        for tag, (x0, x1, yb), back in (('T1', T1, False), ('T2', T2, True)):
            a = Asm(tag, ((x0 + x1) / 2, 700, 700))
            recess_frame(a, x0, x1, yb)
            transformer(a, x0, x1, yb, back)
            groups.append((a, False))
        a = Asm('Switchgear', (7400, 1950, 600))
        switchgear_frame(a)
        groups.append((a, False))
        for a, collide in groups:
            bake(a, mats, rec, collide)
        kit_pieces(rec)
        signage(rec)
        lights(rec)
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
        full.pop('carve')
    save_record(full)
    les.save_current_level()
    return 'reverted'


if __name__ == '__main__' or True:
    result = {}
    try:
        for s in globals().get('STAGES', []):
            result[s] = globals()['stage_' + s]()
        open(OUT, 'w').write('ok ' + json.dumps(result))
    except Exception:
        open(OUT, 'w').write(traceback.format_exc())
