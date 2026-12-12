"""Midfield structures pass: the relay-deck design language extended to every midfield elevated
platform and approach ramp.

Works only in /Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_MidfieldProto, a copy of the approved relay
deck prototype level. The study level, the prototype level and every arena level stay untouched.

What it builds (blue side measured, red side is the point mirror (x, y) -> (-x, -y)):
  * Relay decks and ramps, both sides: the approved prototype, with a lighter soffit and a fill
    light under the deck. The red deck has no tower vault under its far end, so its girders run
    on to bear on the red tower block.
  * Gate ramps and gate decks, both sides: the broad 22 degree ramp and the 4 m deck in front of
    each gate, as a solid cast-concrete podium. Same edge language (steel nosing, team line,
    fascia, shadow gap), heavier proportions, three lanes.
  * Side catwalks, north and south, full length: the lightest member. A 1 m deep steel box girder
    with a grated tread and a light rail, carried on slender cast piers rising from the heat basin.
    The team line changes colour at the centre line.

The gameplay envelope is kept exactly. The original blockout pieces keep their collision and are only
made invisible. Everything built here has no collision and stays inside those volumes or in dead
space (under decks above head height, below the catwalks, inside the ramp wedges).

Shared art meshes that covered these structures (the blue gate-ramp dressing, the catwalk edges and
treads) are not edited: they are hidden in this level, and the parts that belong to other features
(the stepping-stone dressings, the upper-hall face) are copied out to new meshes so they stay.

Run inside the editor (not in Play):
    import runpy; runpy.run_path(r'C:/Dev/BombingRun/Tools/Art/midfield_structures.py')
Running it again rebuilds everything from scratch.
"""
import math
from collections import defaultdict

import unreal as ue

MAP = 'Lvl_BRInduction_MidfieldProto'
FOLDER = 'Prototype/Midfield'
TAG = 'MidfieldProto'
OLD_TAGS = ('RelayDeckProto',)
ASSETS = '/Game/BombingRun/Induction/Midfield'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == MAP, 'open %s first (got %s)' % (MAP, world.get_name())


