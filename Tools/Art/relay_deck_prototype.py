"""Relay deck prototype: one midfield relay deck and its approach ramp, rebuilt as architecture.

Works only in /Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_RelayDeckProto, a copy of the spatial study,
so the study level and every arena level stay untouched.

The gameplay envelope is kept exactly. The original blockout pieces (deck slabs, round column,
ramp slab) stay where they are with their collision, and are only made invisible. Everything built
here has no collision and stays inside that envelope, except where noted (curbs outside the ramp's
walking width, the pier capital and deck underside above head height).

Run inside the editor (not in Play):
    import runpy; runpy.run_path(r'C:/Dev/BombingRun/Tools/Art/relay_deck_prototype.py')
Running it again rebuilds everything from scratch.

Structure, in one sentence: a precast concrete deck with a thin knife-edge fascia sits on two
fish-belly steel girders, which bear on a fluted concrete pier and on the tower vault; a steel
box-stringer gangway climbs from the court to the deck's free end.
"""
import math
from collections import defaultdict

import unreal as ue

MAP = 'Lvl_BRInduction_RelayDeckProto'
FOLDER = 'Prototype/RelayDeck'
TAG = 'RelayDeckProto'
ASSETS = '/Game/BombingRun/Induction/Prototype'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == MAP, 'open %s first (got %s)' % (MAP, world.get_name())

MAT_PATHS = {
    'Cast': '/Game/BombingRun/Induction/Surfaces/MI_RelayCast',
    'Graphite': '/Game/BombingRun/Induction/Surfaces/MI_GraphiteConcrete',
    'Ink': '/Game/BombingRun/Induction/Materials/MI_Ink',
    'Brass': '/Game/BombingRun/Induction/Materials/MI_Brass',
    'Walk': '/Game/SciFi_Cliff/Materials/Tiled/MI_floor',
    'Trim': '/Game/SF_Brutalist_city/Materials/MI_trim_01',
    'Steel': '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05',
    'Grille': '/Game/Metal_Grille_Materials/Materials/M_Metal_Grille_3',
    'Glow': '/Game/BombingRun/Materials/Art/MI_emissive_Blue',
}
MATS = {k: ue.load_asset(p) for k, p in MAT_PATHS.items()}
missing = [k for k, v in MATS.items() if not v]
assert not missing, missing

MB = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
CL = '/Game/SciFi_Cliff/Meshes/'
BC = '/Game/SF_Brutalist_city/Meshes/'

# ---- the envelope (blue relay deck, measured from the study level) ------------------------------
X0, X1 = 500.0, 2600.0          # deck ends: free end over the ramp, far end over the tower vault
XV = 2050.0                     # west face of the tower entry vault; underside structure stops here
YC, HW = -2500.0, 400.0         # deck centre line and half width (y -2900..-2100)
ZT, ZB = 900.0, 800.0           # deck walking surface and slab underside
PX, PY, PR = 1300.0, -2500.0, 250.0   # round column: centre and radius, z 0..800
RX0, RX1 = -1420.0, 500.0       # ramp foot and head (top surface 0 -> 900)
RY0, RY1 = -2770.0, -2230.0     # ramp walking width
RISE = 900.0 / 1920.0
RTHK = 80.0 / math.cos(math.atan(RISE))   # vertical depth of the ramp slab (88.4)
GY = (-2690.0, -2310.0)         # girder lines

ORIGINALS = ['Block_211', 'Block_212', 'Blue_FloatingPlatformColumn', 'Study_RelayRamp1']


def s(x):
    """Ramp walking surface height at x"""
    return (x - RX0) * RISE


def u(x):
    """Ramp slab underside at x"""
    return s(x) - RTHK


def girder_bottom(x):
    """Fish-belly soffit line of the girders: deepest over the pier"""
    pts = [(X0 + 20, 772), (1000, 752), (1120, 712), (1480, 712), (1600, 752), (XV, 752)]
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return pts[-1][1]


# ---- geometry ------------------------------------------------------------------------------------
def V(p):
    return ue.Vector(float(p[0]), float(p[1]), float(p[2]))


