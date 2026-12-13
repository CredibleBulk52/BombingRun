"""L4-A Transformer Hall: architectural development of the mid hall behind Gate 01 (blue base, Induction).

Works in /Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity. Never touches the Lvl_BRInduction_SpatialArt sublevel.
Milestone before this pass: Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreTransformerHall.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': ['carve', 'build']})

Stages
  carve    split the collision blocks around L4-A: raise the ceiling into the roof slab over x 5750..8600 and open
           the machinery recesses. The recesses are open to players (decision b2 of the collision pass; the guard
           planes that once sealed them are no longer made). Walls, door openings and floor keep their places.
  Collision: the architecture, transformers and switchgear are baked with their own triangles as collision, and
           every kit piece is placed solid (Tools/Art/Collision/solid.py), so a rebuild recreates all of it. Floor,
           floor detail, fan rotors, text and lights have none.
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
BAKE_DIR = MESH_DIR + '/Fidelity'   # fidelity pass bakes here; the PreHallFidelity milestone keeps the meshes in MESH_DIR
RECORD = 'C:/Dev/BombingRun/Tools/Art/TransformerHall/record.json'
OUT = 'C:/Dev/BombingRun/Saved/transformer_hall_out.txt'
FOLDER = 'Induction/TransformerHall'
KIT = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
BC = '/Game/SF_Brutalist_city/Meshes/'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
ProfileAssembly = runpy.run_path(str(Path(__file__).parent.parent / 'induction_geometry.py'))['ProfileAssembly']
FD = runpy.run_path(str(Path(__file__).parent / 'fidelity.py'))
lathe, tube, ring, disk, obox, quad, screen = (FD[k] for k in ('lathe', 'tube', 'ring', 'disk', 'obox', 'quad', 'screen'))
insulator, jagged, polar, polyline_tube = FD['insulator'], FD['jagged'], FD['polar'], FD['polyline_tube']
bolt_ring, bolt_row = FD['bolt_ring'], FD['bolt_row']
SOLID = runpy.run_path(str(Path(__file__).parent.parent / 'Collision' / 'solid.py'))   # collision that rebuilds with the art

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
OLD_ART = ['Induction_ReceiverPassage', 'Induction_ServiceBay', 'Induction_ServiceBayShutter', 'Induction_GateLuminaire2',
           'Induction_GateLuminaire1']     # its pair: hung 34 cm under the Gate 01 lintel with nothing holding it (QA 2026-12)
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
        # decision b2 (collision pass, 2026-12): the recesses are open and their contents collide, so the guard
        # planes are no longer spawned (GUARDS kept for reference)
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
            a.box('Ink', x0, x1, yr, yr + 1, 1471, 1730, m)          # 1 cm clear of the light shelf underside
            a.box('Amber', x0 + 20, x1 - 20, yr + 1, yr + 2, 1500, 1700, m)
            for z in range(1510, 1700, 24):
                a.xprism('Steel', x0 + 10, x1 - 10, [(yr + 1, z), (yr + 16, z - 7), (yr + 16, z - 3), (yr + 1, z + 4)], m)
            a.box('Lamp', x0 + 30, x1 - 30, YS + 222, YS + 240, 1466, 1468, m)       # shelf soffit slot, 2 cm under the shelf
            # spring-line angle: 2 cm proud of the wall cornice (no shared face) and 1 cm into the ribs at its ends
            a.box('Steel', x0 - 1, x1 + 1 if x1 < XE else x1, YS - 1, YS + 8, 1188, 1206, m)
        a.box('Lamp', x0, x1, 1385, 1415, 1843, 1844.5)                                # spine


def conductors(a):
    """Three-phase bus trunking along each haunch, a collector header and the core feed ring on the end wall,
    and the induction ring suspended over the crossing."""
    for m in (False, True):
        a.box('Light', RIBS[0] + RW, XE - 60, YS + 140, YS + 195, 1405, 1466, m)
        for x in range(int(RIBS[0] + 200), int(XE - 100), 260):
            a.box('Alu', x, x + 12, YS + 134, YS + 201, 1399, 1468, m)
        a.box('Cobalt', RIBS[0] + RW, XE - 60, YS + 195, YS + 196, 1420, 1426, m)
        # the trunk turns down the end wall into the header
        a.box('Light', XE - 60, XE, YS + 140, YS + 195, 1385, 1466, m)
    a.box('Steel', XE - 60, XE, YS + 140, YN - 140, 1385, 1445)                         # collector header
    a.box('Copper', XE - 64, XE - 60, YS + 160, YN - 160, 1402, 1427)
    for y in (1340, 1400, 1460):                                                       # feed straps to the aperture
        a.box('Copper', XE - 44, XE - 24, y - 9, y + 9, 1355, 1386)
    # induction ring over the crossing
    rx, ry = RING
    a.sector('Steel', 'z', 1500, 1560, rx, ry, 300, 360, 0, 360)
    a.sector('Amber', 'z', 1497, 1500, rx, ry, 318, 342, 0, 360)
    a.sector('Cobalt', 'z', 1560, 1562, rx, ry, 352, 360, 0, 360)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        cx, cy = rx + 330 * math.cos(ang), ry + 330 * math.sin(ang)
        a.box('Steel', cx - 5, cx + 5, cy - 5, cy + 5, 1560, 1806)
        a.box('Alu', cx - 16, cx + 16, cy - 16, cy + 16, 1540, 1572)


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


CHAMBER = (1100.0, 1700.0, 630.0, 1230.0)   # y0, y1, z0, z1 of the containment chamber cut into the east wall (x XE..XE+100;
                                            # PumpHall/fidelity2.py CORE_CHAMBER carves the block)
CHAMBER_DEPTH = 100.0


def end_panel(a, mat, x0, x1, y0, y1, z0, z1):
    """An end wall panel with the chamber opening left out."""
    cy0, cy1, cz0, cz1 = CHAMBER
    if cy0 >= y1 or cy1 <= y0 or cz0 >= z1 or cz1 <= z0:
        a.panel(mat, 'x', x0, x1, y0, y1, z0, z1)
        return
    ya, yb, za, zb = max(y0, cy0), min(y1, cy1), max(z0, cz0), min(z1, cz1)
    for p in ((y0, ya, z0, z1), (yb, y1, z0, z1), (ya, yb, z0, za), (ya, yb, zb, z1)):
        if p[1] - p[0] > .5 and p[3] - p[2] > .5:
            a.panel(mat, 'x', x0, x1, *p)


def walls(a):
    # south wall stretches between ribs and recesses
    for x0, x1, slots in ((XG + 60, RIBS[0] - RW, (5450, 5600)), (RIBS[0] + RW, T1[0], ()), (T1[1], RIBS[1] - RW, ()),
                          (RIBS[1] + RW, RIBS[2] - RW, ()), (RIBS[2] + RW, T2[0], ()), (T2[1], RIBS[3] - RW, ()),
                          (RIBS[3] + RW, XE, ())):
        clad(a, x0, x1, False, slots=slots)
    # north wall stretches (the links stay open)
    for x0, x1, slots in ((XG + 60, RIBS[0] - RW, (5450, 5600)), (RIBS[1] + RW, DN[0] - 0.5, ()), (DN[1] + 0.5, RIBS[2] - RW, ()),
                          (RIBS[2] + RW, SG[0], ()), (SG[1], RIBS[3] - RW, ())):
        clad(a, x0, x1, True, slots=slots)
    # end (core) wall, facing -x: same coursing, full height to the cap behind the vault, open behind the aperture
    # for the core containment chamber (CHAMBER; its corners hide behind the aperture's back plate, r >= 290)
    end_panel(a, 'Ink', XE - 1, XE, YS, YN, 480, CAP)
    end_panel(a, 'Ink', XE - 4, XE, YS, YN, F, 480)
    for i in range(4):
        ya, yb = YS + i * 250 + 1.5, YS + (i + 1) * 250 - 1.5
        end_panel(a, 'Cast', XE - 3, XE, ya, yb, 482, 878)
        end_panel(a, 'Cast', XE - 3, XE, ya, yb, 882, CAP)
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
    """Oil-filled power transformer on a cast plinth inside its recess, front behind the old wall plane.
    Fidelity pass: painted tank with stiffeners, bolted cover flange and access panel, gauges and rating plate,
    glazed porcelain bushings with sheds, copper terminals and overhead conductors on post insulators into a
    back-wall bus duct, fan-assisted radiators, conservator with breather, yellow safety rail."""
    W = x1 - x0
    xc = (x0 + x1) / 2
    yf = 840.0
    td = min(yf - yb - 20, 180.0)
    tw = min(W * (0.6 if back_radiators else 0.44), 420.0)
    ty0 = yf - td
    tx0, tx1 = xc - tw / 2, xc + tw / 2
    # plinth with chamfered front and steel nosing
    a.xprism('Cast', x0 + 6, x1 - 6, [(yb + 3, F), (YS - 5, F), (YS - 5, 440), (YS - 20, 455), (yb + 3, 455)])
    a.box('Light', x0 + 6, x1 - 6, YS - 7, YS - 3, 436, 446)
    a.box('Ink', x0 + 40, x1 - 40, YS - 60, YS - 25, 455, 456)
    # skid and tank
    a.box('Steel', tx0 - 10, tx1 + 10, ty0 - 10, yf + 10, 455, 475, cut=6)
    a.panel('Paint', 'z', 475, 800, tx0, tx1, ty0, yf, 18)
    for z in (540, 700):                                                                  # horizontal stiffener rings
        a.panel('Paint', 'z', z, z + 8, tx0 - 4, tx1 + 4, ty0 - 4, yf + 4, 20)
    sx = tx0 + 40
    while sx < tx1 - 30:                                                                  # vertical stiffeners, front
        if abs(sx - xc) > 80:
            a.box('Paint', sx - 4, sx + 4, yf, yf + 5, 478, 798)
        sx += 66
    a.panel('Paint', 'z', 800, 814, tx0 - 9, tx1 + 9, ty0 - 9, yf + 9, 22)                 # cover flange
    bolt_row(a, 'Alu', (tx0 - 4, yf + 5, 814), (tx1 + 4, yf + 5, 814), int(tw / 16), 'z', 1.6, 1.8)
    bolt_row(a, 'Alu', (tx0 - 4, yf + 9, 806), (tx1 + 4, yf + 9, 806), int(tw / 16), 'y', 1.6, 1.4)
    # designation plate (the T mark sits on it) and a rating plate
    a.box('Steel', xc - 75, xc + 75, yf, yf + 2, 635, 765)                              # plate frame
    a.box('Ink', xc - 70, xc + 70, yf + 2, yf + 3, 640, 760)
    a.box('Cobalt', xc - 70, xc + 70, yf + 3, yf + 3.4, 742, 750)
    for bx in (xc - 72, xc + 72):
        for bz in (638, 700, 762):
            lathe(a, 'Alu', (bx, yf + 2, bz), 'y', [(0, 0), (0, 1.3), (.8, 1.3), (.8, 0)], 6)
    a.box('Alu', xc + 26, xc + 76, yf, yf + 1.5, 582, 618)                             # rating plate (text is a sign)
    for bx in (xc + 28.5, xc + 73.5):
        for bz in (584.5, 615.5):
            lathe(a, 'Steel', (bx, yf + 1.5, bz), 'y', [(0, 0), (0, .8), (.4, .8), (.4, 0)], 6)
    # bolted access panel
    px0, px1, pz0, pz1 = xc - 72, xc - 8, 560, 625
    a.box('PaintLight', px0, px1, yf, yf + 2.5, pz0, pz1)
    for bx in (px0 + 5, px1 - 5):
        for bz in (pz0 + 5, (pz0 + pz1) / 2, pz1 - 5):
            lathe(a, 'Alu', (bx, yf + 2.5, bz), 'y', [(0, 0), (0, 1.6), (1.5, 1.6), (1.5, 0)], 6)
    tube(a, 'Steel', (px0 + 18, yf + 7, pz0 + 30), (px1 - 18, yf + 7, pz0 + 30), 1.2, 6)
    for hx in (px0 + 18, px1 - 18):
        tube(a, 'Steel', (hx, yf + 2.5, pz0 + 30), (hx, yf + 7.5, pz0 + 30), 1.2, 6)
    # temperature gauges (oil, winding)
    for gx in (tx1 - 60, tx1 - 30):
        g = (gx, yf, 735)
        lathe(a, 'Alu', g, 'y', [(0, 0), (0, 11), (5, 11), (5, 9), (2, 9)], 18)
        disk(a, 'Dial', g, 'y', 2.2, 9, 18)
        obox(a, 'Ink', (gx + 2.5, yf + 2.6, 737), (3.2, 0, -1.2), (0, .3, 0), (.6, 0, 1.6))
        a.box('LampGreen', gx - 1.5, gx + 1.5, yf, yf + 2, 715, 718)
    # cable box with lamp cluster and a copper earth strap down to the plinth
    a.box('PaintLight', tx0 + 20, tx0 + 90, yf, yf + 16, 490, 580)
    a.box('Ink', tx0 + 23, tx0 + 87, yf + 16, yf + 16.3, 493, 494)                          # door seam
    a.box('Ink', tx0 + 23, tx0 + 87, yf + 16, yf + 16.3, 576, 577)
    for hz in (500, 560):
        lathe(a, 'Steel', (tx0 + 21, yf + 16.5, hz), 'z', [(0, 0), (0, 1.4), (10, 1.4), (10, 0)], 8)
    obox(a, 'Steel', (tx0 + 84, yf + 18, 535), (1.2, 0, 0), (0, 1.6, 0), (0, 0, 7))         # latch
    for gx in (tx0 + 35, tx0 + 55, tx0 + 75):                                              # cable glands
        lathe(a, 'Alu', (gx, yf + 8, 490), (0, 0, -1), [(0, 0), (0, 5), (4, 5), (5, 3.5), (8, 3.5), (8, 0)], 10)
    for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampAmber')):
        a.box(lm, tx0 + 32 + k * 12, tx0 + 38 + k * 12, yf + 16, yf + 17.5, 566, 572)
    a.box('Copper', tx0 + 96, tx0 + 100, yf + 4, yf + 5, 456, 520)
    a.box('Copper', tx0 + 96, tx0 + 100, yf + 5, YS - 20, 455.6, 456.4)
    # radiators
    if back_radiators:
        banks = [(x0 + 50, x1 - 50, yb + 40, ty0 - 40)]
    else:
        bw = min((W - tw) / 2 - 70, 190)
        banks = [(tx1 + 30, tx1 + 30 + bw, ty0 + 10, yf - 20), (tx0 - 30 - bw, tx0 - 30, ty0 + 10, yf - 20)]
    fans = []
    for bx0, bx1, by0, by1 in banks:
        if by1 - by0 < 40:
            continue
        a.box('Steel', bx0, bx1, by0, by1, 455, 478)
        fx = bx0 + 4
        while fx < bx1 - 6:
            a.panel('Paint', 'x', fx, fx + 3, by0 + 5, by1 - 5, 485, 772, 0)
            a.panel('PaintLight', 'x', fx - .5, fx + 3.5, by0 + 2, by0 + 5, 485, 772, 0)   # pressed edge
            fx += 13
        for zh in (478, 778):
            a.cyl('PaintLight', 'x', bx0 - 4, bx1 + 4, (by0 + by1) / 2, zh, 9, 12)
            for ex in (bx0 - 6, bx1 + 2):
                a.cyl('Steel', 'x', ex, ex + 4, (by0 + by1) / 2, zh, 12, 12)
        if not back_radiators:
            near = bx0 if bx0 > xc else bx1
            for zz in (778, 500):
                a.cyl('PaintLight', 'x', *sorted((near, tx1 if bx0 > xc else tx0)), (by0 + by1) / 2, zz, 7, 12)
                for vx in (near + (8 if bx0 > xc else -16),):
                    a.cyl('Yellow', 'x', vx, vx + 8, (by0 + by1) / 2, zz, 9, 12)                  # isolating valves
            # fan-assisted cooling: shroud and guard here, the turning rotor is its own actor
            fxc = (bx0 + bx1) / 2
            for fz in (575, 700):
                c = (fxc, by1 + 2, fz)
                ring(a, 'PaintLight', c, 'y', 0, 12, 37, 40, n=24)
                for rr in (14, 26, 38):
                    ring(a, 'Steel', c, 'y', 18, 19.2, rr - .7, rr + .7, n=24)
                for k in range(4):
                    ang = math.radians(45 + 90 * k)
                    p = (fxc + 38 * math.cos(ang), by1 + 2 + 18.6, fz + 38 * math.sin(ang))
                    tube(a, 'Steel', (fxc, by1 + 20.6, fz), p, .7, 5)
                    q = (fxc + 39 * math.cos(ang), by1 + 2, fz + 39 * math.sin(ang))
                    tube(a, 'Steel', q, add3(q, (0, 18, 0)), .8, 5)
                obox(a, 'Steel', (fxc, by1 - 1, fz - 30), (5, 0, 0), (0, 3, 0), (0, 0, 8))
                fans.append((fxc, by1 + 2, fz))
        else:
            for px in (bx0 + 60, (bx0 + bx1) / 2, bx1 - 60):
                a.cyl('PaintLight', 'y', by1, ty0, px, 778, 7, 12)
                a.cyl('Yellow', 'y', by1 + 4, by1 + 12, px, 778, 9, 12)
    # HV bushings: steel turret and flange, glazed porcelain with alternating sheds, aluminium cap, copper stud
    by = yf - td * 0.55
    hv = [xc + k * tw * 0.3 for k in (-1, 0, 1)]
    for bx in hv:
        lathe(a, 'Paint', (bx, by, 812), 'z', [(0, 0), (0, 26), (14, 26), (14, 22), (20, 22), (20, 0)], 20)
        bolt_ring(a, 'Alu', (bx, by, 826), 'z', 24, 10, 1.6, 2.0)
        insulator(a, 'Porcelain', (bx, by, 832), 'z', 210, 13, 11, 25, 20, 20)
        lathe(a, 'Alu', (bx, by, 1042), 'z', [(0, 0), (0, 16), (6, 16), (14, 11), (18, 11), (18, 0)], 16)
        lathe(a, 'Copper', (bx, by, 1060), 'z', [(0, 0), (0, 5), (16, 5), (16, 0)], 10)
        obox(a, 'Copper', (bx, by, 1080), (7, 0, 0), (0, 7, 0), (0, 0, 4))                      # terminal clamp
    # overhead: conductors rise to post insulators hung from the soffit and run back into a wall-mounted bus duct
    duct_y0, duct_y1 = yb + 3, yb + 48
    a.box('Light', x0 + 30, x1 - 30, duct_y0, duct_y1, 1095, 1155)
    a.box('Ink', x0 + 30, x1 - 30, duct_y1, duct_y1 + 1, 1118, 1124)
    for sx2 in [x0 + 30 + k * (W - 60) / 6 for k in range(7)]:
        a.box('Alu', sx2 - 3, sx2 + 3, duct_y0, duct_y1 + 2, 1092, 1158)
    a.box('Light', x1 - 110, x1 - 50, duct_y0, YS - 30, 1150, 1196)                               # duct to the lintel
    for bx in hv:
        polyline_tube(a, 'Copper', [(bx, by, 1084), (bx, by, 1132), (bx, duct_y1, 1132)], 4.5, 10)
        lathe(a, 'Porcelain', (bx, by, 1196), (0, 0, -1),
              [(0, 0), (0, 9), (5, 9), (6, 7)] + sum([[(10 + 9 * i, 7), (11.5 + 9 * i, 15), (13.5 + 9 * i, 15),
                                                       (16 + 9 * i, 8)] for i in range(4)], []) + [(52, 7), (52, 0)], 16)
        obox(a, 'Alu', (bx, by, 1140), (8, 0, 0), (0, 8, 0), (0, 0, 4))
        lathe(a, 'Porcelain', (bx, duct_y1, 1132), 'y', [(0, 0), (0, 10), (4, 10), (5, 7), (9, 7), (10, 12),
                                                         (12, 12), (14, 7), (16, 7), (16, 0)], 14)
    # LV bushings along the front edge, copper flags and braided leads into the cable box
    for k in (-1, 0, 1):
        lx = xc + k * 50
        insulator(a, 'Porcelain', (lx, yf - 22, 814), 'z', 52, 7, 3, 13, 11, 14)
        obox(a, 'Copper', (lx, yf - 22, 872), (1.2, 0, 0), (0, 6, 0), (0, 0, 7))
    # conservator on brackets, Buchholz relay on its pipe, silica-gel breather and level gauge
    cy = ty0 + 18
    cl0, cl1 = xc - tw * 0.4, xc + tw * 0.4
    a.cyl('Paint', 'x', cl0, cl1, cy, 930, 26, 20)
    for ex in (cl0 - 5, cl1):
        lathe(a, 'Paint', (ex if ex < xc else ex, cy, 930), (-1, 0, 0) if ex < xc else (1, 0, 0),
              [(0, 0), (0, 29), (3, 29), (5, 22), (5, 0)], 20)
    disk(a, 'Dial', (cl1 + 5.2, cy, 930), 'x', 0, 10, 16)
    obox(a, 'Ink', (cl1 + 5.6, cy, 934), (0, 0, 0.3), (0, .8, 0), (0, 0, 4))
    for ex in (cl0 + 30, cl1 - 30):
        a.box('Steel', ex - 6, ex + 6, cy - 6, cy + 6, 812, 906)
    px = cl0 + 70
    tube(a, 'Paint', (px, cy + 10, 812), (px, cy + 10, 905), 5, 10)
    a.box('PaintLight', px - 12, px + 12, cy + 2, cy + 18, 850, 870)                            # Buchholz relay
    disk(a, 'Glass', (px, cy + 18.2, 860), 'y', 0, 5, 12)
    tube(a, 'Steel', (cl0 + 40, cy, 904), (cl0 + 40, cy, 870), 1.5, 6)                         # breather
    lathe(a, 'Alu', (cl0 + 40, cy, 840), 'z', [(0, 0), (0, 7), (4, 7), (4, 0)], 12)
    lathe(a, 'Gel', (cl0 + 40, cy, 844), 'z', [(0, 6), (22, 6)], 12)
    lathe(a, 'Alu', (cl0 + 40, cy, 866), 'z', [(0, 0), (0, 7), (4, 7), (4, 0)], 12)
    # front railing: steel posts, yellow top rail, mid rail and toe board
    px = x0 + 40
    while px <= x1 - 39:
        a.box('Steel', px - 3, px + 3, YS - 17, YS - 11, 455, 566)
        px += (x1 - x0 - 80) / max(1, round((x1 - x0 - 80) / 150))
    a.box('Yellow', x0 + 37, x1 - 37, YS - 18, YS - 10, 558, 566)
    a.box('Steel', x0 + 37, x1 - 37, YS - 16, YS - 12, 508, 513)
    a.box('Steel', x0 + 37, x1 - 37, YS - 16, YS - 14, 455, 467)
    # warning placard on the rail
    a.box('Yellow', xc + 150, xc + 196, YS - 10, YS - 9, 520, 552)                    # placard (text is a sign)
    a.box('Ink', xc + 150, xc + 196, YS - 9, YS - 8.8, 520, 522)
    return fans


def add3(p, q):
    return (p[0] + q[0], p[1] + q[1], p[2] + q[2])


def aperture(a):
    """Core feed 02: a geothermal energy transfer aperture on the east wall. A recessed plasma chamber (opaque swirl
    plus two additive veils turning against each other) inside two counter-rotating containment rings, a static
    collar, four electrode spokes with intermittent arcs, and a cast pedestal. Origin is the chamber centre, so the
    world-position materials turn about it. Depth from the wall: 0..96 cm at the spokes, 76 cm at the collar."""
    c, ax = (XE - 4, 1400.0, 930.0), (-1, 0, 0)     # 4 cm off the wall: the cladding stands 3 cm proud
    # Layers share one axis through c. Radial and depth clearances keep turning parts apart:
    #   plasma r<=304 h 30..42 | ring B r 300..336 h 8..50 | gap 6 | ring A r 342..394 h 6..56.6 | gap 4 |
    #   collar r 398..446 h 0..72 | spokes h 66..90 (static, 9 cm in front of ring A)
    ring(a, 'Ink', c, ax, 0, 1, 290, 446, n=72)                         # back plate, hidden behind the rings
    disk(a, 'PlasmaCore', c, ax, 30, 304, 72)                           # plasma sits near the front: no dark tunnel
    disk(a, 'PlasmaVeilA', c, ax, 36, 303, 72)
    disk(a, 'PlasmaVeilB', c, ax, 42, 302, 72)
    # inner ring B (counter-rotating): chamber lip with twelve teeth and six amber inserts
    ring(a, 'RingB', c, ax, 8, 46, 302, 332, n=96)
    for k in range(12):
        d0 = k * 30
        ring(a, 'RingB', c, ax, 40, 50, 300, 336, d0, d0 + 9, 2)
        if k % 2 == 0:                      # a thin indicator slit set into the tooth, not a lit plate
            ring(a, 'RingBGlow', c, ax, 49.7, 50.15, 316, 320, d0 + 2.5, d0 + 6.5, 2)
    # outer ring A: carrier ring with eight copper coil packs, each with a glowing front strip
    ring(a, 'RingA', c, ax, 6, 50, 344, 392, n=96)
    for k in range(8):
        d0 = k * 45 + 6
        ring(a, 'RingACu', c, ax, 12, 54, 342, 394, d0, d0 + 22, 4)
        ring(a, 'RingA', c, ax, 54, 56, 346, 390, d0 + 2, d0 + 20, 4)
        ring(a, 'RingA', c, ax, 56, 57, 346, 362, d0 + 2, d0 + 20, 4)     # raised edges either side of an inset
        ring(a, 'RingA', c, ax, 56, 57, 374, 390, d0 + 2, d0 + 20, 4)     # light slit (2026-12-13, was a lit plate)
        ring(a, 'RingAGlow', c, ax, 55.9, 56.4, 366, 370, d0 + 5, d0 + 17, 4)
    # static collar and lip
    ring(a, 'Steel', c, ax, 0, 64, 400, 440, n=96)
    ring(a, 'Light', c, ax, 64, 72, 398, 446, n=96)
    ring(a, 'Cobalt', c, ax, 66, 70, 446, 448, n=96)
    bolt_ring(a, 'Alu', polar(c, ax, 72, 0, 0), ax, 422, 32, 2.2, 2.2)
    # four electrode spokes clamped on the collar lip, copper tips reaching in over the plasma
    for k in range(4):
        dm = 45 + 90 * k
        ring(a, 'Graphite', c, ax, 72, 90, 398, 452, dm - 3.5, dm + 3.5, 3)   # clamp sits on the collar lip (h 72)
        ring(a, 'Steel', c, ax, 90, 92, 402, 446, dm - 2.5, dm + 2.5, 3)
        ring(a, 'Graphite', c, ax, 76, 86, 334, 398, dm - 1.6, dm + 1.6, 2)   # insulated arm out over the rings
        for bd in (-2.6, 2.6):
            lathe(a, 'Alu', polar(c, ax, 92, 430, dm + bd), ax, [(0, 0), (0, 2), (2, 2), (2, 0)], 6)
        tip0, tip1 = polar(c, ax, 80, 336, dm), polar(c, ax, 80, 306, dm)
        tube(a, 'Copper', tip0, tip1, 7, 12)
        lathe(a, 'Copper', tip1, sub3(polar(c, ax, 80, 286, dm), tip1), [(0, 0), (0, 7), (14, 2), (16, 0)], 12)
        for s, seed in ((1, k), (-1, k + 10)):
            end = polar(c, ax, 40 + 3 * s, 190 + 25 * s, dm + 9 * s)
            polyline_tube(a, 'Arc', jagged(polar(c, ax, 80, 288, dm), end, 5, 9, seed), 1.1, 5)
    # pedestal under the collar, with a hazard band
    a.xprism('Cast', XE - 58, XE, [(1170, F), (1630, F), (1630, 470), (1560, 505), (1240, 505), (1170, 470)])
    a.box('Hazard', XE - 59, XE - 58, 1180, 1620, 410, 440)
    a.box('Light', XE - 60, XE - 56, 1170, 1630, 466, 472)
    chamber(a, c, ax)                       # last, so the existing material slots keep their indices


def chamber(a, c, ax):
    """The containment chamber behind the aperture (2026-12-13): a 1 m deep, 290 cm radius drum cut into the hall's
    half of the east wall. Ink liner, three steel containment hoops with amber strips, four copper field pins on the
    back plate aimed at the ball, and a red-amber warning lamp band at the mouth. h runs out of the wall, so the
    chamber is h -4 .. -104 (the aperture origin is 4 cm off the wall)."""
    hb = -4 - CHAMBER_DEPTH + 1                                             # 1 cm proud of the block face behind
    ring(a, 'Ink', c, ax, hb, -2, 290, 300, n=72)                           # liner
    disk(a, 'Ink', c, ax, hb, 300, 72)                                      # back plate
    ring(a, 'Steel', c, ax, hb, hb + 6, 220, 290, n=72)                     # back flange
    for h in (-24, -50, -76):                                               # containment hoops
        ring(a, 'Steel', c, ax, h - 4, h + 4, 268, 290, n=72)
        ring(a, 'RingBGlow', c, ax, h - .5, h + .5, 267.6, 268.1, n=72)   # faint inset line, not a neon tube
    for k in range(4):                                                      # field pins on the back plate
        dm = 45 + 90 * k
        base = polar(c, ax, hb + 6, 150, dm)
        lathe(a, 'Steel', base, ax, [(0, 0), (0, 16), (6, 16), (8, 10), (8, 0)], 16)
        tube(a, 'Copper', polar(c, ax, hb + 14, 150, dm), polar(c, ax, hb + 44, 110, dm), 4, 10)
        lathe(a, 'Copper', polar(c, ax, hb + 44, 110, dm), sub3(polar(c, ax, hb + 50, 104, dm), polar(c, ax, hb + 44, 110, dm)),
              [(0, 0), (0, 5), (6, 2), (8, 0)], 10)
    for k in range(8):                                                      # warning lamps round the mouth
        d0 = k * 45 + 15
        ring(a, 'Steel', c, ax, -10, -4, 282, 290, d0, d0 + 14, 3)
        ring(a, 'Heat', c, ax, -9, -5, 280, 282, d0 + 2, d0 + 12, 3)


def sub3(p, q):
    return (p[0] - q[0], p[1] - q[1], p[2] - q[2])


def risers(a):
    """Bus risers from each transformer recess head up the vault haunch into the trunking (collide: within reach of
    a quad jump)."""
    pts = [(900, 1140), (935, 1140), (935, 1189), (1097.5, 1419.9), (1068.9, 1440), (900, 1200)]
    for x0, x1, yb in (T1, T2):
        rx = x1 - 80
        a.xprism('Light', rx - 30, rx + 30, pts)
        a.xprism('Cobalt', rx - 31, rx - 30, [(935, 1150), (936, 1150), (936, 1189), (935, 1189)])
        for f in (.15, .45, .75):
            y, z = 900 + 190 * f, 1200 + 270 * f
            a.xprism('Alu', rx - 33, rx + 33, [(y - 2, z - 2), (y + 28.6 + 2, z - 20.1), (y + 28.6 + 6, z - 14), (y + 4, z + 4)])


def diagnostics(a):
    """Core feed diagnostic console on the south wall beside the aperture (x 8250..8540): a wall-hung cabinet with
    recessed, glazed displays behind bezels, a hood, a sloped control desk with buttons, knobs and a key switch, a
    cable trunking down into the floor margin and a conduit up to the cornice. Front of the desk 44 cm off the wall;
    it collides (players can lean on it)."""
    y, x0, x1 = YS, 8250.0, 8540.0
    yb, yfr = y + 22, y + 26                                    # cabinet body front, front panel face
    a.box('PaintDark', x0 + 4, x1 - 4, y, yb - 5, 470, 800)      # body (displays sit in a 5 cm recess in front)
    a.box('PaintDark', x0 + 4, x1 - 4, yb - 5, yb, 470, 545)
    for sx in (x0, x1 - 4):                                     # side trims
        a.box('Steel', sx, sx + 4, y, yfr + 2, 466, 806)
    a.box('PaintDark', x0, x1, y, y + 44, 800, 808)             # hood
    a.box('Steel', x0, x1, y + 40, y + 44, 790, 800)
    # front panel around two display openings (H1 large, H2 small)
    h1, h2 = (8268.0, 8436.0, 592.0, 756.0), (8458.0, 8526.0, 668.0, 756.0)
    P = 'PaintDark'
    a.box(P, x0 + 4, x1 - 4, yb, yfr, 545, h1[2])
    a.box(P, x0 + 4, x1 - 4, yb, yfr, h1[3], 790)
    a.box(P, x0 + 4, h1[0], yb, yfr, h1[2], h1[3])
    a.box(P, h1[1], h2[0], yb, yfr, h1[2], h1[3])
    a.box(P, h2[1], x1 - 4, yb, yfr, h1[2], h1[3])
    a.box(P, h2[0], h2[1], yb, yfr, h1[2], h2[2])
    for hx0, hx1, hz0, hz1 in (h1, h2):
        # bezel: a raised graphite frame, a dark recess 3 cm deep, the display, glass in front
        for bx0, bx1, bz0, bz1 in ((hx0 - 5, hx1 + 5, hz0 - 5, hz0), (hx0 - 5, hx1 + 5, hz1, hz1 + 5),
                                   (hx0 - 5, hx0, hz0, hz1), (hx1, hx1 + 5, hz0, hz1)):
            a.box('Graphite', bx0, bx1, yfr, yfr + 1.5, bz0, bz1)
        for bx0, bx1, bz0, bz1 in ((hx0, hx1, hz0, hz0 + 1), (hx0, hx1, hz1 - 1, hz1), (hx0, hx0 + 1, hz0, hz1),
                                   (hx1 - 1, hx1, hz0, hz1)):
            a.box('Ink', bx0, bx1, yb - 4, yfr, bz0, bz1)           # recess walls
        a.box('Ink', hx0, hx1, yb - 5, yb - 4, hz0, hz1)
        for bx, bz in ((hx0 - 2.5, hz0 - 2.5), (hx1 + 2.5, hz0 - 2.5), (hx0 - 2.5, hz1 + 2.5), (hx1 + 2.5, hz1 + 2.5)):
            lathe(a, 'Alu', (bx, yfr + 1.5, bz), 'y', [(0, 0), (0, 1.4), (.8, 1.4), (.8, 0)], 6)
    screen(a, 'ScreenAmber', ((h1[0] + h1[1]) / 2, yb - 3.2, (h1[2] + h1[3]) / 2), (1, 0, 0), (0, 0, 1),
           h1[1] - h1[0] - 2, h1[3] - h1[2] - 2, (0, 1, 0))
    screen(a, 'ScreenCyan', ((h2[0] + h2[1]) / 2, yb - 3.2, (h2[2] + h2[3]) / 2), (1, 0, 0), (0, 0, 1),
           h2[1] - h2[0] - 2, h2[3] - h2[2] - 2, (0, 1, 0))
    # status lamps and breaker switches on the small display's column
    for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampGreen', 'LampAmber', 'LampRed')):
        lx = 8464 + k * 14
        lathe(a, 'Steel', (lx, yfr, 645), 'y', [(0, 0), (0, 4), (1.5, 4), (1.5, 0)], 10)
        disk(a, lm, (lx, yfr, 645), 'y', 1.8, 3, 10)
    for k in range(4):
        sx = 8462 + k * 17
        a.box('Ink', sx, sx + 12, yfr, yfr + 1, 596, 626)
        a.box('Light', sx + 3, sx + 9, yfr + 1, yfr + 4, 606 + (k % 2) * 8, 612 + (k % 2) * 8)
    # sloped control desk (top runs from the panel at z 545 down and out to z 528 at 44 cm)
    a.xprism('PaintDark', x0 + 6, x1 - 6, [(yb, 470), (y + 30, 470), (y + 44, 515), (y + 44, 528), (yfr, 545), (yb, 545)])
    a.box('Steel', x0 + 6, x1 - 6, y + 43, y + 45, 510, 529)                     # desk nosing
    n = (0, .687, .727)                                                         # outward normal of the desk top
    for k in range(10):                                                          # push buttons
        bx = 8290 + k * 12
        p0 = (bx, y + 33, 538.6)
        lathe(a, 'Steel', p0, n, [(0, 0), (0, 3.6), (1, 3.6), (1, 0)], 10)
        lathe(a, ('LampGreen', 'LampGreen', 'LampAmber', 'Rubber', 'Rubber')[k % 5], add3(p0, (0, .69, .73)), n,
              [(0, 0), (0, 2.6), (1.2, 2.4), (1.4, 0)], 10)
    for k in range(3):                                                           # rotary knobs with pointers
        p0 = (8440 + k * 22, y + 33, 538.6)
        lathe(a, 'Rubber', p0, n, [(0, 0), (0, 4.5), (3, 4), (3.5, 0)], 14)
        obox(a, 'Lamp', add3(p0, (1.8, 2.45, 2.6)), (1.6, 0, 0), (0, .3, -.28), (0, .2, .21))
    lathe(a, 'Alu', (8510, y + 33, 538.6), n, [(0, 0), (0, 3.5), (2, 3.5), (2, 1.5), (4, 1.5), (4, 0)], 12)   # key switch
    a.box('Yellow', 8268, 8388, yfr, yfr + .5, 765, 784)                         # label strip (text is a sign actor)
    # wall mount: trunking from the cabinet down into the floor margin, conduit up to the cornice
    a.box('Steel', 8380, 8420, y, y + 14, F, 470)
    for zz in (420, 450):
        a.box('Alu', 8378, 8422, y, y + 15, zz, zz + 4)
    for bx in (x0 + 30, x1 - 30):                                                # wall brackets under the desk
        a.xprism('Steel', bx - 3, bx + 3, [(y, 440), (y + 4, 440), (y + 36, 468), (y + 36, 472), (y, 472)])
    tube(a, 'Steel', (8510, y + 9, 808), (8510, y + 9, 1178), 3, 10)
    for zz in (900, 1050):
        a.box('Alu', 8504, 8516, y, y + 13, zz, zz + 3)


def floor_detail(a):
    """Inspection hatches in the floor plates (flush, +1 cm)."""
    for hx, hy in ((6295, 1030), (8345, 1030)):
        a.box('Light', hx - 45, hx + 45, hy - 45, hy + 45, 403, 404.2)
        a.box('Ink', hx - 41, hx + 41, hy - 41, hy + 41, 404.2, 404.4)
        a.box('Steel', hx - 39, hx + 39, hy - 39, hy + 39, 404.2, 404.6)
        a.box('Yellow', hx + 20, hx + 34, hy - 5, hy + 5, 404.6, 405.2)
        for sx in (-34, 34):
            for sy in (-34, 34):
                lathe(a, 'Alu', (hx + sx, hy + sy, 404.6), 'z', [(0, 0), (0, 1.5), (.8, 1.5), (.8, 0)], 6)


def fan_rotor(a):
    """Cooling fan rotor around the origin, blowing along +y (rotates in its material)."""
    lathe(a, 'FanY', (0, 0, 0), 'y', [(0, 0), (0, 9), (9, 9), (14, 5), (16, 0)], 14)
    for k in range(5):
        t = 2 * math.pi * k / 5
        e, g = (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t))
        p = [add3(add3(mul3(e, 8), mul3(g, 6)), (0, 9, 0)), add3(add3(mul3(e, 8), mul3(g, -6)), (0, 3, 0)),
             add3(add3(mul3(e, 34), mul3(g, -10)), (0, 4, 0)), add3(add3(mul3(e, 34), mul3(g, 10)), (0, 10, 0))]
        quad(a, 'FanY', p)
        quad(a, 'FanY', p[::-1])


def mul3(p, s):
    return (p[0] * s, p[1] * s, p[2] * s)


def switchgear_frame(a):
    x0, x1, yb, head = SG
    # north recess (mirrored helpers: build as if on the south wall, depth 150)
    recess_frame(a, x0, x1, 2800 - yb, head, m=True)
    a.box('Ink', x0 + 20, x1 - 20, YS - 150 + 3, YS - 140, F, F + 40, m=True)
    # door niche: graphite surround on the wall plane, lamp over the door
    dx0, dx1, dyb, dh = DN
    a.box('Graphite', dx0 - 30, dx0, YS, YS + 5, F, dh + 30, m=True)          # 5 cm proud: the cladding plinth is 4
    a.box('Graphite', dx1, dx1 + 30, YS, YS + 5, F, dh + 30, m=True)
    a.box('Graphite', dx0 - 30, dx1 + 30, YS, YS + 5, dh, dh + 30, m=True)
    a.box('Glow', dx0, dx1, YS + 5, YS + 6, dh + 8, dh + 12, m=True)
    a.box('Ink', dx0, dx1, 2800 - dyb, 2800 - dyb + 2, F, dh, m=True)
    a.box('Ink', dx0, dx1, 2800 - dyb, YS, dh - 3, dh, m=True)
    cubicles(a)


def cubicles(a):
    """Medium-voltage switchgear line-up in the north recess (world y, front faces -y toward the hall). Panel 4 is
    open for maintenance: door off, copper busbars showing, amber beacon and a yellow tag."""
    x0, x1, yb, head = SG
    yf, yback = 1934.0, yb - 6
    n = 6
    w = (x1 - x0 - 30) / n
    a.box('Ink', x0 + 15, x1 - 15, yf + 6, yback, F, F + 14)
    a.box('Steel', x0 + 15, x1 - 15, yf - 6, yback, 836, 846)
    for i in range(n):
        cx0, cx1 = x0 + 15 + i * w + 1, x0 + 15 + (i + 1) * w - 1
        cxm = (cx0 + cx1) / 2
        open_ = i == 3
        if not open_:
            a.box('PaintLight', cx0, cx1, yf + 4, yback, F + 14, 836)
        a.box('Ink', cx1, cx1 + 2, yf + 2, yback, F + 14, 836)                          # panel joint shadow
        for z in range(796, 830, 7):                                                     # top vents
            a.box('Steel', cx0 + 14, cx1 - 14, yf + 1, yf + 4, z, z + 3)
        if open_:
            # door off: a 60 cm deep bay, dark back plate, three copper bars on porcelain stand-offs
            a.box('PaintLight', cx0, cx1, yf + 62, yback, F + 14, 836)
            a.box('Ink', cx0 + 6, cx1 - 6, yf + 60, yf + 62, 430, 780)
            for xx0, xx1 in ((cx0, cx0 + 6), (cx1 - 6, cx1)):
                a.box('PaintLight', xx0, xx1, yf + 4, yf + 62, F + 14, 836)
            a.box('PaintLight', cx0, cx1, yf + 4, yf + 62, 780, 836)
            a.box('PaintLight', cx0, cx1, yf + 4, yf + 62, F + 14, 430)
            for bz in (520, 600, 680):
                a.box('Copper', cx0 + 12, cx1 - 12, yf + 30, yf + 38, bz, bz + 10)
                for bx in (cx0 + 30, cxm, cx1 - 30):
                    insulator(a, 'Porcelain', (bx, yf + 60, bz + 5), (0, -1, 0), 22, 4, 2, 8, 7, 10)
            # withdrawn breaker truck on the bay floor, contact arms facing the busbars
            a.box('PaintDark', cx0 + 18, cx1 - 18, yf + 10, yf + 44, 436, 500)
            a.box('PaintLight', cx0 + 18, cx1 - 18, yf + 9, yf + 10, 440, 496)
            for bx in (cx0 + 30, cxm, cx1 - 30):
                tube(a, 'Copper', (bx, yf + 44, 482), (bx, yf + 56, 482), 2.4, 8)
                lathe(a, 'Copper', (bx, yf + 56, 482), 'y', [(0, 0), (0, 3.6), (3, 3.6), (3, 0)], 8)
            for wx in (cx0 + 24, cx1 - 24):
                for wy in (yf + 16, yf + 38):
                    lathe(a, 'Rubber', (wx - 2, wy, 438), 'x', [(0, 0), (0, 4), (4, 4), (4, 0)], 10)
            # control wiring loom down the left cheek, earthing leads clamped on the bars (earthed for work)
            for k in range(4):
                tube(a, ('Ink', 'Rubber', 'Ink', 'Copper')[k], (cx0 + 9 + k * 2.6, yf + 52, 440), (cx0 + 9 + k * 2.6, yf + 52, 776), 1.1, 6)
            for zz in (500, 620, 740):
                a.box('Steel', cx0 + 7, cx0 + 21, yf + 49, yf + 55, zz, zz + 3)
            for k, bz in enumerate((520, 600, 680)):
                polyline_tube(a, 'Yellow', [(cx1 - 26, yf + 30, bz + 5), (cx1 - 18, yf + 22, bz - 10),
                                            (cx1 - 12, yf + 20, 470 + k * 6)], 1.4, 6)
                obox(a, 'Alu', (cx1 - 26, yf + 29, bz + 5), (2.5, 0, 0), (0, 1.5, 0), (0, 0, 6))
            a.box('Copper', cx1 - 14, cx1 - 8, yf + 14, yf + 24, 460, 494)               # earth bar
            a.box('Yellow', cxm - 15, cxm + 15, yf + 3, yf + 4, 700, 740)                 # lock-out tag on the frame
            tube(a, 'Ink', (cxm, yf + 2.8, 740), (cxm, yf + 4, 778), .6, 4)
            lathe(a, 'LampAmber', (cxm, yf + 20, 846), 'z', [(0, 0), (0, 6), (10, 6), (12, 3), (12, 0)], 12)
            continue
        a.box('PaintLight', cx0 + 8, cx1 - 8, yf + 1, yf + 4, 440, 785)                  # door
        for bx0, bx1, bz0, bz1 in ((cx0 + 8, cx1 - 8, 440, 444), (cx0 + 8, cx1 - 8, 781, 785),
                                   (cx0 + 8, cx0 + 12, 444, 781), (cx1 - 12, cx1 - 8, 444, 781)):
            a.box('PaintLight', bx0, bx1, yf + .2, yf + 1, bz0, bz1)                      # pressed door edge
        a.box('Ink', cx0 + 12, cx1 - 12, yf + .6, yf + 1, 612, 613.5)                      # door split line
        for hz in (470, 612, 755):                                                        # hinges
            lathe(a, 'Steel', (cx0 + 9, yf, hz), 'z', [(0, 0), (0, 1.8), (12, 1.8), (12, 0)], 8)
        for z in range(452, 492, 7):                                                      # lower vents
            a.box('Steel', cx0 + 20, cx1 - 20, yf + .2, yf + 1, z, z + 3)
        # mimic diagram: bus bar, breaker and earth-switch symbols
        a.box('Ink', cxm - 28, cxm + 28, yf + .6, yf + 1, 700, 770)
        a.box('Cobalt', cxm - 1.5, cxm + 1.5, yf + .4, yf + .6, 702, 760)
        a.box('Cobalt', cxm - 26, cxm + 26, yf + .4, yf + .6, 760, 763)
        a.box('Dial', cxm - 6, cxm + 6, yf + .3, yf + .4, 724, 736)                         # breaker (closed)
        a.box('Ink', cxm - 4, cxm + 4, yf + .2, yf + .3, 726, 734)
        a.box('LampGreen' if i != 5 else 'LampRed', cxm - 3, cxm + 3, yf + .1, yf + .2, 727, 733)
        a.box('Cobalt', cxm + 1.5, cxm + 14, yf + .4, yf + .6, 712, 714)                    # earth switch
        a.box('Cobalt', cxm + 12, cxm + 14, yf + .4, yf + .6, 704, 712)
        for k in range(3):
            a.box('Cobalt', cxm + 13 - (3 - k) * 1.6, cxm + 13 + (3 - k) * 1.6, yf + .4, yf + .6, 702 - k * 2.6, 703 - k * 2.6)
        # small status display, recessed behind a graphite bezel and glass
        sx, sz = cxm - 12, 650
        for bx0, bx1, bz0, bz1 in ((sx - 14, sx + 14, sz - 11, sz - 8), (sx - 14, sx + 14, sz + 8, sz + 11),
                                   (sx - 14, sx - 11, sz - 8, sz + 8), (sx + 11, sx + 14, sz - 8, sz + 8)):
            a.box('Graphite', bx0, bx1, yf - .8, yf + 1, bz0, bz1)
        screen(a, 'ScreenGreen', (sx, yf + .3, sz), (1, 0, 0), (0, 0, 1), 22, 16, (0, -1, 0))
        lamps = ('LampGreen', 'LampGreen', 'LampRed' if i == 5 else 'LampGreen')
        for k, lm in enumerate(lamps):
            lathe(a, 'Steel', (cxm + 6 + k * 9, yf + 1, 650), (0, -1, 0), [(0, 0), (0, 3.4), (1.2, 3.4), (1.2, 0)], 10)
            disk(a, lm, (cxm + 6 + k * 9, yf + 1, 650), (0, -1, 0), 1.4, 2.6, 10)
        # ammeter and control selector
        lathe(a, 'Steel', (cxm - 12, yf + 1, 598), (0, -1, 0), [(0, 0), (0, 9), (2.5, 9), (2.5, 7.5), (1, 7.5)], 16)
        disk(a, 'Dial', (cxm - 12, yf + 1, 598), (0, -1, 0), 1.2, 7.5, 16)
        obox(a, 'Ink', (cxm - 13.5, yf - .4, 600), (2.6, 0, 1.4), (0, .2, 0), (-.25, 0, .45))
        lathe(a, 'Rubber', (cxm + 14, yf + 1, 598), (0, -1, 0), [(0, 0), (0, 5), (3, 4.5), (3.5, 0)], 14)
        obox(a, 'Lamp', (cxm + 14, yf - 2.6, 600.5), (.6, 0, 0), (0, .3, 0), (0, 0, 2.5))
        lathe(a, 'Yellow', (cxm, yf + 1, 540), (0, -1, 0), [(0, 0), (0, 9), (3, 9), (3, 0)], 16)   # racking point
        obox(a, 'Ink', (cxm, yf - 3, 540), (7, 0, 0), (0, 1, 0), (0, 0, 1.6))
        # warning triangle sticker
        tx, tz = cxm - 30, 512
        quad(a, 'Yellow', [(tx - 9, yf + .1, tz - 7), (tx + 9, yf + .1, tz - 7), (tx, yf + .1, tz + 9), (tx, yf + .1, tz + 9)], (0, -1, 0))
        quad(a, 'Ink', [(tx - .9, yf, tz - 3), (tx + .9, yf, tz - 3), (tx + .9, yf, tz + 4), (tx - .9, yf, tz + 4)], (0, -1, 0))
        quad(a, 'Ink', [(tx - .9, yf, tz - 5.5), (tx + .9, yf, tz - 5.5), (tx + .9, yf, tz - 4), (tx - .9, yf, tz - 4)], (0, -1, 0))
        tube(a, 'Steel', (cx1 - 16, yf - 5, 560), (cx1 - 16, yf - 5, 660), 1.4, 6)            # handle
        for hz in (560, 660):
            tube(a, 'Steel', (cx1 - 16, yf + 1, hz), (cx1 - 16, yf - 5, hz), 1.2, 6)
        a.box('Alu', cxm - 22, cxm + 22, yf + .5, yf + 1, 775, 784)                          # ID plate (text is a sign)
        for bx in (cxm - 20, cxm + 20):
            lathe(a, 'Steel', (bx, yf + .5, 779.5), (0, -1, 0), [(0, 0), (0, .9), (.5, .9), (.5, 0)], 6)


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
    # central tread strip (as on the ramp). Its end arrow pointed east into the containment unit and was removed
    # (2026-12-13, wayfinding standard): the runway lines and Tools/Art/Wayfinding's chevrons carry the turn north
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
            ('TH_Mark_Core', 'CONTAINMENT  02', (XE - 6, 1400, 1520), 180, 56),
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
    out += small_print(rec, rc)
    return out


DARK = (18, 18, 20)
WHITE = (225, 228, 230)


def small_print(rec, rc):
    """Readable text on the plates, placards and tags (text render actors, no collision)."""
    items = []
    for tag, (x0, x1, yb), rating in (('T1', T1, ('T1   33 / 11 kV', '25 MVA   ONAF   Dyn11', 'OIL 18 500 L   No. 0417')),
                                      ('T2', T2, ('T2   33 / 11 kV', '40 MVA   ONAF   Dyn11', 'OIL 26 000 L   No. 0418'))):
        xc, yf = (x0 + x1) / 2, 840.0
        for k, line in enumerate(rating):
            items.append(('TH_Rating%s_%d' % (tag, k), line, (xc + 51, yf + 1.7, 610 - k * 9), 90, 3.6 if k else 4.2, DARK))
        items.append(('TH_Placard%s_0' % tag, 'DANGER', (xc + 173, YS - 8.6, 543), 90, 8, DARK))
        items.append(('TH_Placard%s_1' % tag, '33 000 V', (xc + 173, YS - 8.6, 531), 90, 6, DARK))
    x0, x1 = SG[0], SG[1]
    w, yf = (x1 - x0 - 30) / 6, 1934.0
    names = ('P1  INCOMER T1', 'P2  FEEDER L4-B', 'P3  BUS SECTION', None, 'P5  INCOMER T2', 'P6  AUX SUPPLY')
    for i, nm in enumerate(names):
        cxm = x0 + 15 + (i + .5) * w
        if nm:
            items.append(('TH_Panel%d' % (i + 1), nm, (cxm, yf + .2, 779.5), -90, 4.6, DARK))
        else:
            for k, (line, sz) in enumerate((('DANGER', 5.2), ('DO NOT', 4.2), ('OPERATE', 4.2), ('MEN AT WORK', 2.8))):
                items.append(('TH_Tag%d' % k, line, (cxm, yf + 2.6, 732 - k * 8.5), -90, sz, DARK))
    items.append(('TH_DiagLabel', 'CONTAINMENT  02   FIELD MONITOR', (8328, YS + 26.8, 774.5), 90, 5, DARK))
    out = []
    for name, text, loc, yaw, size, col in items:
        a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(*loc), ue.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label(name)
        a.set_folder_path(FOLDER + '/Labels')
        t = a.text_render
        t.set_text(text)
        t.set_world_size(size)
        t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if rc:
            t.set_text_material(rc.text_material)
            t.set_font(rc.font)
        t.set_text_render_color(ue.Color(r=col[0], g=col[1], b=col[2], a=255))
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


def bake(asm, mats, rec, collide, spawn=True):
    path = BAKE_DIR + '/SM_TH_' + asm.name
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
    act.set_actor_label('TH_' + asm.name)
    act.set_folder_path(FOLDER)
    c = act.static_mesh_component
    if collide:
        c.set_collision_profile_name('BlockAll')
    else:
        act.set_actor_enable_collision(False)
        c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(act.get_actor_label())
    return act


def kit(rec, label, path, loc, yaw=0, scale=(1, 1, 1), pitch=0, roll=0, solid=True):
    """Place a pack mesh. solid: it collides, through its fitted-collision copy (Collision/solid.py)."""
    m = ue.load_asset(path)
    assert m, path
    a = eas.spawn_actor_from_object(m, ue.Vector(*loc), ue.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_scale3d(ue.Vector(*scale))
    a.set_actor_label('TH_' + label)
    a.set_folder_path(FOLDER + '/Kit')
    if solid:
        SOLID['make_solid'](a)
    else:
        a.set_actor_enable_collision(False)
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(a.get_actor_label())
    return a


def kit_pieces(rec):
    # switchgear: the audition's winning combination, a kit machine wall inside a concrete recess
    x0, x1, yb, head = SG
    kit(rec, 'SwitchgearTruss', KIT + 'PROP/OTHERS/SM_STEEL_01', ((x0 + x1) / 2, YN + 20, head - 4), yaw=0, scale=(1.36, 1, 1.4))
    # the BC door from the old service bay, now in its own niche
    kit(rec, 'SwitchroomDoor', BC + 'Door/SM_door', ((DN[0] + DN[1]) / 2, DN[2] - 18, F), yaw=0, scale=(0.95, 1, 1.0))
    # cable masses leaving each transformer into the trench, and control boxes on the recess jambs
    for tag, (rx0, rx1, yb2) in (('T1', T1), ('T2', T2)):
        xc = (rx0 + rx1) / 2
        kit(rec, tag + 'Cables', KIT + 'CABLE_PIPE/SM_CABLE_MASS_02', (xc - 150, 860, 470), yaw=90, scale=(0.8, 0.8, 0.8))
        bl = kit(rec, tag + 'BoxL', KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', (rx0 + 20, 780, 640), yaw=90, roll=-90)    # stood up, door facing into the bay
        br = kit(rec, tag + 'BoxR', KIT + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', (rx1 - 20, 780, 640), yaw=-90, roll=-90)
        SOLID['seat'](bl, 'x', rx0 + 3.2, -1)          # on the jamb lining (3 cm), not sunk into it
        SOLID['seat'](br, 'x', rx1 - 3.2, 1)
    props(rec)


def repaint(actor, screen=None):
    """Swap the kit's khaki paints for the hall's steels; screens get an animated display material."""
    paint = [ue.load_asset(MATS['Struct']), ue.load_asset(MATS['Steel']), ue.load_asset(MATS['Light'])]
    c = actor.static_mesh_component
    for i, mat in enumerate(c.get_materials()):
        nm = mat.get_name().lower() if mat else ''
        if 'emis' in nm or 'screen' in nm:
            if screen:
                c.set_material(i, screen)
        elif not any(k in nm for k in ('light', 'glow', 'glass', 'decal')):
            c.set_material(i, paint[i % 3])


def props(rec):
    """Maintenance storytelling inside the recesses (behind the guard planes, so nothing stands in a route)."""
    fm = FD['materials']()
    x0, x1, yb = T2
    t = kit(rec, 'T2Terminal', KIT + 'PROP/COMPUTER/SM_COMPUTER_01', (x0 + 68, 790, 455 + 78), yaw=-90)
    repaint(t, fm['ScreenCyan'])
    j = kit(rec, 'T2Jack', KIT + 'PROP/MACHINE/SM_JACK_BODY', (x1 - 62, 720, 455 + 51), yaw=30, scale=(.8, .8, .8))
    SOLID['seat'](j, 'z', 455.1, -1)                  # standing on the T2 plinth (it hovered 12 cm over it)
    repaint(j)
    sx0, sx1, syb, shead = SG
    jb = kit(rec, 'T1Junction', KIT + 'PROP/BRACKET/SM_CONNECTION_DEVICE_01', ((T1[0] + T1[1]) / 2 + 250, T1[2] + 20, 1010))
    repaint(jb)
    tb = kit(rec, 'T1Toolcase', KIT + 'PROP/BARREL/SM_BARREL_02', (T1[1] - 150, 862, 455 + 25), yaw=90, scale=(1.3, 1.3, 1.3))
    SOLID['seat'](tb, 'z', 456.2, -1)                 # standing on the plinth ledge, not sunk 9 cm into it
    repaint(tb)


def light(rec, cls, label, loc, rot, color, intensity, radius, shadows=False, **extra):
    a = eas.spawn_actor_from_class(cls, ue.Vector(*loc), ue.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
    a.set_actor_label('TH_' + label)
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
    light(rec, ue.PointLight, 'Core', (XE - 130, 1400, 930), (0, 0), (255, 128, 52), 110, 1100)
    light(rec, ue.PointLight, 'Diagnostics', (8395, YS + 120, 760), (0, 0), (255, 170, 90), 5, 300)
    for lx in (6300.0, 8400.0):
        light(rec, ue.PointLight, 'Link%d' % lx, (lx, YN + 40, 1140), (0, 0), BLUE, 25, 650)
    light(rec, ue.RectLight, 'Switchgear', ((SG[0] + SG[1]) / 2, YN + 30, SG[3] - 12), (-60, 90), WARM, 28, 700,
          source_width=SG[1] - SG[0] - 80, source_height=15)
    light(rec, ue.PointLight, 'OpenPanel', (SG[0] + 15 + (SG[1] - SG[0] - 30) / 6 * 3.5, YN + 40, 770), (0, 0), WARM, 2, 220)


def clear_build(full):
    b = full.get('build')
    if not b:
        return
    labels = own()
    spawned = set(b['spawned'])
    for act in eas.get_all_level_actors():      # every actor with a spawned label: a mesh and a light can share one
        if act.get_actor_label() in spawned and str(act.get_folder_path()).startswith(FOLDER):
            eas.destroy_actor(act)
    for p in b['assets']:
        if p.startswith(BAKE_DIR + '/') and db.does_asset_exist(p):   # never delete the milestone's meshes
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
        mats.update(FD['materials'](globals().get('REBUILD_MATS', False)))
        assert all(mats.values()), [k for k, v in mats.items() if not v]
        o = (7000, 1400, 1000)
        groups = []
        for name, fn, collide in (('Vault', vault, True), ('Ribs', ribs, True), ('Conductors', conductors, True),
                                  ('RibDressing', rib_dressing, True), ('Clerestory', clerestory, True),
                                  ('Walls', walls, True), ('Floor', floor, False), ('Risers', risers, True),
                                  ('Diagnostics', diagnostics, True), ('FloorDetail', floor_detail, False)):
            a = Asm(name, o)
            fn(a)
            groups.append((a, collide))
        a = Asm('Aperture', (XE - 4, 1400, 930))
        aperture(a)
        groups.append((a, True))
        fans = []
        for tag, (x0, x1, yb), back in (('T1', T1, False), ('T2', T2, True)):
            a = Asm(tag, ((x0 + x1) / 2, 700, 700))
            recess_frame(a, x0, x1, yb)
            fans += transformer(a, x0, x1, yb, back)
            groups.append((a, True))
        a = Asm('Switchgear', (7400, 1950, 600))
        switchgear_frame(a)
        groups.append((a, True))
        for a, collide in groups:
            bake(a, mats, rec, collide)
        fa = Asm('FanRotor', (0, 0, 0))
        fan_rotor(fa)
        fsm = bake(fa, mats, rec, False, spawn=False)
        for i, p in enumerate(fans):
            act = eas.spawn_actor_from_object(fsm, ue.Vector(*p))
            act.set_actor_label('TH_Fan%d' % i)
            act.set_folder_path(FOLDER + '/Fans')
            act.set_actor_enable_collision(False)
            act.static_mesh_component.set_collision_profile_name('NoCollision')
            rec['spawned'].append(act.get_actor_label())
        kit_pieces(rec)
        signage(rec)
        lights(rec)
    finally:
        save_record(full)
    les.save_current_level()
    return dict(spawned=len(rec['spawned']), assets=len(rec['assets']), hidden=list(rec['hidden']))


def stage_rebake():
    """Rebuild baked hall meshes in place (REBAKE, default the walls and the aperture): actors, transforms, collision
    and per-actor material overrides stay (slots keep their order; new ones are appended, taking their material from
    MATS, and slots no longer used are dropped)."""
    ensure_level()
    mats = {k: ue.load_asset(p) for k, p in MATS.items()}
    mats['Amber'] = amber()
    mats.update(FD['materials'](False))
    fns = dict(Walls=(walls, (7000, 1400, 1000)), Aperture=(aperture, (XE - 4, 1400, 930)), Floor=(floor, (7000, 1400, 1000)))
    out = {}
    for name in globals().get('REBAKE', ['Walls', 'Aperture']):
        fn, o = fns[name]
        a = Asm(name, o)
        fn(a)
        sm = ue.load_asset(BAKE_DIR + '/SM_TH_' + name)
        old = {str(x.material_slot_name): x.material_interface for x in sm.get_editor_property('static_materials')}
        order = [k for k in old if k in a.parts] + [k for k in a.parts if k not in old]   # dropped slots go
        slot = {k: old.get(k) or mats[k] for k in order}
        mesh = ue.DynamicMesh()
        for k in order:
            verts, norms, uvs, tris = a.parts[k]
            mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs,
                                                                            triangles=tris), order.index(k))
        before = sm.get_num_triangles(0)
        opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False, enable_recompute_tangents=True,
                                                       replace_materials=True, new_materials=[slot[k] for k in order])
        _, outcome = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD(), False)
        assert outcome == ue.GeometryScriptOutcomePins.SUCCESS, str(outcome)
        sm.set_editor_property('static_materials', [ue.StaticMaterial(material_interface=slot[k], material_slot_name=k)
                                                    for k in order])
        assert db.save_loaded_asset(sm)
        out[name] = (before, sm.get_num_triangles(0), len(order))
    return out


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