def red_glow():
    """A red twin of the blue team-line material, made once in this pass's own folder"""
    path = ASSETS + '/MI_emissive_Red'
    if db.does_asset_exist(path):
        return ue.load_asset(path)
    tools = ue.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset('MI_emissive_Red', ASSETS, ue.MaterialInstanceConstant,
                            ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', ue.load_asset('/Game/SciFi_Cliff/Materials/Master/M_emissive'))
    mel = ue.MaterialEditingLibrary
    mel.set_material_instance_vector_parameter_value(mi, 'Emissive Color', ue.LinearColor(1.0, 0.07, 0.02, 0.0))
    mel.set_material_instance_scalar_parameter_value(mi, 'Emissive Intensity', 20.0)
    mel.update_material_instance(mi)
    assert db.save_loaded_asset(mi)
    return mi


MAT_PATHS = {
    'Cast': '/Game/BombingRun/Induction/Surfaces/MI_RelayCast',
    'Graphite': '/Game/BombingRun/Induction/Surfaces/MI_GraphiteConcrete',
    'Ink': '/Game/BombingRun/Induction/Materials/MI_Ink',
    'Brass': '/Game/BombingRun/Induction/Materials/MI_Brass',
    'Walk': '/Game/SciFi_Cliff/Materials/Tiled/MI_floor',
    'Trim': '/Game/SF_Brutalist_city/Materials/MI_trim_01',
    'Steel': '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05',
    'Grille': '/Game/Metal_Grille_Materials/Materials/M_Metal_Grille_3',
    'GlowB': '/Game/BombingRun/Materials/Art/MI_emissive_Blue',
}
MATS = {k: ue.load_asset(p) for k, p in MAT_PATHS.items()}
MATS['GlowR'] = red_glow()
missing = [k for k, v in MATS.items() if not v]
assert not missing, missing

MB = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
CL = '/Game/SciFi_Cliff/Meshes/'
BC = '/Game/SF_Brutalist_city/Meshes/'


# ---- geometry ------------------------------------------------------------------------------------
def V(p):
    return ue.Vector(float(p[0]), float(p[1]), float(p[2]))


class Asm:
    """Flat-shaded solids made of planar convex faces, baked into one static mesh.

    All coordinates are given in the blue side's frame. mir=True builds the red side's point mirror.
    'Glow' becomes the blue or red team line: by side, or by which half of the arena it is in."""

    def __init__(self, name, origin, mir=False, team=None):
        self.name, self.mir = name, mir
        self.team = team if team else ('R' if mir else 'B')
        self.origin = self.T(origin)
        self.parts = defaultdict(lambda: [[], [], [], []])

    def T(self, p):
        return (-p[0], -p[1], p[2]) if self.mir else (p[0], p[1], p[2])

    def face(self, mat, pts, inside):
        pts = [self.T(tuple(float(c) for c in p)) for p in pts]
        inside = self.T(inside)
        if mat == 'Glow':
            team = self.team
            if team == 'auto':
                team = 'B' if sum(p[0] for p in pts) / len(pts) > 0 else 'R'
            mat = 'Glow' + team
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
        if x1 - x0 < .01 or y1 - y0 < .01 or z1 - z0 < .01:
            return
        self.solid(mat, [[(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
                         [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]])

    def xsection(self, mat, stations, y0, y1, bottom, top):
        """A member running along X whose bottom and top follow functions of x"""
        st = [x for x in stations if top(x) - bottom(x) > .05]
        if len(st) < 2:
            return
        rings = [[(x, y0, bottom(x)), (x, y1, bottom(x)), (x, y1, top(x)), (x, y0, top(x))] for x in st]
        self.solid(mat, rings)

    def lathe(self, mat, cx, cy, profile, n=24, turn=0.0):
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
            segs.append((dy / ln, -dx / ln))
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

    def chamfer_post(self, mat, x0, x1, y0, y1, z0, z1, c):
        """A vertical rectangular post with chamfered corners"""
        def ring(z):
            return [(x0 + c, y0, z), (x1 - c, y0, z), (x1, y0 + c, z), (x1, y1 - c, z),
                    (x1 - c, y1, z), (x0 + c, y1, z), (x0, y1 - c, z), (x0, y0 + c, z)]
        self.solid(mat, [ring(z0), ring(z1)])


# ---- baking and placing ----------------------------------------------------------------------------
def tag(a, label):
    a.set_actor_label('Mid_' + label)
    a.set_folder_path(FOLDER)
    a.set_editor_property('tags', [ue.Name(TAG)])


def finish(a, label):
    tag(a, label)
    c = a.get_component_by_class(ue.StaticMeshComponent)
    if c:
        c.set_collision_profile_name('NoCollision')
        c.set_mobility(ue.ComponentMobility.STATIC)
    a.set_actor_enable_collision(False)


def save_mesh(mesh, path, materials, names):
    if db.does_asset_exist(path):
        sm = ue.load_asset(path)
        opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True, replace_materials=True,
                                                     new_materials=materials, new_material_slot_names=names)
        _, outcome = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD())
        assert outcome == ue.GeometryScriptOutcomePins.SUCCESS, path
    else:
        opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                                enable_recompute_normals=False,
                                                                enable_recompute_tangents=True)
        sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
        assert sm, str(outcome)
    sm.set_editor_property('static_materials',
                           [ue.StaticMaterial(material_interface=m, material_slot_name=n) for m, n in zip(materials, names)])
    assert db.save_loaded_asset(sm)
    return sm


def bake(asm):
    names = list(asm.parts.keys())
    mesh = ue.DynamicMesh()
    for slot, name in enumerate(names):
        v, n, uv, t = asm.parts[name]
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=v, normals=n, uv0=uv, triangles=t), slot)
    sm = save_mesh(mesh, '%s/SM_%s' % (ASSETS, asm.name), [MATS[n] for n in names], names)
    a = eas.spawn_actor_from_object(sm, V(asm.origin))
    finish(a, asm.name)
    return a


def kit(label, path, loc, yaw=0.0, pitch=0.0, roll=0.0, scale=(1, 1, 1), mats=None, mir=False):
    m = ue.load_asset(path)
    assert m, path
    if mir:
        loc, yaw = (-loc[0], -loc[1], loc[2]), yaw + 180.0
    a = eas.spawn_actor_from_object(m, V(loc), ue.Rotator(roll, pitch, yaw))
    a.set_actor_scale3d(V(scale))
    for slot, key in (mats or {}).items():
        a.static_mesh_component.set_material(slot, MATS[key])
    finish(a, label)
    return a


def light(label, loc, intensity, radius, color, shadows=True, mir=False):
    if mir:
        loc = (-loc[0], -loc[1], loc[2])
    a = eas.spawn_actor_from_class(ue.PointLight, V(loc))
    c = a.point_light_component
    c.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
    c.set_editor_property('intensity', intensity)
    c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('light_color', ue.Color(color[2], color[1], color[0], 255))
    c.set_editor_property('cast_shadows', shadows)
    tag(a, label)