class Asm:
    """Flat-shaded solids made of planar convex faces, baked into one static mesh per assembly"""

    def __init__(self, name, origin):
        self.name, self.origin = name, origin
        self.parts = defaultdict(lambda: [[], [], [], []])

    def face(self, mat, pts, inside):
        pts = [tuple(float(c) for c in p) for p in pts]
        # drop repeated corners
        clean = []
        for p in pts:
            if not clean or max(abs(p[i] - clean[-1][i]) for i in range(3)) > 1e-4:
                clean.append(p)
        if len(clean) > 1 and max(abs(clean[0][i] - clean[-1][i]) for i in range(3)) < 1e-4:
            clean.pop()
        if len(clean) < 3:
            return
        n = None
        for i in range(1, len(clean) - 1):
            c = (V(clean[i]) - V(clean[0])).cross(V(clean[i + 1]) - V(clean[0]))
            if c.length() > 1e-3:
                n = c
                break
        if n is None:
            return
        centre = [sum(p[i] for p in clean) / len(clean) for i in range(3)]
        out = ue.Vector(centre[0] - inside[0], centre[1] - inside[1], centre[2] - inside[2])
        if n.dot(out) < 0:
            clean.reverse()
            n = ue.Vector(0.0 - n.x, 0.0 - n.y, 0.0 - n.z)
        n = n.normal()
        verts, norms, uvs, tris = self.parts[mat]
        start = len(verts)
        for p in clean:
            verts.append(ue.Vector(p[0] - self.origin[0], p[1] - self.origin[1], p[2] - self.origin[2]))
            norms.append(n)
            if abs(n.x) > .7:
                a, b = p[1], p[2]
            elif abs(n.y) > .7:
                a, b = p[0], p[2]
            else:
                a, b = p[0], p[1]
            uvs.append(ue.Vector2D(a / 200.0, b / 200.0))
        for i in range(1, len(clean) - 1):
            tris.append(ue.IntVector(start, start + i + 1, start + i))

    def solid(self, mat, rings, caps=True):
        """Side faces between consecutive point loops, plus end caps"""
        for r0, r1 in zip(rings, rings[1:]):
            pts = r0 + r1
            inside = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
            for k in range(len(r0)):
                k1 = (k + 1) % len(r0)
                self.face(mat, [r0[k], r0[k1], r1[k1], r1[k]], inside)
        if caps:
            for cap, other in ((rings[0], rings[1]), (rings[-1], rings[-2])):
                inside = [sum(p[i] for p in other) / len(other) for i in range(3)]
                self.face(mat, cap, inside)

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        self.solid(mat, [[(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
                         [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]])

    def xsection(self, mat, stations, y0, y1, bottom, top):
        """A member running along X whose bottom and top follow functions of x"""
        rings = [[(x, y0, bottom(x)), (x, y1, bottom(x)), (x, y1, top(x)), (x, y0, top(x))] for x in stations]
        self.solid(mat, rings)

    def lathe(self, mat, cx, cy, profile, n=24, turn=0.0):
        """Rings of an n-gon at each (z, r) of the profile"""
        rings = []
        for z, r in profile:
            rings.append([(cx + r * math.cos(math.radians(turn + 360.0 * i / n)),
                           cy + r * math.sin(math.radians(turn + 360.0 * i / n)), z) for i in range(n)])
        self.solid(mat, rings)

    def sector(self, mat, cx, cy, r0, r1, a0, a1, z0, z1):
        def ring(z):
            return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z)
                    for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        self.solid(mat, [ring(z0), ring(z1)])

    def sweep(self, mat, path, profile):
        """Sweep a convex (v, z) profile along an XY polyline; v is measured to the right of travel"""
        segs = []
        for a, b in zip(path, path[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy)
            segs.append((dy / ln, -dx / ln))     # right-hand normal
        rings = []
        for i, p in enumerate(path):
            if i == 0:
                m = segs[0]
            elif i == len(path) - 1:
                m = segs[-1]
            else:
                na, nb = segs[i - 1], segs[i]
                k = 1.0 + na[0] * nb[0] + na[1] * nb[1]
                m = ((na[0] + nb[0]) / k, (na[1] + nb[1]) / k)
            rings.append([(p[0] + m[0] * v, p[1] + m[1] * v, z) for v, z in profile])
        self.solid(mat, rings)


# ---- baking and placing ----------------------------------------------------------------------------
def bake(asm):
    path = '%s/SM_%s' % (ASSETS, asm.name)
    names = list(asm.parts.keys())
    mesh = ue.DynamicMesh()
    for slot, name in enumerate(names):
        v, n, uv, t = asm.parts[name]
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=v, normals=n, uv0=uv, triangles=t), slot)
    slots = [ue.StaticMaterial(material_interface=MATS[nm], material_slot_name=nm) for nm in names]
    if db.does_asset_exist(path):
        sm = ue.load_asset(path)
        opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True, replace_materials=True,
                                                     new_materials=[MATS[nm] for nm in names],
                                                     new_material_slot_names=names)
        _, outcome = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD())
        assert outcome == ue.GeometryScriptOutcomePins.SUCCESS, path
    else:
        opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                                enable_recompute_normals=False,
                                                                enable_recompute_tangents=True)
        sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
        assert sm, str(outcome)
    sm.set_editor_property('static_materials', slots)
    assert db.save_loaded_asset(sm)
    a = eas.spawn_actor_from_object(sm, V(asm.origin))
    finish(a, 'Struct_' + asm.name)
    return a


