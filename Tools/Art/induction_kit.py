"""Shared building kit for the Induction art passes (court, base facade, rooftop).

The same flat-shaded solid builder the relay deck and midfield passes used, made reusable:
  * Asm     : convex faces, extrusions, lathes, sectors and polygon slabs, baked into one static mesh
              per assembly. Coordinates are given in the blue frame; mir=True builds the point mirror
              (x, y) -> (-x, -y) for the red side.
  * Pass    : one construction pass. Owns its asset folder, outliner folder, actor tag and label
              prefix, so a pass can clear and rebuild only its own actors.
  * helpers : convex polygon inset and half-plane clipping, rectangle subtraction, part copying.

Material keys 'Glow' and 'Team' resolve per side: the team light line and the team paint.
Everything this kit spawns has no collision; gameplay collision stays on the original blockout.
"""
import math
from collections import defaultdict

import unreal as ue

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)

MB = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
CL = '/Game/SciFi_Cliff/Meshes/'
BC = '/Game/SF_Brutalist_city/Meshes/'

MAT_PATHS = {
    'Cast': '/Game/BombingRun/Induction/Surfaces/MI_RelayCast',
    'Graphite': '/Game/BombingRun/Induction/Surfaces/MI_GraphiteConcrete',
    'Form': '/Game/BombingRun/Induction/Surfaces/MI_FormConcrete',
    'Course': '/Game/BombingRun/Induction/Surfaces/MI_CourseConcrete',
    'Ember': '/Game/BombingRun/Induction/Surfaces/MI_Ember',
    'HotSeam': '/Game/BombingRun/Induction/Surfaces/MI_HotSeam',
    'Ink': '/Game/BombingRun/Induction/Materials/MI_Ink',
    'Brass': '/Game/BombingRun/Induction/Materials/MI_Brass',
    'Bone': '/Game/BombingRun/Induction/Materials/MI_Bone',
    'Lamp': '/Game/BombingRun/Induction/Materials/MI_Lamp',
    'Cobalt': '/Game/BombingRun/Induction/Materials/MI_Cobalt',
    'Walk': '/Game/SciFi_Cliff/Materials/Tiled/MI_floor',
    'Trim': '/Game/SF_Brutalist_city/Materials/MI_trim_01',
    'Steel': '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05',
    'Tread': '/Game/BombingRun/Materials/Foundry/MI_Foundry_Tread',
    'GlowB': '/Game/BombingRun/Materials/Art/MI_emissive_Blue',
    'GlowR': '/Game/BombingRun/Induction/Midfield/MI_emissive_Red',
}
MATS = {}

H = math.radians(11.25) / 2.0   # half-angle of the 32-way division used for round work


def V(p):
    return ue.Vector(float(p[0]), float(p[1]), float(p[2]))


# ---- materials ------------------------------------------------------------------------------------
def _mi(folder, name, parent_path):
    path = '%s/%s' % (folder, name)
    if db.does_asset_exist(path):
        mi = ue.load_asset(path)
    else:
        tools = ue.AssetToolsHelpers.get_asset_tools()
        mi = tools.create_asset(name, folder, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', ue.load_asset(parent_path))
    return mi


def make_mi(folder, name, parent_path, scalars=None, vectors=None, textures=None):
    """Create or update a material instance in a pass folder (never touches shared materials)"""
    mi = _mi(folder, name, parent_path)
    mel = ue.MaterialEditingLibrary
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, ue.LinearColor(v[0], v[1], v[2], 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, ue.load_asset(v))
    mel.update_material_instance(mi)
    assert db.save_loaded_asset(mi)
    return mi


def load_mats(extra=None):
    MATS.clear()
    for k, p in MAT_PATHS.items():
        MATS[k] = ue.load_asset(p)
    for k, m in (extra or {}).items():
        MATS[k] = m
    missing = [k for k, v in MATS.items() if not v]
    assert not missing, missing


# ---- 2D helpers -----------------------------------------------------------------------------------
def area(poly):
    return 0.5 * sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))


def ccw(poly):
    return poly if area(poly) > 0 else list(reversed(poly))


def inset_poly(poly, d):
    """Shrink a convex polygon by d on every edge"""
    if abs(d) < 1e-6:
        return list(poly)
    poly = ccw(poly)
    n = len(poly)
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-9:
            out.append((q[0], q[1]))
            continue
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append((p[0] + r[0] * t, p[1] + r[1] * t))
    return out if area(out) > 1.0 else None


def clip(poly, a, b, c):
    """Keep the part of a convex polygon where a*x + b*y + c >= 0"""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out if len(out) >= 3 and abs(area(out)) > 1.0 else None