def trench(a, x0, x1, y0, y1, ztop):
    """A dark service trench with steel cover bars every 60 cm (the grille material read as a
    checkerboard at playing distance, so the trench is built from bars instead)."""
    a.box('Ink', x0, x1, y0, y1, ztop - 6, ztop - 1.5)
    x = x0 + 12
    while x < x1 - 8:
        a.box('Trim', x, x + 30, y0 + 4, y1 - 4, ztop - 1.5, ztop + .6)
        x += 60


# ---- 1. relay decks ---------------------------------------------------------------------------------
X0, X1 = 500.0, 2600.0
YC, HW = -2500.0, 400.0
ZT, ZB = 900.0, 800.0
PX, PY = 1300.0, -2500.0
RX0, RX1 = -1420.0, 500.0
RY0, RY1 = -2770.0, -2230.0
RISE = 900.0 / 1920.0
RTHK = 80.0 / math.cos(math.atan(RISE))
GY = (-2690.0, -2310.0)


def rs(x):
    return (x - RX0) * RISE


def ru(x):
    return rs(x) - RTHK


def girder_bottom(x, xv):
    pts = [(X0 + 20, 772), (1000, 752), (1120, 712), (1480, 712), (1600, 752), (xv, 752)]
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return pts[-1][1]


def relay_deck(side):
    mir = side == 'R'
    # Blue's girders bear on the tower vault at x 2050. Red has no vault under the deck end, so its
    # girders run on to the red tower block's face at the deck end.
    xv = 2050.0 if side == 'B' else 2600.0
    gb = lambda x: girder_bottom(x, xv)
    a = Asm('RelayDeck_' + side, (1550.0, YC, ZB), mir)
    path = [(X1, YC - HW), (X0, YC - HW), (X0, YC + HW), (X1, YC + HW)]
    a.sweep('Trim', path, [(0, 884), (30, 884), (30, ZT + .5), (4, ZT + .5), (0, 896.5)])
    a.sweep('Ink', path, [(30, 884), (42, 884), (42, 898), (30, 898)])
    a.sweep('Glow', path, [(33, 897), (39, 897), (39, 899.2), (33, 899.2)])
    a.sweep('Cast', path, [(0, 852), (6, 846), (70, 846), (70, 884), (0, 884)])
    a.sweep('Ink', path, [(16, 830), (70, 830), (70, 846), (16, 846)])
    a.sweep('Graphite', path, [(18, 830), (160, ZB), (300, ZB), (300, 830)])
    # Revision: the soffit between the girders is the lighter cast concrete, so the underside reads
    # from the court instead of going black.
    a.box('Cast', X0 + 300, X1, YC - HW + 300, YC + HW - 300, ZB, 886)
    a.box('Walk', X0 + 42, X1, YC - HW + 42, YC + HW - 42, 886, ZT + .5)
    trench(a, X0 + 140, X1, YC - 55, YC + 55, ZT + .5)
    for y0, y1 in ((YC - 63, YC - 55), (YC + 55, YC + 63)):
        a.box('Trim', X0 + 132, X1, y0, y1, 897, ZT + 1.1)
    a.box('Trim', X0 + 132, X0 + 140, YC - 63, YC + 63, 897, ZT + 1.1)
    stations = [X0 + 20, 1000, 1120, 1480, 1600, xv]
    for gy in GY:
        a.xsection('Steel', stations, gy - 20, gy + 20, gb, lambda x: gb(x) + 6)
        a.xsection('Steel', stations, gy - 7, gy + 7, lambda x: gb(x) + 6, lambda x: ZB)
        a.box('Steel', X0 + 20, xv, gy - 20, gy + 20, ZB - 6, ZB)
        stiff = [640, 820, 1000, 1120, 1210, 1300, 1390, 1480, 1600, 1780, 1960]
        if side == 'R':
            stiff += [2140, 2320, 2500]
        for x in stiff:
            zb = gb(x) + 6
            for sd in (-1, 1):
                a.box('Ink', x - 2, x + 2, gy + sd * 7, gy + sd * 19, zb, ZB - 6)
        a.box('Ink', X0 + 14, X0 + 22, gy - 22, gy + 22, gb(X0 + 20) - 2, ZB)
        a.box('Cast', xv - 70, xv, gy - 48, gy + 48, 690, 744)
        a.box('Ink', xv - 66, xv, gy - 30, gy + 30, 744, 752)
    bake(a)

    p = Asm('RelayPier_' + side, (PX, PY, 0.0), mir)
    p.lathe('Graphite', PX, PY, [(0, 262), (22, 262), (24, 258)])
    p.lathe('Ink', PX, PY, [(24, 252), (40, 252)])
    p.lathe('Cast', PX, PY, [(40, 232), (600, 232)])
    for i in range(12):
        a0 = i * 30.0 + 7.5
        for z0, z1 in ((58, 318), (414, 584)):
            p.sector('Cast', PX, PY, 226, 250, a0, a0 + 15, z0, z1)
    p.lathe('Ink', PX, PY, [(330, 237), (402, 237)])
    for z0 in (318, 402):
        p.lathe('Brass', PX, PY, [(z0, 249), (z0 + 12, 249)])
    p.lathe('Ink', PX, PY, [(600, 238), (614, 238)])
    p.lathe('Cast', PX, PY, [(614, 250), (652, 250), (700, 300)])
    for gy in GY:
        p.box('Ink', PX - 110, PX + 110, gy - 34, gy + 34, 700, 712)
        p.box('Steel', PX - 90, PX + 90, gy - 24, gy + 24, 700, 704)
    bake(p)
    for i in range(12):
        ang = i * 30.0 + 15.0
        kit('PierVent_%s_%02d' % (side, i), BC + 'Vent/SM_vent',
            (PX + 237 * math.cos(math.radians(ang)), PY + 237 * math.sin(math.radians(ang)), 366),
            yaw=ang - 90.0, scale=(1.25, 1.1, 1.25), mir=mir)

    r = Asm('RelayRamp_' + side, (-460.0, YC, 0.0), mir)
    springing = RX0 + RTHK / RISE
    st = [RX0, springing, RX1]
    bottom = lambda x: max(0.0, ru(x))
    for y0, y1, inner in ((RY0 - 20, RY0 + 20, RY0 + 20), (RY1 - 20, RY1 + 20, RY1 - 20)):
        r.xsection('Steel', st, y0, y1, bottom, lambda x: rs(x) + 6)
        r.xsection('Trim', [RX0, RX1], y0 - 2, y1 + 2, lambda x: rs(x) + 6, lambda x: rs(x) + 9)
        sd = 1 if inner > y0 + 20 else -1
        r.xsection('Glow', [RX0 + 30, RX1], inner - 1.5 if sd > 0 else inner - 1.0,
                   inner + 1.0 if sd > 0 else inner + 1.5, lambda x: rs(x) + 1.5, lambda x: rs(x) + 4.5)
        r.box('Ink', RX0 - 30, RX0 + 90, y0 - 6, y1 + 6, 0, 4)
    r.xsection('Walk', [RX0, RX1], RY0 + 20, RY1 - 20, lambda x: rs(x) - 11.5, lambda x: rs(x) + .5)
    x = RX0 + 40
    while x < RX1 - 30:
        r.xsection('Ink', [x, x + 6], RY0 + 32, RY1 - 32, lambda q: rs(q) + .5, lambda q: rs(q) + 1.5)
        x += 60
    x = springing + 160
    while x < RX1 - 40:
        r.xsection('Steel', [x - 7, x + 7], RY0 + 20, RY1 - 20, lambda q: ru(q) + 2, lambda q: rs(q) - 11.5)
        x += 190
    r.xsection('Ink', [springing + 20, RX1], YC - 9, YC + 9, lambda q: max(0.0, ru(q) + 14), lambda q: rs(q) - 11.5)
    r.box('Trim', RX0 - 34, RX0, RY0 - 24, RY1 + 24, 0, 1.2)
    bake(r)

    h = Asm('PipeHangers_' + side, (1300.0, YC, 720.0), mir)
    for x in (650, 950, 1650, 1950):
        h.box('Ink', x - 6, x + 6, YC - 100, YC + 100, 692, 699)
        for y in (YC - 96, YC + 96):
            h.box('Ink', x - 2, x + 2, y - 2, y + 2, 699, 750)
    bake(h)
    span = GY[1] - GY[0] - 40
    for i, x in enumerate((650, 950, 1300, 1650, 1950)):
        kit('Diaphragm_%s_%d' % (side, i), MB + 'PROP/OTHERS/SM_STEEL_01', (x, YC, ZB), yaw=90,
            scale=(span / 500.0, .8, 1.0), mir=mir)
    length = xv - (X0 + 60)
    for i, y in enumerate((YC - 62, YC + 62)):
        kit('ServicePipe_%s_%d' % (side, i), CL + 'Pipes/SM_pipe_02', (X0 + 60, y, 722), yaw=-90,
            scale=(.36, length / 481.0, .36), mir=mir)
    for i, x in enumerate((720, 1880)):
        kit('DeckLamp_%s_%d' % (side, i), MB + 'PROP/LAMP/SM_LAMP_03', (x, YC - 150, ZB - 12), roll=180, mir=mir)
        light('DeckLight_%s_%d' % (side, i), (x, YC - 150, ZB - 30), 20000, 1400, (205, 225, 255), mir=mir)
    # Revision: a soft fill under the middle of the deck, no shadows, so the girders and pier read.
    light('DeckFill_%s' % side, (1700, YC + 120, 420), 3500, 1200, (225, 232, 245), shadows=False, mir=mir)
    light('PierWash_%s' % side, (PX - 420, PY, 120), 1800, 700, (255, 196, 140), shadows=False, mir=mir)