def finish(a, label):
    a.set_actor_label('Proto_' + label)
    a.set_folder_path(FOLDER)
    a.set_editor_property('tags', [ue.Name(TAG)])
    c = a.get_component_by_class(ue.StaticMeshComponent)
    if c:
        c.set_collision_profile_name('NoCollision')
        c.set_mobility(ue.ComponentMobility.STATIC)
    a.set_actor_enable_collision(False)


def kit(label, path, loc, yaw=0.0, pitch=0.0, roll=0.0, scale=(1, 1, 1), mats=None):
    m = ue.load_asset(path)
    assert m, path
    a = eas.spawn_actor_from_object(m, V(loc), ue.Rotator(roll, pitch, yaw))
    a.set_actor_scale3d(V(scale))
    for slot, key in (mats or {}).items():
        a.static_mesh_component.set_material(slot, MATS[key])
    finish(a, label)
    return a


def light(label, loc, intensity, radius, color, shadows=True):
    a = eas.spawn_actor_from_class(ue.PointLight, V(loc))
    c = a.point_light_component
    c.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
    c.set_editor_property('intensity', intensity)
    c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('light_color', ue.Color(color[2], color[1], color[0], 255))
    c.set_editor_property('cast_shadows', shadows)
    a.set_actor_label('Proto_' + label)
    a.set_folder_path(FOLDER)
    a.set_editor_property('tags', [ue.Name(TAG)])


