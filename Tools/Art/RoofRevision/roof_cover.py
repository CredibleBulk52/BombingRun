"""Roof defence pass for both Induction bases: cover, clutter and danger on the back half of each roof.

Roof routes (blue frame, roof top z 2000):
- Attackers arrive by the relay bridge onto the front gap (x 5300, y +-1000), the yard pad (lands on the south strip),
  the control-wing shaft pad (comes up at 7300,-2600), or by a throw.
- They then cross the roof to the roof hole (x 12400-13900, y +-1000), which drops to the goal.
- Before this pass, the back half (x 10200-12300, added when the base was lengthened) was open paving.

The layout aims to make the last 20 m slow and exposed for attackers, and to give defenders high ground over it:
- Overwatch galleries: two raised steel decks (3 m) flank the hole, with a solid front parapet and a team light strip.
  Stairs climb on the outer sides; players can walk underneath.
- Cover field (x 10450-11250): transformer skids and blast walls. Attackers hop between them, but the last
  10 m before the hole is open ground under the galleries.
- Heat vents: two open relief vents in front of the hole frame. They are lethal (BRHazardVolume), and a loose ball
  that rolls in is sent home. Three lanes stay open: the centre (0.9 m either side of the axis) and both sides.
- Edge pipe racks along the side edges keep balls on the roof, and stop players sprinting down the edges.
- Lamps on the galleries and a warm glow over each vent.

Everything is built in the blue frame and placed twice: the blue actor, and a red twin turned 180 degrees at (-x, -y).
The red twin is tagged RedBase and RedOf=<blue label>, and its team glow is crimson. Each piece is a static mesh
with simple box collision that matches its solid parts. Fine detail (bushings, rails, lamp heads) is visual only.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RoofRevision/roof_cover.py')
    ns['build']()     # writes the meshes, (re)places blue and red actors, hazards and lights
    ns['clear']()     # removes everything this pass placed (tag RoofCover)
"""
import math
import runpy
from pathlib import Path
from types import SimpleNamespace

import unreal as ue

ART = Path('C:/Dev/BombingRun/Tools/Art')
K = SimpleNamespace(**runpy.run_path(str(ART / 'induction_kit.py')))
FIT = runpy.run_path(str(ART / 'CollisionFit/stage.py'))
DEST = '/Game/BombingRun/Induction/Roof/Cover/'
TAG = 'RoofCover'
FOLDER = 'Prototype/Roof/Cover'
ROOF, DECK = 2000.0, 2002.0
MAT = {
    'Graphite': '/Game/BombingRun/Induction/Surfaces2/MI_S2_Graphite_Authored',
    'FCast': '/Game/BombingRun/Induction/Surfaces2/MI_S2_CastLight',
    'Ink': '/Game/BombingRun/Induction/Surfaces2/MI_S2_Ink',
    'FSteel': '/Game/BombingRun/Induction/Surfaces2/MI_S2_SteelDark',
    'FSteelLight': '/Game/BombingRun/Induction/Surfaces2/MI_S2_SteelLight',
    'Haze': '/Game/BombingRun/Induction/Roof/MI_StackThroat',
    'GlowB': '/Game/BombingRun/Materials/Art/MI_emissive_Blue',
    'Corr': '/Game/BombingRun/Induction/Court/MI_Corrugated',
    'Lamp': '/Game/BombingRun/Induction/Materials/MI_Lamp',
    'Tread': '/Game/BombingRun/Materials/Foundry/MI_Foundry_Tread',
}
RED_GLOW = '/Game/BombingRun/Induction/RedTeam/MI_emissive_Crimson'
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)