# ---- 2. gate ramps and gate decks -------------------------------------------------------------------
GX0, GX1, GXE = 2599.0, 3599.0, 5300.0   # ramp foot, ramp head / deck edge, gate face
GY0, GY1 = 301.0, 1899.0                 # ramp and deck width (the deck's south strip is canyon art)
GZ = 400.0
GRISE = math.tan(math.radians(21.8))


def gs(x):
    """Gate ramp and deck walking surface"""
    return min(GZ, max(0.0, (x - GX0) * GRISE))


def gate(side):
    mir = side == 'R'
    a = Asm('GateRamp_' + side, (3400.0, 1100.0, 0.0), mir)
    # Dense stations along the ramp, plus the exact points where each band starts, so the clamped
    # profiles (bands that die into the floor at the foot) follow the slope properly.
    marks = [GX0 + k / GRISE for k in (3, 12, 14, 18, 50, 58, 68, 76)]
    ramp = sorted(set([GX0 + 25.0 * i for i in range(int((GX1 - GX0) / 25) + 1)] + marks + [GX1]))
    whole = ramp + [GXE]
    lanes = [(GY0 + 42, 815.0), (851.0, 1349.0), (1385.0, GY1 - 42)]

    # Cheek walls: the north cheek runs on along the deck to the gate face; the south one stops at
    # the canyon, whose walls already line the deck's south side.
    for edge, d, stations in ((GY0, 1, ramp), (GY1, -1, whole)):
        yy = lambda v0, v1: (min(edge + d * v0, edge + d * v1), max(edge + d * v0, edge + d * v1))
        top = gs
        # The nosing and team line run the full length on both edges (over the canyon wall cap on
        # the south side); the cast fascia and cheek body only where there is a cheek to see.
        a.xsection('Trim', whole, *yy(0, 30), lambda x: max(0.0, top(x) - 12), lambda x: top(x) + .6)
        a.xsection('Ink', whole, *yy(30, 42), lambda x: max(0.0, top(x) - 14), lambda x: top(x) + .2)
        a.xsection('Glow', whole, *yy(33, 39), lambda x: max(0.0, top(x) - 3), lambda x: top(x) + .35)
        a.xsection('Cast', stations, *yy(0, 60), lambda x: max(0.0, top(x) - 50), lambda x: max(0.0, top(x) - 12))
        a.xsection('Ink', stations, *yy(4, 60), lambda x: max(0.0, top(x) - 58), lambda x: max(0.0, top(x) - 50))
        a.xsection('Graphite', stations, *yy(4, 60), lambda x: 18.0, lambda x: max(18.0, top(x) - 58))
        a.xsection('Graphite', stations, *yy(0, 60), lambda x: 0.0, lambda x: max(0.0, min(18.0, top(x) - 50)))
        # Vertical joints in the cheek body every two metres.
        x = stations[0] + 200
        while x < stations[-1] - 50:
            if top(x) - 58 > 40:
                a.box('Ink', x - 2, x + 2, *yy(3, 6), 18, top(x) - 58)
            x += 200
    # Ramp surface: three lanes of tread between two flush steel guide strips, ribbed like the relay ramp.
    for y0, y1 in lanes:
        a.xsection('Walk', ramp, y0, y1, lambda x: max(0.0, gs(x) - 10), lambda x: gs(x) + .5)
        x = GX0 + 40
        while x < GX1 - 30:
            a.xsection('Ink', [x, x + 6], y0 + 10, y1 - 10, lambda q: gs(q) + .5, lambda q: gs(q) + 1.5)
            x += 60
    for c in (833.0, 1367.0):
        a.xsection('Ink', ramp, c - 15, c + 15, lambda x: max(0.0, gs(x) - 8), lambda x: gs(x) + .4)
        for y0, y1 in ((c - 18, c - 15), (c + 15, c + 18)):
            a.xsection('Trim', ramp, y0, y1, lambda x: max(0.0, gs(x) - 8), lambda x: gs(x) + .6)
    # Foot: steel toe plate and a grated drain channel in the court floor.
    a.box('Trim', GX0 - 36, GX0, GY0 - 10, GY1 + 10, 0, 1.2)
    a.box('Ink', GX0 - 80, GX0 - 36, GY0 + 20, GY1 - 20, 0, .6)
    a.box('Grille', GX0 - 74, GX0 - 42, GY0 + 26, GY1 - 26, 0, .9)
    # Head: an expansion threshold plate where the ramp meets the deck.
    a.box('Trim', GX1 - 18, GX1 + 18, GY0 + 42, GY1 - 42, GZ - 4, GZ + 1.0)

    # Deck top: tread panels on a dark bed, panel joints lined up with the canyon wall modules,
    # a grated service trench down the middle, a steel border where the deck meets the gate shoulder.
    a.box('Ink', GX1 + 18, GXE, GY0 + 42, GY1 - 42, GZ - 8, GZ + .2)
    cuts = [GX1 + 18, 4025.0, 4450.0, 4875.0, GXE]
    for xa, xb in zip(cuts, cuts[1:]):
        for ya, yb in ((GY0 + 42, 1168.0), (1312.0, GY1 - 42)):
            a.box('Walk', xa + (2 if xa > GX1 + 18 else 0), xb - (2 if xb < GXE else 0), ya, yb, GZ - 6, GZ + .5)
    trench(a, GX1 + 60, GXE - 40, 1180.0, 1300.0, GZ + .5)
    for y0, y1 in ((1168.0, 1180.0), (1300.0, 1312.0)):
        a.box('Trim', GX1 + 18, GXE, y0, y1, GZ - 4, GZ + .9)
    a.box('Trim', GX1 + 48, GX1 + 60, 1180.0, 1300.0, GZ - 4, GZ + .9)
    bake(a)

    # Brutalist City vents set into each cheek, low down, like drainage outlets.
    for edge, d in ((GY0, 1), (GY1, -1)):
        for i, x in enumerate((2950.0, 3300.0) if edge == GY0 else (2950.0, 3300.0, 3800.0, 4300.0)):
            kit('GateVent_%s_%d_%d' % (side, int(edge), i), BC + 'Vent/SM_vent', (x, edge + d * 5, 70),
                yaw=0.0 if d > 0 else 180.0, scale=(1.4, 1.0, 1.4), mir=mir)