# ---- the design ------------------------------------------------------------------------------------
def deck():
    a = Asm('RelayDeck', (1550.0, YC, ZB))
    # Edge profile swept round the two long sides and the free end (v measured inward from the edge).
    path = [(X1, YC - HW), (X0, YC - HW), (X0, YC + HW), (X1, YC + HW)]
    a.sweep('Trim', path, [(0, 884), (30, 884), (30, ZT + .5), (4, ZT + .5), (0, 896.5)])        # steel nosing
    a.sweep('Ink', path, [(30, 884), (42, 884), (42, 898), (30, 898)])                          # light slot
    a.sweep('Glow', path, [(33, 897), (39, 897), (39, 899.2), (33, 899.2)])                     # team line
    a.sweep('Cast', path, [(0, 852), (6, 846), (70, 846), (70, 884), (0, 884)])                 # knife-edge fascia
    a.sweep('Ink', path, [(16, 830), (70, 830), (70, 846), (16, 846)])                          # shadow gap
    a.sweep('Graphite', path, [(18, 830), (160, ZB), (300, ZB), (300, 830)])                    # haunched soffit
    # Core of the slab and the walking surface.
    a.box('Graphite', X0 + 300, X1, YC - HW + 300, YC + HW - 300, ZB, 886)
    a.box('Walk', X0 + 42, X1, YC - HW + 42, YC + HW - 42, 886, ZT + .5)
    # A grated service channel down the centre line, framed in trim.
    a.box('Grille', X0 + 140, X1, YC - 55, YC + 55, 897, ZT + .9)
    for y0, y1 in ((YC - 63, YC - 55), (YC + 55, YC + 63)):
        a.box('Trim', X0 + 132, X1, y0, y1, 897, ZT + 1.1)
    a.box('Trim', X0 + 132, X0 + 140, YC - 63, YC + 63, 897, ZT + 1.1)

    # Two fish-belly plate girders carry the slab: deepest over the pier, shallow at the ends.
    stations = [X0 + 20, 1000, 1120, 1480, 1600, XV]
    for gy in GY:
        a.xsection('Steel', stations, gy - 20, gy + 20, girder_bottom, lambda x: girder_bottom(x) + 6)
        a.xsection('Steel', stations, gy - 7, gy + 7, lambda x: girder_bottom(x) + 6, lambda x: ZB)
        a.box('Steel', X0 + 20, XV, gy - 20, gy + 20, ZB - 6, ZB)
        # web stiffeners, and end plates
        for x in (640, 820, 1000, 1120, 1210, 1300, 1390, 1480, 1600, 1780, 1960):
            zb = girder_bottom(x) + 6
            for side in (-1, 1):
                a.box('Ink', x - 2, x + 2, gy + side * 7, gy + side * 19, zb, ZB - 6)
        a.box('Ink', X0 + 14, X0 + 22, gy - 22, gy + 22, girder_bottom(X0 + 20) - 2, ZB)
        # bearing at the vault: a concrete corbel with a steel shoe
        a.box('Cast', XV - 70, XV, gy - 48, gy + 48, 690, 744)
        a.box('Ink', XV - 66, XV, gy - 30, gy + 30, 744, 752)
    return bake(a)


def pier():
    a = Asm('RelayPier', (PX, PY, 0.0))
    a.lathe('Graphite', PX, PY, [(0, 262), (22, 262), (24, 258)], 24)          # plinth
    a.lathe('Ink', PX, PY, [(24, 252), (40, 252)], 24)                         # steel base ring
    a.lathe('Cast', PX, PY, [(40, 232), (600, 232)], 24)                        # fluted shaft core
    # 12 lands between flutes, broken by a vent band
    for i in range(12):
        a0 = i * 30.0 + 7.5
        for z0, z1 in ((58, 318), (414, 584)):
            a.sector('Cast', PX, PY, 226, 250, a0, a0 + 15, z0, z1)
    a.lathe('Ink', PX, PY, [(330, 237), (402, 237)], 24)                         # vent band
    for z0 in (318, 402):
        a.lathe('Brass', PX, PY, [(z0, 249), (z0 + 12, 249)], 24)              # brass collars
    # Shadow joint, then a conical capital that spreads the load to the girder bearings.
    a.lathe('Ink', PX, PY, [(600, 238), (614, 238)], 24)
    a.lathe('Cast', PX, PY, [(614, 250), (652, 250), (700, 300)], 24)
    for gy in GY:
        a.box('Ink', PX - 110, PX + 110, gy - 34, gy + 34, 700, 712)           # bearing plates
        a.box('Steel', PX - 90, PX + 90, gy - 24, gy + 24, 700, 704)
    a = bake(a)
    # 12 Brutalist City vents set into the band, facing out, inside the column's radius
    for i in range(12):
        ang = i * 30.0 + 15.0
        r = 237.0
        kit('PierVent_%02d' % i, BC + 'Vent/SM_vent',
            (PX + r * math.cos(math.radians(ang)), PY + r * math.sin(math.radians(ang)), 366),
            yaw=ang - 90.0, scale=(1.25, 1.1, 1.25))
    return a