# ---- small geometry helpers -----------------------------------------------------------------------
def xcyl(a, mat, x0, x1, cy, cz, r, n=16):
    """A horizontal cylinder along x"""
    rings = []
    for x in (x0, x1):
        rings.append([(x, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
    a.solid(mat, rings)


def ycyl(a, mat, y0, y1, cx, cz, r, n=16):
    rings = []
    for y in (y0, y1):
        rings.append([(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
    a.solid(mat, rings)


def rail(a, boxes, x0, x1, y0, y1, z0, top=110.0, post=200.0):
    """A guard rail along x or y: posts, mid and top rail. One thin collision plane for the whole run."""
    along_x = (x1 - x0) >= (y1 - y0)
    length = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, int(round(length / post)))
    for k in range(n + 1):
        t = k / n
        if along_x:
            px = x0 + (x1 - x0) * t
            a.box('FSteel', px - 3, px + 3, y0, y1, z0, z0 + top)
        else:
            py = y0 + (y1 - y0) * t
            a.box('FSteel', x0, x1, py - 3, py + 3, z0, z0 + top)
    for zz, h in ((z0 + top - 6, 6), (z0 + top * 0.5, 4)):
        a.box('FSteelLight', x0, x1, y0, y1, zz, zz + h)
    a.box('FSteel', x0, x1, y0, y1, z0, z0 + 12)          # toe board
    boxes.append((x0, x1, y0, y1, z0, z0 + top))


# ---- pieces (north/positive-y version; s = -1 builds the south one) -------------------------------
GAL = dict(x0=12450.0, x1=13850.0, yi=1500.0, yo=2900.0, top=2300.0)


def gallery(s):
    g = GAL
    x0, x1, top = g['x0'], g['x1'], g['top']
    yi, yo = s * g['yi'], s * g['yo']
    ylo, yhi = min(yi, yo), max(yi, yo)
    a = K.Asm('RoofCov_Gallery' + ('N' if s > 0 else 'S'), ((x0 + x1) / 2, s * 2300.0, ROOF))
    boxes = []
    # deck: steel frame with a grated walking surface
    a.box('FSteel', x0, x1, ylo, yhi, top - 28, top - 8)
    a.box('Tread', x0 + 4, x1 - 4, ylo + 4, yhi - 4, top - 8, top)
    boxes.append((x0, x1, ylo, yhi, top - 28, top))
    for (bx0, bx1, by0, by1) in ((x0, x1, ylo, ylo + 20), (x0, x1, yhi - 20, yhi), (x0, x0 + 20, ylo, yhi),
                                 (x1 - 20, x1, ylo, yhi), (x0 + 690, x0 + 710, ylo, yhi)):
        a.box('FSteel', bx0, bx1, by0, by1, top - 58, top - 28)          # edge and mid beams
    # columns on cast footings
    for cx in (x0 + 20, x0 + 700, x1 - 20):
        for cy in (ylo + 20, yhi - 20):
            a.box('FCast', cx - 30, cx + 30, cy - 30, cy + 30, ROOF - 2, DECK + 18)
            a.box('FSteel', cx - 15, cx + 15, cy - 15, cy + 15, DECK + 18, top - 58)
            boxes.append((cx - 15, cx + 15, cy - 15, cy + 15, ROOF, top - 58))
            for k in (-1, 1):                                               # knee braces
                a.box('FSteel', cx - 4, cx + 4, cy - 4 + k * 20, cy + 4 + k * 20, top - 160, top - 58)
    # front parapet facing the court: a solid steel plate with a cap and the team light strip
    a.box('FSteelLight', x0, x0 + 12, ylo, yhi, top, top + 110)
    a.box('FSteel', x0 - 4, x0 + 16, ylo, yhi, top + 110, top + 118)
    for k in range(8):
        py = ylo + (yhi - ylo) * (k + 0.5) / 8
        a.box('FSteel', x0 + 12, x0 + 22, py - 4, py + 4, top, top + 108)  # stiffeners on the defender side
    a.box('GlowB', x0 - 2, x0, ylo + 40, yhi - 40, top + 86, top + 94)
    boxes.append((x0, x0 + 12, ylo, yhi, top, top + 118))
    # rails: the hole side full length, the outer side up to the stair landing, the back open for dropping off
    land0 = x1 - 400
    rail(a, boxes, x0 + 12, x1, min(yi, yi + s * 6), max(yi, yi + s * 6), top)
    rail(a, boxes, x0 + 12, land0, min(yo, yo - s * 6), max(yo, yo - s * 6), top)
    # stair on the outer side, rising toward the back and landing beside the deck
    sy0, sy1 = (yo, yo + s * 290)
    sylo, syhi = min(sy0, sy1), max(sy0, sy1)
    n = 15
    rise = (top - ROOF) / n
    run0, run1 = land0 - 1050, land0
    tread = (run1 - run0) / n
    for k in range(1, n + 1):
        xa = run0 + (k - 1) * tread
        z1 = ROOF + k * rise
        a.box('FCast', xa, xa + tread, sylo + 10, syhi - 10, ROOF - 2, z1 - 4)   # one cast column per step
        a.box('Tread', xa, xa + tread, sylo + 10, syhi - 10, z1 - 4, z1)
        a.box('FSteel', xa - 2, xa + 4, sylo + 10, syhi - 10, z1 - 6, z1)   # nosing
        boxes.append((xa, run1, sylo + 10, syhi - 10, ROOF, z1))
    a.box('FCast', run1, x1, sylo + 10, syhi - 10, ROOF - 2, top - 4)       # landing
    a.box('Tread', run1, x1, sylo + 10, syhi - 10, top - 4, top)
    boxes.append((run1, x1, sylo + 10, syhi - 10, ROOF, top))
    # stringer walls and the outer stair rail
    for wy in ((syhi - 10, syhi) if s > 0 else (sylo, sylo + 10),):
        for k in range(1, n + 1):
            xa = run0 + (k - 1) * tread
            a.box('FSteel', xa, xa + tread, wy[0], wy[1], ROOF - 2, ROOF + k * rise + 10)
    ow = (syhi - 6, syhi) if s > 0 else (sylo, sylo + 6)
    for k in range(0, n + 1, 3):
        xa = run0 + k * tread
        a.box('FSteel', xa - 3, xa + 3, ow[0], ow[1], ROOF + k * rise, ROOF + k * rise + 105)
    # sloped handrail as short steps (visual only)
    for k in range(n):
        xa = run0 + k * tread
        a.box('FSteelLight', xa, xa + tread, ow[0], ow[1], ROOF + (k + 1) * rise + 99, ROOF + (k + 1) * rise + 105)
        boxes.append((xa, xa + tread, ow[0], ow[1], ROOF + (k + 1) * rise, ROOF + (k + 1) * rise + 105))
    a.box('FSteelLight', run1, x1, ow[0], ow[1], top + 99, top + 105)
    boxes.append((run1, x1, ow[0], ow[1], top, top + 105))
    # lamp posts at the two front corners and one at the back
    for lx, ly in ((x0 + 30, ylo + 30 if s < 0 else yhi - 30), (x0 + 30, yhi - 30 if s < 0 else ylo + 30)):
        a.box('FSteel', lx - 5, lx + 5, ly - 5, ly + 5, top, top + 320)
        a.box('FSteel', lx - 5, lx + 45, ly - 5, ly + 5, top + 310, top + 320)
        a.box('Lamp', lx + 15, lx + 45, ly - 12, ly + 12, top + 296, top + 310)
    # cable tray down the inner column line to the deck (visual)
    a.box('FSteel', x1 - 60, x1 - 30, ylo + 40, yhi - 40, top - 40, top - 30)
    return a, boxes


def skid(s):
    """A rooftop transformer on a cast plinth: radiators on both long sides, bushings and a conservator on top"""
    x0, x1, ya, yb = 10450.0, 11050.0, s * 1500.0, s * 2150.0
    ylo, yhi = min(ya, yb), max(ya, yb)
    a = K.Asm('RoofCov_Skid' + ('N' if s > 0 else 'S'), ((x0 + x1) / 2, (ylo + yhi) / 2, ROOF))
    boxes = []
    a.box('FCast', x0, x1, ylo, yhi, ROOF - 2, DECK + 28)
    a.box('FSteelLight', x0 + 40, x1 - 40, ylo + 90, yhi - 90, DECK + 28, DECK + 200)
    a.box('FSteel', x0 + 34, x1 - 34, ylo + 84, yhi - 84, DECK + 196, DECK + 210)
    for side, face in ((ylo + 90, -1.0), (yhi - 90, 1.0)):
        for k in range(10):
            fx = x0 + 70 + k * 46
            a.box('FSteel', fx, fx + 6, min(side, side + face * 80), max(side, side + face * 80), DECK + 50, DECK + 185)
        a.box('FSteel', x0 + 60, x1 - 60, min(side, side + face * 82), max(side, side + face * 82), DECK + 185, DECK + 193)
    for k in range(3):
        bx = x0 + 160 + k * 140
        a.lathe('FCast', bx, (ylo + yhi) / 2, [(DECK + 210, 22), (DECK + 250, 18), (DECK + 255, 24), (DECK + 280, 16),
                                                (DECK + 285, 22), (DECK + 300, 12)], n=12)
    ycyl(a, 'FSteelLight', ylo + 120, yhi - 120, x1 - 90, DECK + 260, 32)
    a.box('Lamp', x0 + 36, x0 + 40, (ylo + yhi) / 2 - 10, (ylo + yhi) / 2 + 10, DECK + 150, DECK + 166)
    boxes.append((x0, x1, ylo, yhi, ROOF, DECK + 28))
    boxes.append((x0 + 40, x1 - 40, ylo + 10, yhi - 10, ROOF, DECK + 210))
    return a, boxes


def blast_wall(s):
    """Precast blast panels between steel H-posts, with a top rail"""
    x0, x1, ya, yb = 11150.0, 11260.0, s * 2700.0, s * 3700.0
    ylo, yhi = min(ya, yb), max(ya, yb)
    a = K.Asm('RoofCov_Wall' + ('N' if s > 0 else 'S'), ((x0 + x1) / 2, (ylo + yhi) / 2, ROOF))
    boxes = []
    a.box('Graphite', x0 - 10, x1 + 10, ylo - 10, yhi + 10, ROOF - 2, DECK + 10)
    for k in range(4):
        pa, pb = ylo + k * 250 + 6, ylo + (k + 1) * 250 - 6
        a.box('FCast', x0 + 15, x1 - 15, pa, pb, DECK + 10, DECK + 165)
        a.box('Ink', x0 + 13, x0 + 15, pa + 20, pb - 20, DECK + 60, DECK + 64)
    for k in range(5):
        py = ylo + k * 250
        a.box('FSteel', x0, x1, py - 8, py + 8, DECK + 10, DECK + 175)
    a.box('FSteel', x0 + 10, x1 - 10, ylo, yhi, DECK + 175, DECK + 185)
    boxes.append((x0, x1, ylo - 8, yhi + 8, ROOF, DECK + 185))
    return a, boxes


def cabinets(s):
    """Small junction cabinets and a cable reel near the side edges"""
    a = K.Asm('RoofCov_Cabinets' + ('N' if s > 0 else 'S'), (10900.0, s * 4300.0, ROOF))
    boxes = []
    for cx, cy in ((10500.0, s * 4300.0), (10640.0, s * 4300.0)):
        a.box('Graphite', cx - 55, cx + 55, cy - 40, cy + 40, ROOF - 2, DECK + 12)
        a.box('FSteelLight', cx - 50, cx + 50, cy - 35, cy + 35, DECK + 12, DECK + 165)
        a.box('FSteel', cx - 54, cx + 54, cy - 39, cy + 39, DECK + 165, DECK + 172)
        a.box('Ink', cx - 51, cx - 50, cy - 25, cy + 25, DECK + 30, DECK + 150)
        a.box('Lamp', cx - 52, cx - 50, cy + 18, cy + 26, DECK + 140, DECK + 148)
        boxes.append((cx - 55, cx + 55, cy - 40, cy + 40, ROOF, DECK + 172))
    rx, ry = 11300.0, s * 4500.0
    ycyl(a, 'FSteel', ry - 60, ry - 50, rx, DECK + 75, 75)                  # reel flanges
    ycyl(a, 'FSteel', ry + 50, ry + 60, rx, DECK + 75, 75)
    ycyl(a, 'Ink', ry - 50, ry + 50, rx, DECK + 75, 55)
    boxes.append((rx - 75, rx + 75, ry - 60, ry + 60, ROOF, DECK + 150))
    return a, boxes


RACKS = [(10350.0, 11650.0), (12050.0, 13350.0), (13750.0, 14450.0)]


def edge_racks(s):
    """Low pipe racks along the side edge, with gaps to step through to the edge"""
    a = K.Asm('RoofCov_Racks' + ('N' if s > 0 else 'S'), (12400.0, s * 5200.0, ROOF))
    boxes = []
    y0, y1 = s * 5110.0, s * 5290.0
    ylo, yhi = min(y0, y1), max(y0, y1)
    yc = (ylo + yhi) / 2
    for x0, x1 in RACKS:
        n = int((x1 - x0) // 300)
        for k in range(n + 1):
            px = x0 + (x1 - x0) * k / n
            a.box('Graphite', px - 22, px + 22, ylo - 6, yhi + 6, ROOF - 2, DECK + 8)
            a.box('FSteel', px - 6, px + 6, ylo, ylo + 10, DECK + 8, DECK + 150)
            a.box('FSteel', px - 6, px + 6, yhi - 10, yhi, DECK + 8, DECK + 150)
            a.box('FSteel', px - 6, px + 6, ylo, yhi, DECK + 140, DECK + 150)
            a.box('FSteel', px - 6, px + 6, ylo, yhi, DECK + 70, DECK + 78)
        xcyl(a, 'FSteelLight', x0 - 30, x1 + 30, yc - 40, DECK + 110, 26)
        xcyl(a, 'Graphite', x0 - 30, x1 + 30, yc + 40, DECK + 110, 20)
        xcyl(a, 'FSteel', x0 - 30, x1 + 30, yc, DECK + 40, 18)
        for fx in (x0 - 30, x1 + 30):                                       # blind flanges at the open ends
            xcyl(a, 'FSteel', fx - 4, fx + 4, yc - 40, DECK + 110, 34)
            xcyl(a, 'FSteel', fx - 4, fx + 4, yc + 40, DECK + 110, 28)
        boxes.append((x0 - 34, x1 + 34, ylo - 6, yhi + 6, ROOF, DECK + 150))
    return a, boxes


VENTS = [(11450.0, 12050.0, 450.0, 1100.0)]


def vent_frame(s):
    """A cast curb around each open relief vent, with widely spaced bars over the hot core (visual).
    The vent itself is a BRHazardVolume placed by build()."""
    x0, x1, ya, yb = VENTS[0][0], VENTS[0][1], s * VENTS[0][2], s * VENTS[0][3]
    ylo, yhi = min(ya, yb), max(ya, yb)
    a = K.Asm('RoofCov_Vent' + ('N' if s > 0 else 'S'), ((x0 + x1) / 2, (ylo + yhi) / 2, ROOF))
    boxes = []
    c = 24.0
    for b in ((x0 - c, x1 + c, ylo - c, ylo), (x0 - c, x1 + c, yhi, yhi + c), (x0 - c, x0, ylo, yhi), (x1, x1 + c, ylo, yhi)):
        a.box('FCast', b[0], b[1], b[2], b[3], ROOF - 2, DECK + 16)
        a.box('FSteel', b[0], b[1], b[2], b[3], DECK + 16, DECK + 20)
        boxes.append((b[0], b[1], b[2], b[3], ROOF, DECK + 20))
    a.box('Haze', x0, x1, ylo, yhi, ROOF - 2, ROOF + 4)                     # dark throat under the glow
    for k in range(1, 6):
        px = x0 + (x1 - x0) * k / 6
        a.box('FSteel', px - 4, px + 4, ylo, yhi, DECK + 34, DECK + 42)
    # hazard stripes on the curb top: dark/light blocks on the court-facing edge
    for k in range(int((yhi - ylo) // 50)):
        if k % 2 == 0:
            a.box('Lamp', x0 - c, x0, ylo + k * 50, ylo + k * 50 + 25, DECK + 20, DECK + 21)
    return a, boxes


PIECES = [gallery, skid, blast_wall, cabinets, edge_racks, vent_frame]
LIGHTS = [  # label, (x, y, z), intensity (unitless), radius, colour (r, g, b)
    ('RoofCov_LampGalleryNa', (12510.0, 2840.0, 2590.0), 1.6, 1500.0, (255, 214, 170)),
    ('RoofCov_LampGalleryNb', (12510.0, 1560.0, 2590.0), 1.6, 1500.0, (255, 214, 170)),
    ('RoofCov_LampGallerySa', (12510.0, -2840.0, 2590.0), 1.6, 1500.0, (255, 214, 170)),
    ('RoofCov_LampGallerySb', (12510.0, -1560.0, 2590.0), 1.6, 1500.0, (255, 214, 170)),
    ('RoofCov_VentGlowN', (11750.0, 775.0, 2110.0), 2.4, 800.0, (255, 110, 30)),
    ('RoofCov_VentGlowS', (11750.0, -775.0, 2110.0), 2.4, 800.0, (255, 110, 30)),
]


# ---- baking and placing ---------------------------------------------------------------------------
def _bake(asm, boxes):
    names = list(asm.parts.keys())
    mats = {k: ue.load_asset(v) for k, v in MAT.items()}
    path = DEST + 'SM_' + asm.name
    mesh = FIT['buffers'](ue, asm)
    if db.does_asset_exist(path):
        sm = ue.load_asset(path)
        _, st = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            mesh, sm, ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True), ue.GeometryScriptMeshWriteLOD())
    else:
        opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                                enable_recompute_normals=False, enable_recompute_tangents=True)
        sm, st = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm and st == ue.GeometryScriptOutcomePins.SUCCESS, (asm.name, st)
    sm.set_editor_property('static_materials', [ue.StaticMaterial(material_interface=mats[n], material_slot_name=n) for n in names])
    if boxes:
        FIT['simple'](sm, asm.origin, boxes)
    assert db.save_loaded_asset(sm, False), asm.name
    return sm


def _finish(a, label, red, glow_slots=()):
    a.set_actor_label(('Red_' + label) if red else label)
    a.set_folder_path(('RedBase/' + FOLDER) if red else FOLDER)
    tags = [ue.Name(TAG)]
    if red:
        tags += [ue.Name('RedBase'), ue.Name('RedOf=' + label)]
    a.set_editor_property('tags', tags)


def _place(sm, origin, label, red):
    loc = ue.Vector(-origin[0], -origin[1], origin[2]) if red else ue.Vector(*origin)
    rot = ue.Rotator(0.0, 0.0, 180.0) if red else ue.Rotator(0.0, 0.0, 0.0)
    a = eas.spawn_actor_from_object(sm, loc, rot)
    c = a.static_mesh_component
    c.set_mobility(ue.ComponentMobility.STATIC)
    c.set_collision_profile_name('BlockAll')
    if red:
        slots = [str(s.material_slot_name) for s in sm.get_editor_property('static_materials')]
        if 'GlowB' in slots:
            c.set_material(slots.index('GlowB'), ue.load_asset(RED_GLOW))
    _finish(a, label, red)
    return a


def clear():
    n = 0
    for a in eas.get_all_level_actors():
        if TAG in [str(t) for t in a.tags]:
            eas.destroy_actor(a)
            n += 1
    return n


def build():
    assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
    clear()
    out = []
    for fn in PIECES:
        for s in (1, -1):
            asm, boxes = fn(s)
            sm = _bake(asm, boxes)
            for red in (False, True):
                _place(sm, asm.origin, asm.name.replace('RoofCov_', 'Roof_Cov'), red)
            out.append([asm.name, sm.get_num_triangles(0), len(boxes)])
    hz_cls = ue.load_class(None, '/Script/BombingRun.BRHazardVolume')
    for s in (1, -1):
        x0, x1, ya, yb = VENTS[0][0], VENTS[0][1], s * VENTS[0][2], s * VENTS[0][3]
        c = ((x0 + x1) / 2, (ya + yb) / 2, ROOF + 12.0)
        label = 'Roof_CovVentHazard' + ('N' if s > 0 else 'S')
        for red in (False, True):
            loc = ue.Vector(-c[0], -c[1], c[2]) if red else ue.Vector(*c)
            h = eas.spawn_actor_from_class(hz_cls, loc, ue.Rotator(0, 0, 0))
            h.set_editor_property('size', ue.Vector(x1 - x0, abs(yb - ya), 44.0))
            h.set_editor_property('color', ue.LinearColor(1.0, 0.35, 0.05, 1.0))
            _finish(h, label, red)
    for label, p, inten, rad, col in LIGHTS:
        for red in (False, True):
            loc = ue.Vector(-p[0], -p[1], p[2]) if red else ue.Vector(*p)
            l = eas.spawn_actor_from_class(ue.PointLight, loc)
            lc = l.point_light_component
            lc.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
            lc.set_editor_property('intensity', inten)
            lc.set_editor_property('attenuation_radius', rad)
            lc.set_editor_property('light_color', ue.Color(col[2], col[1], col[0], 255))
            lc.set_editor_property('cast_shadows', False)
            _finish(l, label.replace('RoofCov_', 'Roof_Cov'), red)
    return out