# ---- 3. side catwalks ---------------------------------------------------------------------------------
CX0, CX1 = -5300.0, 4600.0   # north catwalk in the blue frame; the south one is its point mirror
CY0, CY1 = 4500.0, 4710.0    # pit-side edge, outer edge (the rail line is y 4692..4708)
CZB, CZT = 300.0, 400.0
CPIERS = (-1600.0, 0.0, 1600.0)        # slender piers, in step with the stepping stones
CANCHORS = (-3700.0, 3900.0)           # the two existing 2 x 2 m columns


def catwalk(side):
    mir = side == 'S'
    a = Asm('Catwalk_' + side, (0.0, 4600.0, 350.0), mir, team='auto')
    run = [CX0, CX1]
    # Two 1 m deep plate girders: the pit-side one carries the team line, the outer one the rail.
    for y_web, y_fl in ((CY0, (CY0, CY0 + 40)), (CY1 - 12, (CY1 - 40, CY1))):
        a.box('Steel', CX0, CX1, y_web, y_web + 12, CZB + 6, CZT - 8)
        a.box('Steel', CX0, CX1, y_fl[0], y_fl[1], CZB, CZB + 6)
        a.box('Steel', CX0, CX1, y_fl[0], y_fl[1], CZT - 8, CZT - 2)
    # Tread: a grating on a dark deck plate, a steel nosing with the team line on the pit side,
    # and a low toe kerb under the rail.
    a.box('Ink', CX0, CX1, CY0 + 30, CY1 - 24, CZT - 8, CZT - 1)
    # Revision: the grille material read as a checkerboard at this scale; the catwalk takes the
    # same tread plate as the decks and ramps, in panels with dark joints every 2.4 m.
    x = CX0
    while x < CX1:
        a.box('Walk', x + (1.5 if x > CX0 else 0), min(x + 240, CX1) - (1.5 if x + 240 < CX1 else 0), CY0 + 30, CY1 - 24, CZT - 2, CZT + .5)
        x += 240
    a.box('Trim', CX0, CX1, CY0, CY0 + 18, CZT - 2, CZT + .6)
    a.box('Ink', CX0, CX1, CY0 + 18, CY0 + 30, CZT - 4, CZT + .2)
    a.box('Glow', CX0, -24.0, CY0 + 21, CY0 + 27, CZT - 3, CZT + .3)
    a.box('Glow', 24.0, CX1, CY0 + 21, CY0 + 27, CZT - 3, CZT + .3)
    a.box('Brass', -24.0, 24.0, CY0 + 18, CY0 + 30, CZT - 3, CZT + .5)
    a.box('Trim', CX0, CX1, CY1 - 24, CY1, CZT - 2, CZT + 4)
    # Web stiffeners on the inner faces, cross beams below, end plates.
    x = CX0 + 60
    while x < CX1:
        a.box('Ink', x - 1.5, x + 1.5, CY0 + 12, CY0 + 22, CZB + 6, CZT - 8)
        a.box('Ink', x - 1.5, x + 1.5, CY1 - 22, CY1 - 12, CZB + 6, CZT - 8)
        x += 120
    x = CX0 + 120
    while x < CX1:
        a.box('Steel', x - 5, x + 5, CY0 + 12, CY1 - 12, CZB, CZB + 12)
        # Revision: a dark stiffener on the pit face at every cross beam, so the long girder has
        # a rhythm from the court (1 cm proud of the face, nothing a player can touch).
        a.box('Ink', x - 2, x + 2, CY0 - 1, CY0, CZB + 6, CZT - 8)
        x += 240
    for xe in (CX0, CX1 - 6):
        a.box('Ink', xe, xe + 6, CY0, CY1, CZB, CZT - 2)
    # Light rail on the outer edge: posts every 2 m, top rail, mid rail, base plates.
    x = CX0 + 100
    while x < CX1 - 20:
        a.box('Steel', x - 2.5, x + 2.5, 4697.0, 4703.0, CZT + 4, 505.0)
        a.box('Ink', x - 6, x + 6, 4693.0, 4707.0, CZT + 4, CZT + 5.5)
        x += 200
    a.box('Steel', CX0, CX1, 4695.0, 4705.0, 503.0, 509.0)
    a.box('Steel', CX0, CX1, 4698.0, 4702.0, 452.0, 456.0)

    # Slender cast piers rising from the heat basin, with dark joints and a steel crosshead.
    for c in CPIERS:
        a.chamfer_post('Graphite', c - 72, c + 72, CY0 + 12, CY1 - 12, -1500, -1340, 10)
        z = -1340.0
        while z < 230:
            z1 = min(z + 300.0, 236.0)
            a.chamfer_post('Cast', c - 60, c + 60, CY0 + 22, CY1 - 22, z, z1 - 6, 10)
            a.chamfer_post('Ink', c - 56, c + 56, CY0 + 26, CY1 - 26, z1 - 6, z1, 8)
            z = z1
        a.box('Ink', c - 78, c + 78, CY0 + 4, CY1 - 4, 236, 248)
        a.box('Steel', c - 70, c + 70, CY0 + 2, CY1 - 2, 248, CZB)
        a.box('Brass', c - 62, c + 62, CY0 + 20, CY1 - 20, 120, 128)
    # The two big columns become anchor piers: fluted on their long faces, brass collars like the
    # relay piers, a graphite drum at the base.
    for c in CANCHORS:
        a.chamfer_post('Graphite', c - 104, c + 104, CY0, CY1 - 10, -1400, -1250, 14)
        a.chamfer_post('Cast', c - 92, c + 92, CY0 + 10, CY1 - 20, -1250, 250, 14)
        for k in range(-3, 4):
            fx = c + k * 26
            for y0, y1 in ((CY0, CY0 + 10), (CY1 - 20, CY1 - 10)):
                a.box('Cast', fx - 8, fx + 8, y0, y1, -1230, 230)
        for zc in (-300.0, 60.0):
            a.chamfer_post('Brass', c - 98, c + 98, CY0 + 4, CY1 - 14, zc, zc + 12, 14)
        a.chamfer_post('Ink', c - 98, c + 98, CY0 + 4, CY1 - 14, 250, 262, 14)
        a.box('Steel', c - 100, c + 100, CY0, CY1, 262, CZB)
    bake(a)
    # A Sci-Fi Cliff service pipe slung between the girders, in segments.
    seg, x = 990.0, CX0 + 30
    i = 0
    while x < CX1 - 60:
        ln = min(seg, CX1 - 30 - x)
        kit('CatwalkPipe_%s_%02d' % (side, i), CL + 'Pipes/SM_pipe_02', (x, 4600.0, 340.0), yaw=-90,
            scale=(.2, ln / 481.0, .2), mir=mir)
        x += seg + 10
        i += 1