def subtract(rect, cut):
    """Axis-aligned rectangle minus rectangle: up to four pieces"""
    x0, x1, y0, y1 = rect
    c0, c1, d0, d1 = cut
    if c0 >= x1 or c1 <= x0 or d0 >= y1 or d1 <= y0:
        return [rect]
    out = []
    if c0 > x0:
        out.append((x0, c0, y0, y1))
    if c1 < x1:
        out.append((c1, x1, y0, y1))
    lo, hi = max(x0, c0), min(x1, c1)
    if d0 > y0:
        out.append((lo, hi, y0, d0))
    if d1 < y1:
        out.append((lo, hi, d1, y1))
    return [r for r in out if r[1] - r[0] > .5 and r[3] - r[2] > .5]


def subtract_all(rects, cuts):
    for c in cuts:
        rects = [p for r in rects for p in subtract(r, c)]
    return rects


def mirror_rect(r):
    return (-r[1], -r[0], -r[3], -r[2])


def dirv(deg):
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def chord_pt(cx, cy, r, deg, half=H):
    """A vertex of a polygonal ring whose flat edges sit at radius r"""
    rv = r / math.cos(half)
    c, s = dirv(deg)
    return (cx + rv * c, cy + rv * s)


def hashf(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 4294967295.0


# ---- assembly -------------------------------------------------------------------------------------
class Asm:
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
        if mat in ('Glow', 'Team'):
            team = self.team
            if team == 'auto':
                team = 'B' if sum(p[0] for p in pts) / len(pts) > 0 else 'R'
            mat = mat + team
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

    def prism(self, mat, poly, z0, z1):
        """A vertical prism on a convex XY polygon"""
        if poly is None or z1 - z0 < .01:
            return
        poly = ccw(poly)
        self.solid(mat, [[(p[0], p[1], z0) for p in poly], [(p[0], p[1], z1) for p in poly]])

    def slab(self, mat, poly, z0, z1, gap=0.75, bevel=1.0):
        """A paving slab: a joint gap all round and a small bevel on the top arris"""
        lo = inset_poly(poly, gap)
        hi = inset_poly(poly, gap + bevel) if bevel else lo
        if lo is None or hi is None:
            return
        zb = max(z0, z1 - bevel) if bevel else z1
        rings = [[(p[0], p[1], z0) for p in lo], [(p[0], p[1], zb) for p in lo]]
        if bevel:
            rings.append([(p[0], p[1], z1) for p in hi])
        self.solid(mat, rings)

    def rect_slab(self, mat, x0, x1, y0, y1, z0, z1, gap=0.75, bevel=1.0):
        self.slab(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, gap, bevel)

    def lathe(self, mat, cx, cy, profile, n=32, turn=0.0):
        rings = []
        for z, r in profile:
            rv = r / math.cos(math.pi / n)
            rings.append([(cx + rv * math.cos(math.radians(turn + 360.0 * i / n)),
                           cy + rv * math.sin(math.radians(turn + 360.0 * i / n)), z) for i in range(n)])
        self.solid(mat, rings)

    def ring_seg(self, mat, cx, cy, r0, r1, a0, a1, z0, z1, gap=0.0):
        """One segment of a polygonal ring between angles a0..a1 (degrees), flat edges at r0 and r1"""
        half = math.radians(a1 - a0) / 2.0
        if gap:
            g0, g1 = math.degrees(gap / max(r0, 1.0)), math.degrees(gap / r1)
        else:
            g0 = g1 = 0.0
        if r0 < 1.0:
            inner = [(cx, cy)]
        else:
            inner = [chord_pt(cx, cy, r0, a0 + g0, half), chord_pt(cx, cy, r0, a1 - g0, half)]
        outer = [chord_pt(cx, cy, r1, a1 - g1, half), chord_pt(cx, cy, r1, a0 + g1, half)]
        self.prism(mat, inner + outer, z0, z1)

    def ring(self, mat, cx, cy, r0, r1, z0, z1, n=32, turn=-5.625, gap=0.0, skip=()):
        step = 360.0 / n
        for k in range(n):
            if k in skip:
                continue
            self.ring_seg(mat, cx, cy, r0, r1, turn + k * step, turn + (k + 1) * step, z0, z1, gap)

    def xsection(self, mat, stations, y0, y1, bottom, top):
        st = [x for x in stations if top(x) - bottom(x) > .05]
        if len(st) < 2:
            return
        rings = [[(x, y0, bottom(x)), (x, y1, bottom(x)), (x, y1, top(x)), (x, y0, top(x))] for x in st]
        self.solid(mat, rings)

    def chamfer_post(self, mat, x0, x1, y0, y1, z0, z1, c):
        def ring(z):
            return [(x0 + c, y0, z), (x1 - c, y0, z), (x1, y0 + c, z), (x1, y1 - c, z),
                    (x1 - c, y1, z), (x0 + c, y1, z), (x0, y1 - c, z), (x0, y0 + c, z)]
        self.solid(mat, [ring(z0), ring(z1)])

    def chamfer_block(self, mat, x0, x1, y0, y1, z0, z1, c, top=0.0):
        """A block with chamfered vertical corners and an optional chamfered top arris"""
        def ring(z, d):
            a0, a1, b0, b1 = x0 + d, x1 - d, y0 + d, y1 - d
            return [(a0 + c, b0, z), (a1 - c, b0, z), (a1, b0 + c, z), (a1, b1 - c, z),
                    (a1 - c, b1, z), (a0 + c, b1, z), (a0, b1 - c, z), (a0, b0 + c, z)]
        rings = [ring(z0, 0.0), ring(z1 - top, 0.0)]
        if top:
            rings.append(ring(z1, top))
        self.solid(mat, rings)


# ---- a construction pass --------------------------------------------------------------------------
class Pass:
    def __init__(self, map_name, assets, folder, tag, prefix):
        self.map, self.assets, self.folder, self.tag, self.prefix = map_name, assets, folder, tag, prefix
        world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
        assert world.get_name() == map_name, 'open %s first (got %s)' % (map_name, world.get_name())
        les.set_current_level_by_name(map_name)

    def actors(self):
        return eas.get_all_level_actors()

    def find(self, label):
        got = [a for a in self.actors() if a.get_actor_label() == label]
        assert len(got) == 1, (label, len(got))
        return got[0]

    def clear(self):
        for act in self.actors():
            if self.tag in [str(t) for t in act.tags]:
                eas.destroy_actor(act)

    def tag_actor(self, a, label):
        a.set_actor_label(self.prefix + label)
        a.set_folder_path(self.folder)
        a.set_editor_property('tags', [ue.Name(self.tag)])

    def finish(self, a, label):
        self.tag_actor(a, label)
        c = a.get_component_by_class(ue.StaticMeshComponent)
        if c:
            c.set_collision_profile_name('NoCollision')
            c.set_mobility(ue.ComponentMobility.STATIC)
        a.set_actor_enable_collision(False)

    def save_mesh(self, mesh, path, materials, names):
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

    def bake(self, asm):
        names = list(asm.parts.keys())
        if not names:
            return None
        mesh = ue.DynamicMesh()
        for slot, name in enumerate(names):
            v, n, uv, t = asm.parts[name]
            mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=v, normals=n, uv0=uv, triangles=t), slot)
        sm = self.save_mesh(mesh, '%s/SM_%s' % (self.assets, asm.name), [MATS[n] for n in names], names)
        a = eas.spawn_actor_from_object(sm, V(asm.origin))
        self.finish(a, asm.name)
        return a

    def kit(self, label, path, loc, yaw=0.0, pitch=0.0, roll=0.0, scale=(1, 1, 1), mats=None, mir=False):
        m = ue.load_asset(path)
        assert m, path
        if mir:
            loc, yaw = (-loc[0], -loc[1], loc[2]), yaw + 180.0
        a = eas.spawn_actor_from_object(m, V(loc), ue.Rotator(roll, pitch, yaw))
        a.set_actor_scale3d(V(scale))
        for slot, key in (mats or {}).items():
            a.static_mesh_component.set_material(slot, MATS[key])
        self.finish(a, label)
        return a

    def light(self, label, loc, intensity, radius, color, shadows=True, mir=False, spot=None):
        if mir:
            loc = (-loc[0], -loc[1], loc[2])
        if spot:
            a = eas.spawn_actor_from_class(ue.SpotLight, V(loc), ue.Rotator(0.0, spot[0], spot[1]))
            c = a.spot_light_component
            c.set_editor_property('outer_cone_angle', spot[2])
            c.set_editor_property('inner_cone_angle', spot[2] * 0.6)
        else:
            a = eas.spawn_actor_from_class(ue.PointLight, V(loc))
            c = a.point_light_component
        c.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
        c.set_editor_property('intensity', intensity)
        c.set_editor_property('attenuation_radius', radius)
        c.set_editor_property('light_color', ue.Color(color[2], color[1], color[0], 255))
        c.set_editor_property('cast_shadows', shadows)
        self.tag_actor(a, label)
        return a

    def hide_visual(self, labels, keep_collision=True):
        """Hide meshes in this level only; blockout keeps its collision"""
        for lab in labels:
            act = self.find(lab)
            c = act.get_component_by_class(ue.StaticMeshComponent)
            c.modify()
            c.set_visibility(False)
            if keep_collision and c.get_collision_profile_name() == 'BlockAll':
                act.set_actor_hidden_in_game(True)

    def keep_parts(self, label, name, keep):
        """Copy the parts of an existing art mesh that should stay into a new mesh in this pass's
        folder, show the copy and hide the original. The source asset is not changed."""
        src = self.find(label)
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
        new = self.save_mesh(out, '%s/SM_%s' % (self.assets, name), mats, names)
        a = eas.spawn_actor_from_object(new, loc, src.get_actor_rotation())
        self.finish(a, name)
        comp.modify()
        comp.set_visibility(False)
        return kept, len(parts)