def ramp():
    a = Asm('RelayRamp', (-460.0, YC, 0.0))
    head = RX1
    foot = RX0
    springing = RX0 + RTHK / RISE           # where the slab underside meets the court floor
    st = [foot, springing, head]
    bottom = lambda x: max(0.0, u(x))
    # Box stringers just outside the walking width, carrying a raised curb.
    for y0, y1, inner in ((RY0 - 20, RY0 + 20, RY0 + 20), (RY1 - 20, RY1 + 20, RY1 - 20)):
        a.xsection('Steel', st, y0, y1, bottom, lambda x: s(x) + 6)
        a.xsection('Trim', [foot, head], y0 - 2, y1 + 2, lambda x: s(x) + 6, lambda x: s(x) + 9)
        # blue guide line on the curb's inner face
        side = 1 if inner > y0 + 20 else -1
        a.xsection('Glow', [foot + 30, head], inner - 1.5 if side > 0 else inner - 1.0,
                   inner + 1.0 if side > 0 else inner + 1.5, lambda x: s(x) + 1.5, lambda x: s(x) + 4.5)
        # steel shoes at the foot
        a.box('Ink', foot - 30, foot + 90, y0 - 6, y1 + 6, 0, 4)
    # Tread plate between the stringers, flush with the walking surface.
    a.xsection('Walk', [foot, head], RY0 + 20, RY1 - 20, lambda x: s(x) - 11.5, lambda x: s(x) + .5)
    # Anti-slip ribs across the tread every 60 cm.
    x = foot + 40
    while x < head - 30:
        a.xsection('Ink', [x, x + 6], RY0 + 32, RY1 - 32, lambda q: s(q) + .5, lambda q: s(q) + 1.5)
        x += 60
    # Underside: cross beams every 1.9 m and a central spine, all inside the slab depth.
    x = springing + 160
    while x < head - 40:
        a.xsection('Steel', [x - 7, x + 7], RY0 + 20, RY1 - 20, lambda q: u(q) + 2, lambda q: s(q) - 11.5)
        x += 190
    a.xsection('Ink', [springing + 20, head], YC - 9, YC + 9, lambda q: max(0.0, u(q) + 14), lambda q: s(q) - 11.5)
    # Toe plate on the court floor.
    a.box('Trim', foot - 34, foot, RY0 - 24, RY1 + 24, 0, 1.2)
    return bake(a)


def underside_kit():
    """Kit pieces carried under the deck: diaphragms, a pair of service pipes, hangers and lamps"""
    span = GY[1] - GY[0] - 40
    for i, x in enumerate((650, 950, 1300, 1650, 1950)):
        kit('Diaphragm_%d' % i, MB + 'PROP/OTHERS/SM_STEEL_01', (x, YC, ZB), yaw=90, scale=(span / 500.0, .8, 1.0))
    length = XV - (X0 + 60)
    for i, y in enumerate((YC - 62, YC + 62)):
        kit('ServicePipe_%d' % i, CL + 'Pipes/SM_pipe_02', (X0 + 60, y, 722), yaw=-90,
            scale=(.36, length / 481.0, .36))
    # Trapeze hangers: a flat strap under both pipes, hung on two rods from each diaphragm.
    h = Asm('PipeHangers', (1300.0, YC, 720.0))
    for x in (650, 950, 1650, 1950):
        h.box('Ink', x - 6, x + 6, YC - 100, YC + 100, 692, 699)
        for y in (YC - 96, YC + 96):
            h.box('Ink', x - 2, x + 2, y - 2, y + 2, 699, 750)
    bake(h)
    for i, x in enumerate((720, 1880)):
        kit('DeckLamp_%d' % i, MB + 'PROP/LAMP/SM_LAMP_03', (x, YC - 150, ZB - 12), yaw=0, roll=180)
        light('DeckLight_%d' % i, (x, YC - 150, ZB - 30), 20000, 1400, (205, 225, 255))
    light('PierWash', (PX - 420, PY, 120), 1800, 700, (255, 196, 140), shadows=False)


def hide_originals():
    found = []
    for act in eas.get_all_level_actors():
        if act.get_actor_label() in ORIGINALS:
            c = act.get_component_by_class(ue.StaticMeshComponent)
            c.modify()
            c.set_visibility(False)
            act.set_actor_hidden_in_game(True)
            assert c.get_collision_profile_name() == 'BlockAll'
            found.append(act.get_actor_label())
    assert sorted(found) == sorted(ORIGINALS), found


def clear():
    for act in eas.get_all_level_actors():
        if TAG in [str(t) for t in act.tags]:
            eas.destroy_actor(act)


def build():
    les.set_current_level_by_name(MAP)
    clear()
    hide_originals()
    deck()
    pier()
    ramp()
    underside_kit()
    assert les.save_current_level()


build()