# ---- shared art that these structures replace -----------------------------------------------------
def keep_parts(label, name, keep):
    """Copy the parts of a shared art mesh that belong to other features into a new mesh in this
    pass's folder, show the copy and hide the original. The shared asset itself is not changed."""
    src = [a for a in eas.get_all_level_actors() if a.get_actor_label() == label]
    assert len(src) == 1, label
    src = src[0]
    comp = src.get_component_by_class(ue.StaticMeshComponent)
    sm = comp.static_mesh
    loc = src.get_actor_location()
    full = ue.DynamicMesh()
    ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, full, ue.GeometryScriptCopyMeshFromAssetOptions(),
                                                            ue.GeometryScriptMeshReadLOD())
    pool = ue.DynamicMeshPool()
    res = ue.GeometryScript_MeshDecomposition.split_mesh_by_components(full, pool)
    parts = res[1] if isinstance(res, tuple) else res
    out = ue.DynamicMesh()
    kept = 0
    for p in parts:
        b = ue.GeometryScript_MeshQueries.get_mesh_bounding_box(p)
        w = (b.min.x + loc.x, b.max.x + loc.x, b.min.y + loc.y, b.max.y + loc.y, b.min.z + loc.z, b.max.z + loc.z)
        if keep(*w):
            ue.GeometryScript_MeshEdits.append_mesh(out, p, ue.Transform())
            kept += 1
    mats = [m.material_interface for m in sm.static_materials]
    names = [str(m.material_slot_name) for m in sm.static_materials]
    new = save_mesh(out, '%s/SM_%s' % (ASSETS, name), mats, names)
    a = eas.spawn_actor_from_object(new, loc, src.get_actor_rotation())
    finish(a, name)
    comp.modify()
    comp.set_visibility(False)
    return kept, len(parts)


HIDE_BLOCKS = [
    'Block_211', 'Block_212', 'Block_221', 'Block_222',
    'Blue_FloatingPlatformColumn', 'Red_FloatingPlatformColumn', 'Study_RelayRamp1', 'Study_RelayRamp-1',
    'Blue_WalkwayRamp_B', 'Red_WalkwayRamp_B', 'Block_87', 'Block_70',
    'Block_114', 'Block_115', 'Block_116', 'Block_143', 'Block_144', 'Block_145',
    'Block_8', 'Block_9', 'Block_13', 'Block_14',
]
HIDE_ART = ['Induction_ServiceWalkTreads']


def hide_originals():
    found = []
    for act in eas.get_all_level_actors():
        lab = act.get_actor_label()
        if lab in HIDE_BLOCKS or lab in HIDE_ART:
            c = act.get_component_by_class(ue.StaticMeshComponent)
            c.modify()
            c.set_visibility(False)
            if lab in HIDE_BLOCKS:
                act.set_actor_hidden_in_game(True)
                assert c.get_collision_profile_name() == 'BlockAll', lab
            found.append(lab)
    assert sorted(found) == sorted(HIDE_BLOCKS + HIDE_ART), sorted(set(HIDE_BLOCKS + HIDE_ART) - set(found))


def clear():
    for act in eas.get_all_level_actors():
        tags = [str(t) for t in act.tags]
        if TAG in tags or any(t in tags for t in OLD_TAGS):
            eas.destroy_actor(act)
    for act in eas.get_all_level_actors():
        if act.get_actor_label() in ('Induction_ApronAndServiceDeck', 'Induction_FlankCatwalkEdges'):
            act.get_component_by_class(ue.StaticMeshComponent).set_visibility(True)


def build():
    les.set_current_level_by_name(MAP)
    clear()
    hide_originals()
    report = {}
    # The blue gate-ramp dressing goes; the rest of that mesh (the upper-hall face, court markings) stays.
    report['apron'] = keep_parts('Induction_ApronAndServiceDeck', 'ApronKept',
                                 lambda x0, x1, y0, y1, z0, z1: not (x0 >= 2590 and y0 >= 290))
    # The catwalk edges and rails go; the stepping-stone dressings in the pits stay.
    report['flank'] = keep_parts('Induction_FlankCatwalkEdges', 'FlankKept',
                                 lambda x0, x1, y0, y1, z0, z1: z1 < 200)
    for side in ('B', 'R'):
        relay_deck(side)
        gate(side)
    for side in ('N', 'S'):
        catwalk(side)
    assert les.save_current_level()
    return report


REPORT = build()
