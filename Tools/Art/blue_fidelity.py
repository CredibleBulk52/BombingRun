"""Blue base fidelity pass (runs in Lvl_BRInduction_BlueFidelity).

Separate stages, each with its own actor tag, so each can be rebuilt alone:
    runpy.run_path(this_file, init_globals={'STAGES': ['banners']})
Stages: banners, bridge, vents, recesses, towers, floors.

Everything spawned here is visual only (no collision). Old art that a stage replaces is hidden in this
level (or copied without the replaced parts); no shared source asset is edited.
"""
import importlib
import math
import os
import sys

import unreal as ue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import induction_kit as K  # noqa: E402
importlib.reload(K)

MAP = 'Lvl_BRInduction_BlueFidelity'
ASSETS = '/Game/BombingRun/Induction/BlueFidelity'
FOLDER = 'Prototype/BlueFidelity'
REPORT = {}
mel = ue.MaterialEditingLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()


def stage(tag):
    return K.Pass(MAP, ASSETS, FOLDER + '/' + tag, 'BlueFid' + tag, 'BF_%s_' % tag)


# ======================================================================================================
# Shared materials
# ======================================================================================================
def shared_mats():
    court = '/Game/BombingRun/Induction/Court/'
    facade = '/Game/BombingRun/Induction/Facade/'
    m = {
        'CastA': ue.load_asset(court + 'MI_CourtCastA'),
        'CastC': ue.load_asset(court + 'MI_CourtCastC'),
        'Corr': ue.load_asset(court + 'MI_Corrugated'),
        'FSteel': ue.load_asset(facade + 'MI_FacadeSteel'),
        'FSteelLight': ue.load_asset(facade + 'MI_FacadeSteelLight'),
        'FCast': ue.load_asset(facade + 'MI_FacadeCast'),
        'Grille': ue.load_asset('/Game/Metal_Grille_Materials/Materials/M_Metal_Grille_3'),
    }
    return m


# ======================================================================================================
# 1. Banners
# ======================================================================================================
# Each banner hangs from a steel batten clamped under the tower's lamp header. Measured from the towers:
#   north (EastRelayPier) header 2560..2700, front face x 4011;  south (WestRelayPier) header 2890..3030.
BANNERS = {          # name: (centre y, header underside z, bottom z)
    'North': (2700.0, 2560.0, 920.0),
    'South': (-2650.0, 2890.0, 920.0),
}
HALF_W = 327.0       # half width (the old banners ran 2348..3002)
XF = 3921.0          # cloth plane (front face), in front of the gate straps at x 3933
HEADER_FACE = 4011.0
WING = [(-84.6, 1877.5), (-223.5, 1995.9), (-72.5, 1950.6), (-23.0, 1889.6), (-23.0, 1760.3)]  # reflex vertex first
DIAMOND = [(42.9, 1971.7), (0.0, 2050.3), (-42.9, 1971.7), (0.0, 1917.4)]
SEAMS = (-163.5, 0.0, 163.5)


def banner_material():
    """M_BRBannerCloth: fabric with a gentle, height-masked breeze in world position offset.
    Offset is along world X only (the banners face the court), so cloth, insignia and hem move as one."""
    path = ASSETS + '/M_BRBannerCloth'
    if K.db.does_asset_exist(path):
        return ue.load_asset(path)
    m = tools.create_asset('M_BRBannerCloth', ASSETS, ue.Material, ue.MaterialFactoryNew())
    E = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)  # noqa: E731

    def scalar(name, val, x, y):
        e = E(ue.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', name)
        e.set_editor_property('default_value', val)
        return e

    def op(cls, a, b, x, y, ina='A', inb='B'):
        e = E(cls, x, y)
        mel.connect_material_expressions(a, '', e, ina)
        if b is not None:
            mel.connect_material_expressions(b, '', e, inb)
        return e

    def const(v, x, y):
        e = E(ue.MaterialExpressionConstant, x, y)
        e.set_editor_property('r', v)
        return e

    def mask(src, chan, x, y):
        e = E(ue.MaterialExpressionComponentMask, x, y)
        for c in 'rgba':
            e.set_editor_property(c, c == chan)
        mel.connect_material_expressions(src, '', e, '')
        return e

    def sine(src, x, y):
        e = E(ue.MaterialExpressionSine, x, y)
        e.set_editor_property('period', 2.0 * math.pi)
        mel.connect_material_expressions(src, '', e, '')
        return e

    # surface
    col = E(ue.MaterialExpressionVectorParameter, -600, -400)
    col.set_editor_property('parameter_name', 'Color')
    col.set_editor_property('default_value', ue.LinearColor(0.03, 0.14, 0.34, 1))
    mel.connect_material_property(col, '', ue.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(scalar('Roughness', 0.82, -600, -250), '', ue.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(scalar('Metallic', 0.0, -600, -200), '', ue.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(scalar('Specular', 0.35, -600, -150), '', ue.MaterialProperty.MP_SPECULAR)
    uv = E(ue.MaterialExpressionTextureCoordinate, -900, -60)
    tiling = scalar('WeaveTiling', 6.0, -900, 0)
    uvt = op(ue.MaterialExpressionMultiply, uv, tiling, -760, -40)
    tex = E(ue.MaterialExpressionTextureSampleParameter2D, -600, -60)
    tex.set_editor_property('parameter_name', 'Weave')
    tex.set_editor_property('texture', ue.load_asset('/Game/SF_Brutalist_city/Textures/T_flags/T_flag_brutalist_N'))
    tex.set_editor_property('sampler_type', ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(uvt, '', tex, 'UVs')
    flat = E(ue.MaterialExpressionConstant3Vector, -600, 120)
    flat.set_editor_property('constant', ue.LinearColor(0, 0, 1, 1))
    lerp = E(ue.MaterialExpressionLinearInterpolate, -380, 0)
    mel.connect_material_expressions(flat, '', lerp, 'A')
    mel.connect_material_expressions(tex, 'RGB', lerp, 'B')
    mel.connect_material_expressions(scalar('WeaveStrength', 0.45, -600, 200), '', lerp, 'Alpha')
    mel.connect_material_property(lerp, '', ue.MaterialProperty.MP_NORMAL)

    # breeze: s = sin(T*1.3 + Y*.012 + Z*.004) + .45 sin(T*2.9 + Y*.031 - Z*.007)
    wp = E(ue.MaterialExpressionWorldPosition, -1500, 400)
    t = E(ue.MaterialExpressionTime, -1500, 560)
    spd = scalar('WindSpeed', 1.0, -1500, 620)
    ts = op(ue.MaterialExpressionMultiply, t, spd, -1350, 580)
    wy, wz = mask(wp, 'g', -1350, 380), mask(wp, 'b', -1350, 460)

    def wave(ft, fy, fz, x, y):
        a = op(ue.MaterialExpressionMultiply, ts, const(ft, x - 120, y), x, y)
        b = op(ue.MaterialExpressionMultiply, wy, const(fy, x - 120, y + 40), x, y + 40)
        c = op(ue.MaterialExpressionMultiply, wz, const(fz, x - 120, y + 80), x, y + 80)
        return sine(op(ue.MaterialExpressionAdd, op(ue.MaterialExpressionAdd, a, b, x + 120, y), c, x + 240, y + 40),
                    x + 360, y + 40)

    s1 = wave(1.3, 0.012, 0.004, -1150, 400)
    s2 = wave(2.9, 0.031, -0.007, -1150, 560)
    s = op(ue.MaterialExpressionAdd, s1, op(ue.MaterialExpressionMultiply, s2, const(0.45, -700, 640), -600, 600),
           -480, 480)
    # height mask: ((TopZ - Z) / Length) clamped, ^1.4 -> still at the batten, freest at the hem
    drop = op(ue.MaterialExpressionSubtract, scalar('TopZ', 2600.0, -1150, 760), wz, -1000, 760)
    frac = op(ue.MaterialExpressionDivide, drop, scalar('Length', 1700.0, -1150, 820), -880, 780)
    sat = E(ue.MaterialExpressionSaturate, -760, 780)
    mel.connect_material_expressions(frac, '', sat, '')
    pw = op(ue.MaterialExpressionPower, sat, const(1.4, -760, 840), -640, 800, 'Base', 'Exponent')
    amp = op(ue.MaterialExpressionMultiply, pw, scalar('Amplitude', 5.0, -640, 860), -520, 800)
    dx = op(ue.MaterialExpressionMultiply, s, amp, -360, 600)
    zero = const(0.0, -360, 700)
    v2 = op(ue.MaterialExpressionAppendVector, dx, zero, -240, 620)
    v3 = op(ue.MaterialExpressionAppendVector, v2, zero, -120, 640)
    mel.connect_material_property(v3, '', ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    mel.recompile_material(m)
    assert K.db.save_loaded_asset(m)
    return m


def banner_mis(name, top, length):
    parent = ASSETS + '/M_BRBannerCloth'
    common = {'TopZ': top, 'Length': length}
    return {
        'Cloth': K.make_mi(ASSETS, 'MI_Banner%sCloth' % name, parent,
                           scalars=dict(common, Roughness=0.9, Specular=0.22, WeaveTiling=3.0, WeaveStrength=0.35),
                           vectors={'Color': (0.016, 0.080, 0.230)}),
        'Seam': K.make_mi(ASSETS, 'MI_Banner%sSeam' % name, parent,
                          scalars=dict(common, Roughness=0.9, WeaveStrength=0.2),
                          vectors={'Color': (0.008, 0.042, 0.13)}),
        'Mark': K.make_mi(ASSETS, 'MI_Banner%sMark' % name, parent,
                          scalars=dict(common, Roughness=0.86, WeaveTiling=5.0, WeaveStrength=0.35),
                          vectors={'Color': (0.81, 0.84, 0.79)}),
        'Hem': K.make_mi(ASSETS, 'MI_Banner%sHem' % name, parent,
                         scalars=dict(common, Roughness=0.42, Metallic=1.0, WeaveStrength=0.0),
                         vectors={'Color': (0.05, 0.056, 0.064)}),
    }


class Sheet:
    """Builds smooth (shared-normal) grid surfaces into per-material buffers"""

    def __init__(self, origin):
        self.origin = origin
        self.parts = {}

    def buf(self, mat):
        return self.parts.setdefault(mat, [[], [], [], []])

    def vert(self, mat, p, n, uv):
        v, ns, uvs, _ = self.buf(mat)
        v.append(ue.Vector(p[0] - self.origin[0], p[1] - self.origin[1], p[2] - self.origin[2]))
        ns.append(ue.Vector(*n))
        uvs.append(ue.Vector2D(*uv))
        return len(v) - 1

    def tri(self, mat, a, b, c):
        self.buf(mat)[3].append(ue.IntVector(a, b, c))

    def bake(self, P, name, mats):
        names = list(self.parts.keys())
        mesh = ue.DynamicMesh()
        for slot, n in enumerate(names):
            v, ns, uv, t = self.parts[n]
            mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=v, normals=ns, uv0=uv, triangles=t),
                                        slot)
        sm = P.save_mesh(mesh, '%s/SM_%s' % (ASSETS, name), [mats[n] for n in names], names)
        a = K.eas.spawn_actor_from_object(sm, K.V(self.origin))
        P.finish(a, name)
        a.static_mesh_component.set_editor_property('cast_shadow', True)
        return a


class Banner:
    """One hanging banner: cloth plane x = xf, centre yc, half width hw, batten (cloth top) at top,
    hem at bottom(u) (u = y - yc). Insignia scaled by k and dropped so its base sits at mark_z."""

    def __init__(self, name, yc, hw, top, bottom, xf, k, mark_z, seams, slope=None):
        self.name, self.yc, self.hw, self.top, self.xf, self.k = name, yc, hw, top, xf, k
        self.bottom = bottom
        self.mark_z, self.seams = mark_z, seams
        self.low = min(bottom(-hw), bottom(hw), bottom(0.0))
        self.length = top - self.low

    def d(self, y, z):
        u = y - self.yc
        drop = (self.top - z) / self.length
        ramp = min(1.0, max(0.0, (drop - 0.02) / 0.30)) ** 1.5
        s = self.hw / 327.0
        f = (3.6 * s * math.sin(u * 2 * math.pi / (96.0 * s) + 0.7) + 1.4 * s * math.sin(u * 2 * math.pi / (41.0 * s) + 2.1)
             + 0.8 * math.sin(u * 2 * math.pi / 23.0 + z * 0.004))
        f *= ramp * (0.75 + 0.25 * drop)
        f += 1.5 * drop + 2.5 * (abs(u) / self.hw) ** 4 * drop
        if self.top - z < 45.0:
            g = 1.0 - (self.top - z) / 45.0
            f += 1.6 * g * abs(math.sin(u * math.pi / (109.0 * s)))
        return f

    def normal(self, y, z, front=True, d=None):
        d = d or self.d
        e = 0.6
        dy = (d(y + e, z) - d(y - e, z)) / (2 * e)
        dz = (d(y, z + e) - d(y, z - e)) / (2 * e)
        n = (-1.0, -dy, -dz) if front else (1.0, dy, dz)
        L = math.sqrt(sum(c * c for c in n))
        return tuple(c / L for c in n)

    def grid(self, sheet, mat, u0, u1, ncol, v0, v1, nrow, front=True, lift=0.0, back=0.0, d=None, zfn=None):
        """Grid over u in [u0,u1], v in [v0,v1] (v=0 at the batten, 1 at the hem)"""
        d = d or self.d
        zfn = zfn or (lambda u, v: self.top - v * (self.top - self.bottom(u)))
        idx = []
        for r in range(nrow + 1):
            v = v0 + (v1 - v0) * r / nrow
            row = []
            for c in range(ncol + 1):
                u = u0 + (u1 - u0) * c / ncol
                y, z = self.yc + u, zfn(u, v)
                p = (self.xf + back - d(y, z) - lift, y, z)
                row.append(sheet.vert(mat, p, self.normal(y, z, front, d), (y / 650.0, -z / 650.0)))
            idx.append(row)
        for r in range(nrow):
            for c in range(ncol):
                a, b, cc, dd = idx[r][c], idx[r][c + 1], idx[r + 1][c + 1], idx[r + 1][c]
                if front:
                    sheet.tri(mat, a, dd, cc); sheet.tri(mat, a, cc, b)
                else:
                    sheet.tri(mat, a, cc, dd); sheet.tri(mat, a, b, cc)
        return idx

    def poly(self, sheet, mat, poly, lift, n):
        pts = [(self.yc + p[0] * self.k, self.mark_z + (p[1] - 1760.3) * self.k) for p in poly]
        for i in range(1, len(pts) - 1):
            A, B, C = pts[0], pts[i], pts[i + 1]
            if (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) > 0:
                B, C = C, B
            g = {}
            for a in range(n + 1):
                for b in range(n + 1 - a):
                    y = A[0] + (B[0] - A[0]) * a / n + (C[0] - A[0]) * b / n
                    z = A[1] + (B[1] - A[1]) * a / n + (C[1] - A[1]) * b / n
                    g[(a, b)] = sheet.vert(mat, (self.xf - self.d(y, z) - lift, y, z), self.normal(y, z),
                                           (y / 300.0, -z / 300.0))
            for a in range(n):
                for b in range(n - a):
                    sheet.tri(mat, g[(a, b)], g[(a, b + 1)], g[(a + 1, b)])
                    if b < n - a - 1:
                        sheet.tri(mat, g[(a + 1, b)], g[(a, b + 1)], g[(a + 1, b + 1)])

    def build(self, P):
        mats = banner_mis(self.name, self.top, self.length)
        sheet = Sheet((self.xf, self.yc, self.low))
        hw = self.hw
        ncol, nrow = int(hw / 4.7), int(self.length / 14.0)
        hem = 9.0 / self.length
        self.grid(sheet, 'Cloth', -hw, hw, ncol, 0.0, 1.0 - hem, nrow)
        self.grid(sheet, 'Cloth', -hw, hw, ncol, 0.0, 1.0, nrow, front=False, back=1.2)
        # rolled hem pocket
        self.grid(sheet, 'Cloth', -hw, hw, ncol, 1.0 - hem, 1.0, 6,
                  d=lambda y, z: self.d(y, z) + 1.2 * math.sin(math.pi * min(1.0, max(0.0, (z - self.bottom(y - self.yc)) / 9.0))))
        # side edges
        for u in (-hw, hw):
            s = 1.0 if u > 0 else -1.0
            prev = None
            for r in range(nrow + 1):
                v = r / nrow
                y = self.yc + u
                z = self.top - v * (self.top - self.bottom(u))
                q = [sheet.vert('Cloth', (self.xf - self.d(y, z) + b, y, z), (0.0, s, 0.0), (b / 50.0, -z / 50.0))
                     for b in (0.0, 1.2)]
                if prev:
                    if s > 0:
                        sheet.tri('Cloth', prev[0], q[0], q[1]); sheet.tri('Cloth', prev[0], q[1], prev[1])
                    else:
                        sheet.tri('Cloth', prev[0], q[1], q[0]); sheet.tri('Cloth', prev[0], prev[1], q[1])
                prev = q
        # seams, broken around the insignia
        mz0, mz1 = self.mark_z - 15.0, self.mark_z + 310.0 * self.k
        for su in self.seams:
            u = su * hw / 327.0
            hit = abs(u) < 240.0 * self.k
            spans = [(0.0, 1.0)]
            if hit:
                va = (self.top - mz1) / (self.top - self.bottom(u))
                vb = (self.top - mz0) / (self.top - self.bottom(u))
                spans = [(0.0, va), (vb, 1.0 - hem)]
            for v0, v1 in spans:
                if v1 - v0 > 0.01:
                    self.grid(sheet, 'Seam', u - 1.0, u + 1.0, 1, v0, v1, max(2, int((v1 - v0) * nrow)), lift=0.25)
        # insignia
        nn = max(10, int(18 * self.k))
        self.poly(sheet, 'Mark', WING, 1.0, nn)
        self.poly(sheet, 'Mark', [(-p[0], p[1]) for p in WING], 1.0, nn)
        self.poly(sheet, 'Mark', DIAMOND, 1.0, max(8, int(12 * self.k)))
        # weight bar inside the hem
        self.grid(sheet, 'Hem', -hw - 3.0, hw + 3.0, ncol, 1.0 - hem * 0.75, 1.0 - hem * 0.2, 2,
                  d=lambda y, z: self.d(y, z) + 2.2)
        sheet.bake(P, 'Banner' + self.name, mats)


def batten(a, xf, y0, y1, zc):
    rings = [[(xf + 0.6 + 6.0 * math.cos(2 * math.pi * k / 12), y, zc + 6.0 * math.sin(2 * math.pi * k / 12))
              for k in range(12)] for y in (y0, y1)]
    a.solid('FSteel', rings)
    for y, s in ((y0, -1.0), (y1, 1.0)):
        a.solid('FSteelLight', [[(xf + 0.6 + 8.0 * math.cos(2 * math.pi * k / 12), y + s * w,
                                  zc + 8.0 * math.sin(2 * math.pi * k / 12)) for k in range(12)] for w in (0.0, 5.0)])


def clamp(a, xf, y, zc):
    a.box('FSteel', xf - 4.0, xf + 6.0, y - 5.0, y + 5.0, zc - 8.0, zc + 8.0)
    a.box('FSteelLight', xf - 5.5, xf - 4.0, y - 2.0, y + 2.0, zc - 3.0, zc + 3.0)


def tower_banner(P, name, yc, header_z):
    zc = header_z - 10.0
    b = Banner(name, yc, HALF_W, zc, lambda u: 920.0, XF, 1.0, 1760.3, SEAMS)
    b.build(P)
    a = K.Asm('BannerHardware' + name, (XF, yc, header_z))
    batten(a, XF, yc - HALF_W - 22.0, yc + HALF_W + 22.0, zc)
    for k in range(5):
        y = yc - HALF_W + 10.0 + k * (2 * HALF_W - 20.0) / 4
        clamp(a, XF, y, zc)
        a.box('FSteel', XF - 1.0, HEADER_FACE, y - 1.5, y + 1.5, zc + 6.0, header_z - 1.0)
        a.solid('FSteel', [[(XF - 1.0, y + s, header_z - 1.0), (HEADER_FACE, y + s, header_z - 1.0),
                            (HEADER_FACE, y + s, header_z + 34.0)] for s in (-1.5, 1.5)])
        a.box('FSteel', HEADER_FACE - 1.5, HEADER_FACE, y - 7.0, y + 7.0, header_z - 2.0, header_z + 38.0)
        for bz in (header_z + 8.0, header_z + 28.0):
            for by in (y - 3.75, y + 3.75):
                a.box('FSteelLight', HEADER_FACE - 3.0, HEADER_FACE - 1.5, by - 1.25, by + 1.25, bz - 1.5, bz + 1.5)
    P.bake(a)


# The pennant under the gantry: hung from the girder's sloping bottom flange (x 4249..4440, underside
# 2510 at |y| 1510 rising to 2570 at |y| 760) by drop rods of different lengths.
GANTRY = (-1035.0, 210.0, 2500.0, 4300.0)   # centre y, half width, batten z, cloth plane


def gantry_banner(P):
    yc, hw, zc, xf = GANTRY
    b = Banner('Gantry', yc, hw, zc, lambda u: 1700.0 + 34.0 * abs(u) / hw, xf, 0.698, 2116.0, (-0.5, 0.5))
    b.build(P)
    a = K.Asm('BannerHardwareGantry', (xf, yc, zc))
    batten(a, xf, yc - hw - 16.0, yc + hw + 16.0, zc)

    def soffit(y):
        t = min(1.0, max(0.0, (abs(y) - 760.0) / 750.0))
        return 2570.0 - 60.0 * t

    for k in range(4):
        y = yc - hw + 12.0 + k * (2 * hw - 24.0) / 3
        clamp(a, xf, y, zc)
        top = soffit(y)
        a.lathe('FSteel', xf + 0.6, y, [(zc + 6.0, 1.6), (top, 1.6)], n=8)                 # drop rod
        a.box('FSteel', xf - 6.0, xf + 7.0, y - 6.0, y + 6.0, top - 2.0, top)             # flange clip
        a.box('FSteelLight', xf - 3.0, xf + 4.0, y - 3.0, y + 3.0, top - 4.5, top - 2.0)
    P.bake(a)


def banners():
    P = stage('Banners')
    banner_material()
    P.clear()
    P.hide_visual(['Induction_B1Standards'])
    for name, (yc, hz, bz) in BANNERS.items():
        tower_banner(P, name, yc, hz)
    gantry_banner(P)
    b1 = P.find('Induction_PierNumber')
    b1.modify()
    loc = b1.get_actor_location()
    b1.set_actor_location(ue.Vector(XF - 7.0, loc.y, loc.z), False, False)
    REPORT['banners'] = len(BANNERS) + 1


# ======================================================================================================
# 2. Bridge: fabricated knee trusses under the gantry girders
# ======================================================================================================
# Gantry girders (RelayBridge, world): front flange x 4249..4440, rear 5009..5200. Underside is a fish
# belly: 2570 for |y|<760, 2570->2510 at |y| 1510, 2510->2380 at |y| 2180. Tower faces at |y| 2100.
GIRDERS = (4344.5, 5104.5)
YW = 2100.0


def soffit(ay):
    ay = abs(ay)
    if ay < 760.0:
        return 2570.0
    if ay < 1510.0:
        return 2570.0 - 60.0 * (ay - 760.0) / 750.0
    return 2510.0 - 130.0 * min(1.0, (ay - 1510.0) / 670.0)


def beam(a, mat, p0, p1, w, h, up=(0.0, 0.0, 1.0)):
    """A rectangular member from p0 to p1, w across (x), h in the y-z plane (perpendicular to the axis)"""
    d = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in d))
    t = [c / L for c in d]
    ex = (1.0, 0.0, 0.0)
    n = (t[1] * ex[2] - t[2] * ex[1], t[2] * ex[0] - t[0] * ex[2], t[0] * ex[1] - t[1] * ex[0])
    nl = math.sqrt(sum(c * c for c in n)) or 1.0
    n = [c / nl for c in n]

    def ring(p, hh):
        return [(p[0] + sx * w / 2.0, p[1] + sn * hh / 2.0 * n[1], p[2] + sn * hh / 2.0 * n[2])
                for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hh = h if isinstance(h, tuple) else (h, h)
    a.solid(mat, [ring(p0, hh[0]), ring(p1, hh[1])])


def ibeam(a, p0, p1, xc, depth, bf=44.0, tf=5.0, tw=3.0):
    """Tapered welded I-section in the y-z plane; flanges are the top/bottom edges"""
    d0, d1 = depth
    dy, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dy, dz)
    ny, nz = -dz / L, dy / L
    if nz < 0:
        ny, nz = -ny, -nz

    def pt(p, off):
        return (xc, p[0] + ny * off, p[1] + nz * off)

    for sgn in (1.0, -1.0):   # flanges
        a.solid('FSteel', [[(xc + sx * bf / 2, *pt(p, sgn * (dd / 2 - tf / 2) + sz * tf / 2)[1:])
                            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, dd in ((p0, d0), (p1, d1))])
    a.solid('FSteel', [[(xc + sx * tw / 2, *pt(p, sz * (dd / 2 - tf))[1:])
                        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, dd in ((p0, d0), (p1, d1))])
    # web stiffeners
    n = int(L / 110.0)
    for k in range(1, n):
        f = k / n
        p = (p0[0] + dy * f, p0[1] + dz * f)
        dd = d0 + (d1 - d0) * f
        a0, a1 = pt(p, -(dd / 2 - tf)), pt(p, dd / 2 - tf)
        for sx in (-1.0, 1.0):
            xm = xc + sx * (tw / 2 + (bf / 2 - 2.0 - tw / 2) / 2)
            beam(a, 'FSteelLight', (xm, a0[1], a0[2]), (xm, a1[1], a1[2]), bf / 2 - 2.0 - tw / 2, 2.4)


def bolts(a, x, y, z, ny, nz, step=7.0, face=-1.0):
    """A grid of hex bolt heads on a plate face at x, pointing along face*x"""
    for i in range(ny):
        for j in range(nz):
            by = y + (i - (ny - 1) / 2.0) * step
            bz = z + (j - (nz - 1) / 2.0) * step
            a.solid('FSteelLight', [[(x + face * h, by + 2.0 * math.cos(math.pi / 3 * k), bz + 2.0 * math.sin(math.pi / 3 * k))
                                      for k in range(6)] for h in (0.0, 1.6)])


def gusset(a, x0, x1, pts):
    """Plate between x0..x1 with the outline pts [(y, z), ...] (convex)"""
    a.solid('FSteel', [[(x, y, z) for (y, z) in pts] for x in (x0, x1)])


def pin(a, xa, xb, y, z, r=7.0):
    a.solid('FSteelLight', [[(x, y + r * math.cos(2 * math.pi * k / 12), z + r * math.sin(2 * math.pi * k / 12))
                             for k in range(12)] for x in (xa, xb)])
    for x, s in ((xa, -1.0), (xb, 1.0)):
        a.solid('FSteel', [[(x + s * h, y + 1.5 * r * math.cos(math.pi / 3 * k), z + 1.5 * r * math.sin(math.pi / 3 * k))
                            for k in range(6)] for h in (0.0, 4.0)])


def knee(a, xc, s):
    """One knee truss under a girder end. s = -1 south, +1 north. Built in the y-z plane, twin planes."""
    Y = lambda d: s * d  # noqa: E731  (d = |y|)
    A = (YW - 95.0, 1995.0)            # lower pin on the tower bracket
    B = (1450.0, soffit(1450.0) - 18)  # upper pin under the girder
    planes = (xc - 72.0, xc + 72.0)
    # ---- tower bracket: wall plate, pin lugs, stiffeners, bearing shelf for the girder end
    a.box('FSteel', xc - 118.0, xc + 118.0, *sorted((Y(YW - 5.0), Y(YW + 1.0))), 1860.0, 2385.0)
    for xx in (xc - 104.0, xc - 52.0, xc + 52.0, xc + 104.0):          # wall bolts
        for zz in (1876.0, 2370.0):
            a.solid('FSteelLight', [[(xx + 2.2 * math.cos(math.pi / 3 * k), Y(YW - 5.0 - h), zz + 2.2 * math.sin(math.pi / 3 * k))
                                      for k in range(6)] for h in (0.0, 2.0)])
    for px in planes:                                                   # pin lugs (clevis plates)
        for o in (-17.0, 17.0):
            gusset(a, px + o - 2.0, px + o + 2.0, [(Y(YW - 5.0), 1940.0), (Y(YW - 5.0), 2070.0),
                                                   (Y(A[0] - 12.0), 2030.0), (Y(A[0] - 18.0), 1985.0)])
    pin(a, planes[0] - 24.0, planes[1] + 24.0, Y(A[0]), A[1], 7.0)
    # girder seat: shelf with a bearing pad and triangular stiffeners
    a.box('FSteel', xc - 118.0, xc + 118.0, *sorted((Y(YW - 5.0), Y(YW - 70.0))), 2350.0, 2368.0)
    a.box('Ink', xc - 100.0, xc + 100.0, *sorted((Y(YW - 8.0), Y(YW - 62.0))), 2368.0, 2380.0)
    for xx in (xc - 110.0, xc, xc + 110.0):
        gusset(a, xx - 2.0, xx + 2.0, [(Y(YW - 5.0), 2350.0), (Y(YW - 66.0), 2350.0), (Y(YW - 5.0), 2240.0)])
    # ---- the two strut planes: tapered welded I chord + lacing to the haunch
    ts = (0.0, 0.34, 0.68, 1.0)
    S = [(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t) for t in ts]
    for px in planes:
        ibeam(a, (Y(A[0] - 6.0), A[1] + 4.0), (Y(B[0] + 8.0), B[1] - 4.0), px, (78.0, 52.0), bf=30.0)
        # verticals (paired angles) and diagonals between chord and girder haunch
        for i in (1, 2):
            y, z = S[i]
            beam(a, 'FSteel', (px, Y(y), z + 30.0), (px, Y(y), soffit(y) - 2.0), 20.0, 12.0)
        for i in (1, 2):
            y0, z0 = S[i]
            y1 = S[i - 1][0] if i == 1 else S[i - 1][0]
            yh = S[i - 1][0] - 40.0 if i == 1 else S[i - 1][0]
            beam(a, 'FSteel', (px, Y(y0 + 8.0), z0 + 30.0), (px, Y(yh), soffit(yh) - 2.0), 16.0, 10.0)
        # gusset plates at the chord joints, either side of the chord
        for i in (1, 2):
            y, z = S[i]
            for o in (-17.0, 15.0):
                gusset(a, px + o, px + o + 2.0, [(Y(y - 34.0), z - 26.0), (Y(y + 30.0), z - 18.0), (Y(y + 26.0), z + 60.0),
                                                  (Y(y - 30.0), z + 56.0)])
                bolts(a, px + (o if o < 0 else o + 2.0), Y(y), z + 22.0, 2, 3, step=12.0,
                      face=-1.0 if o < 0 else 1.0)
    # batten plates tying the twin planes together
    for t in (0.17, 0.51, 0.85):
        y, z = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
        a.box('FSteel', planes[0] - 15.0, planes[1] + 15.0, *sorted((Y(y - 14.0), Y(y + 14.0))), z - 3.0, z + 3.0)
    # ---- girder end: hanger plates welded under the flange, pin, and web stiffeners on the girder face
    for px in planes:
        for o in (-17.0, 17.0):
            gusset(a, px + o - 2.0, px + o + 2.0, [(Y(B[0] - 46.0), soffit(B[0] - 46.0) + 1.0),
                                                   (Y(B[0] + 46.0), soffit(B[0] + 46.0) + 1.0),
                                                   (Y(B[0] + 16.0), B[1] - 16.0), (Y(B[0] - 16.0), B[1] - 16.0)])
    pin(a, planes[0] - 24.0, planes[1] + 24.0, Y(B[0]), B[1], 6.0)
    a.box('FSteel', xc - 98.0, xc + 98.0, *sorted((Y(B[0] - 58.0), Y(B[0] + 58.0))),
          soffit(B[0] + 58.0) - 3.0, soffit(B[0] + 58.0) + 1.0)        # doubler plate under the flange
    for d in (B[0] - 40.0, B[0], B[0] + 40.0, A[0] - 30.0, (A[0] + B[0]) / 2.0):
        for fx in (xc - 95.5, xc + 95.5):                               # bearing stiffeners on the girder sides
            xa, xb = (fx - 2.5, fx) if fx < xc else (fx, fx + 2.5)
            a.box('FSteelLight', xa, xb, *sorted((Y(d - 1.5), Y(d + 1.5))), soffit(d) + 2.0, soffit(d) + 140.0)
    # cable tray carried along the knee (services to the gantry lamps)
    for px in (planes[0] - 40.0,):
        beam(a, 'Ink', (px, Y(A[0] - 60.0), A[1] + 60.0), (px, Y(B[0] + 60.0), B[1] + 24.0), 10.0, 8.0)


def bridge():
    P = stage('Bridge')
    P.clear()
    banner_y = (-1260.0, -810.0)

    def keep(x0, x1, y0, y1, z0, z1):
        if x1 < 4245.0 and y0 > banner_y[0] and y1 < banner_y[1] and z1 < 2600.0:
            return False                                     # the old flat gantry banner and its insignia
        if z0 < 2370.0 and (abs(y0) > 1100.0 or abs(y1) > 1100.0) and (min(abs(y0), abs(y1)) > 1100.0):
            return False                                     # block knee braces and corbels
        return True
    kept, total = P.keep_parts('Induction_RelayBridge', 'GantryKept', keep)
    a = K.Asm('GantryKnees', (4700.0, 0.0, 2200.0))
    for xc in GIRDERS:
        for s in (-1.0, 1.0):
            knee(a, xc, s)
    P.bake(a)
    # 2026-12-13 (Claude): the girders, soffit truss and knee braces stood clear of the deck blockout with no
    # collision; they now collide as their own triangles (no jump pad arc passes under the bridge)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['BF_Bridge_GantryKept', 'BF_Bridge_GantryKnees'], save=False)
    REPORT['bridge'] = (kept, total)


# ======================================================================================================
# 3. Vent wall (SideHallIntake): framed aerofoil louvre banks over a screened plenum
# ======================================================================================================
# The intake keeps its concrete fins (y 3220..3305, 4100..4185, 5050..5135, 5400..5485), hood and sill.
# Its four slab louvres (x 5090..5232, z 1775..2425) are replaced by three framed louvre banks.
VENT_BAYS = ((3180.0, 3220.0), (3305.0, 4100.0), (4185.0, 5050.0), (5135.0, 5400.0), (5400.0, 5430.0))
VENT_Z = (1680.0, 2455.0)
VENT_X = 5105.0          # front of the blade line
PLENUM_X = 5220.0        # face of the dark back panel (x 5220..5305)


def louvre_bank(a, y0, y1):
    z0, z1 = VENT_Z
    fx = VENT_X
    # perimeter frame: deep steel channel set into the concrete reveal
    a.box('FSteel', fx - 6.0, fx + 44.0, y0, y1, z0, z0 + 12.0)                       # sill channel
    a.box('FSteel', fx - 6.0, fx + 44.0, y0, y1, z1 - 12.0, z1)                       # head channel
    a.box('FSteelLight', fx - 9.0, fx - 6.0, y0, y1, z0 + 2.0, z0 + 6.0)              # sill drip
    for yy, s in ((y0, 1.0), (y1, -1.0)):
        a.box('FSteel', fx - 6.0, fx + 44.0, *sorted((yy, yy + s * 10.0)), z0, z1)    # jamb channels
    # blades: angled aerofoils with a drip lip, 21 cm pitch
    n = int((z1 - z0 - 30.0) / 21.0)
    pitch = (z1 - z0 - 30.0) / n
    for k in range(n):
        zc = z0 + 22.0 + k * pitch
        prof = [(fx + 2.0, zc - 8.5), (fx + 34.0, zc + 9.0), (fx + 36.0, zc + 6.5), (fx + 4.0, zc - 11.5)]
        a.solid('FSteelLight', [[(p[0], y, p[1]) for p in prof] for y in (y0 + 10.0, y1 - 10.0)])
        a.box('FSteelLight', fx + 1.0, fx + 3.5, y0 + 10.0, y1 - 10.0, zc - 15.0, zc - 9.0)   # drip lip
    # blade stiffeners (vertical T at the blade back) and front mullion caps every ~2 m
    span = y1 - y0
    m = max(1, int(round(span / 210.0)))
    for i in range(1, m):
        yy = y0 + span * i / m
        a.box('FSteel', fx + 36.0, fx + 42.0, yy - 3.0, yy + 3.0, z0 + 12.0, z1 - 12.0)
        a.box('FSteel', fx - 4.0, fx + 2.0, yy - 4.0, yy + 4.0, z0 + 12.0, z1 - 12.0)
        for bz in (z0 + 40.0, (z0 + z1) / 2.0, z1 - 40.0):                           # fixing bolts on the caps
            a.solid('FSteelLight', [[(fx - 4.0 - h, yy + 2.0 * math.cos(math.pi / 3 * j), bz + 2.0 * math.sin(math.pi / 3 * j))
                                      for j in range(6)] for h in (0.0, 1.5)])
    # bird screen behind the blades and an access walkway rail line inside the plenum
    a.box('Grille', PLENUM_X - 45.0, PLENUM_X - 43.0, y0 + 10.0, y1 - 10.0, z0 + 12.0, z1 - 12.0)
    for zz in (z0 + 12.0 + (z1 - z0 - 24.0) * f for f in (0.0, 0.5, 1.0)):
        a.box('FSteel', PLENUM_X - 49.0, PLENUM_X - 43.0, y0 + 10.0, y1 - 10.0, zz - 3.0, zz + 3.0)
    for i in range(1, m):
        yy = y0 + span * i / m
        a.box('FSteel', PLENUM_X - 49.0, PLENUM_X - 43.0, yy - 3.0, yy + 3.0, z0 + 12.0, z1 - 12.0)


def vents():
    P = stage('Vents')
    P.clear()

    def keep(x0, x1, y0, y1, z0, z1):
        return not (x0 >= 5085.0 and x1 <= 5236.0 and z0 >= 1770.0 and z1 <= 2430.0)
    kept, total = P.keep_parts('Induction_SideHallIntake', 'IntakeKept', keep)
    a = K.Asm('IntakeLouvres', (5200.0, 4300.0, 2000.0))
    for y0, y1 in VENT_BAYS:
        if y1 - y0 > 100.0:
            louvre_bank(a, y0, y1)
        else:
            a.box('FSteel', VENT_X - 6.0, VENT_X + 44.0, y0, y1, VENT_Z[0], VENT_Z[1])   # closers at the ends
    P.bake(a)
    # 2026-12-13 (Claude): the side-hall intake building had no collision, so players walked through its front and
    # fell through its sloped roof; it now collides as its own triangles (Collision/exterior_fit.py)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['BF_Vents_IntakeKept', 'BF_Vents_IntakeLouvres'], save=False)
    # that made two of the intake's sloped buttresses down in the lethal north courtyard channel into ledges (tops
    # z -494..-251, above Blue_SidePit's -600), so a small extra hazard box covers them; its top stays 1 m under the
    # courtyard edge (2026-12-13, Claude)
    eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    lab = 'Blue_SidePit_IntakeButtresses'
    hz = [x for x in eas.get_all_level_actors() if x.get_actor_label() == lab]
    hz = hz[0] if hz else eas.spawn_actor_from_class(ue.load_class(None, '/Script/BombingRun.BRHazardVolume'),
                                                      ue.Vector(4400.0, 3900.0, -400.0))
    hz.set_actor_label(lab)
    hz.set_folder_path('Gameplay/Hazards')
    hz.set_actor_location(ue.Vector(4400.0, 3900.0, -400.0), False, False)
    hz.set_editor_property('size', ue.Vector(200.0, 800.0, 500.0))      # x 4300..4500, y 3500..4300, z -650..-150
    for c in hz.get_components_by_class(ue.StaticMeshComponent):
        c.set_visibility(False)                                          # like the side pits (court_pass.py)
    REPORT['vents'] = (kept, total)


# ======================================================================================================
# 4. Recessed bays under the south balcony: switchgear line and a service transformer
# ======================================================================================================
# Court_ApronTall: pier fronts x 3450, recess back (dark panel) x 3575, plinth top z 165, lintel z 638.
REC_BACK = 3573.0
REC_FLOOR = 165.0


def cabinet(a, y0, y1, z0, z1, x0, lamp='GlowB'):
    """Free-standing switchgear section with a louvred door, handle, labels and a status lamp"""
    a.box('Ink', x0 + 4.0, REC_BACK, y0, y1, z0, z0 + 10.0)                          # plinth
    a.box('FSteel', x0, REC_BACK, y0, y1, z0 + 10.0, z1)                             # carcass
    a.box('FSteelLight', x0 - 3.0, x0, y0 + 6.0, y1 - 6.0, z0 + 18.0, z1 - 52.0)      # door
    a.box('FSteel', x0 - 3.0, x0, y0 + 6.0, y1 - 6.0, z1 - 46.0, z1 - 8.0)           # top instrument panel
    a.box('Ink', x0 - 3.6, x0 - 3.0, y0 + 14.0, y1 - 14.0, z1 - 40.0, z1 - 14.0)      # meter window
    for k in range(6):                                                               # vent slots, low and high
        for zb in (z0 + 34.0, z1 - 110.0):
            zz = zb + k * 7.0
            a.box('Ink', x0 - 3.4, x0 - 3.0, y0 + 20.0, y1 - 20.0, zz, zz + 3.0)
    hy = y1 - 18.0
    a.box('FSteel', x0 - 9.0, x0 - 3.0, hy - 2.0, hy + 2.0, (z0 + z1) / 2 - 25.0, (z0 + z1) / 2 + 25.0)   # handle
    a.box(lamp, x0 - 4.5, x0 - 3.0, y0 + 16.0, y0 + 26.0, z1 - 30.0, z1 - 24.0)       # status lamp
    a.box('Bone', x0 - 3.5, x0 - 3.0, y0 + 30.0, y0 + 60.0, z1 - 31.0, z1 - 23.0)      # label plate


def transformer(a, y0, y1, z0):
    """Oil-filled service transformer: tank, radiator fin banks, bushings and a busbar duct to the wall"""
    xf, xb = 3478.0, REC_BACK - 6.0
    yc = (y0 + y1) / 2
    a.box('Ink', xf + 10.0, xb, y0 + 20.0, y1 - 20.0, z0, z0 + 14.0)                  # skid
    a.box('FSteel', xf + 24.0, xb - 6.0, y0 + 30.0, y1 - 30.0, z0 + 14.0, z0 + 290.0)  # tank
    a.box('FSteelLight', xf + 20.0, xb - 2.0, y0 + 26.0, y1 - 26.0, z0 + 290.0, z0 + 300.0)   # cover flange
    a.box('FSteelLight', xf + 20.0, xb - 2.0, y0 + 26.0, y1 - 26.0, z0 + 14.0, z0 + 22.0)
    # radiator fins on the court face
    n = int((y1 - y0 - 120.0) / 9.0)
    for k in range(n):
        y = y0 + 60.0 + k * 9.0
        a.box('FSteel', xf, xf + 24.0, y, y + 2.2, z0 + 40.0, z0 + 260.0)
    for zz in (z0 + 34.0, z0 + 266.0):                                               # headers
        a.box('FSteelLight', xf - 2.0, xf + 24.0, y0 + 54.0, y1 - 54.0, zz - 5.0, zz + 5.0)
    # HV bushings: porcelain stacks on the cover
    for k in range(3):
        by = yc + (k - 1) * 70.0
        prof = [(z0 + 300.0, 9.0)]
        for s in range(5):
            zz = z0 + 306.0 + s * 12.0
            prof += [(zz, 9.0), (zz + 3.0, 15.0), (zz + 6.0, 15.0), (zz + 9.0, 9.0)]
        prof += [(z0 + 370.0, 7.0), (z0 + 384.0, 4.0)]
        a.lathe('Bone', xf + 60.0, by, prof, n=14)
        a.lathe('Brass', xf + 60.0, by, [(z0 + 384.0, 4.0), (z0 + 396.0, 4.0)], n=8)
        # flexible links into the busbar duct
        a.box('Brass', xf + 57.0, xf + 63.0, by - 3.0, by + 3.0, z0 + 396.0, z0 + 420.0)
    a.box('FSteel', xf + 30.0, REC_BACK, yc - 120.0, yc + 120.0, z0 + 420.0, z0 + 452.0)   # busbar trunking
    a.box('FSteelLight', xf + 26.0, xf + 30.0, yc - 122.0, yc + 122.0, z0 + 418.0, z0 + 454.0)
    # LV cable box on the side, conduit to the floor
    a.box('FSteel', xf + 30.0, xb - 6.0, y1 - 30.0, y1 + 10.0, z0 + 120.0, z0 + 230.0)
    a.lathe('Ink', xf + 60.0, y1 - 8.0, [(z0, 6.0), (z0 + 120.0, 6.0)], n=10)
    # rating plate and a blue status lamp
    a.box('GlowB', xf - 3.0, xf - 1.0, y0 + 36.0, y0 + 46.0, z0 + 276.0, z0 + 282.0)


def recess_services(a, y0, y1):
    """Cable tray and conduit runs at the head of a recess, ceiling light"""
    a.box('FSteel', REC_BACK - 46.0, REC_BACK, y0, y1, 600.0, 604.0)                 # tray bottom
    for xx in (REC_BACK - 46.0, REC_BACK - 2.0):
        a.box('FSteel', xx, xx + 2.0, y0, y1, 600.0, 614.0)                           # tray sides
    for k in range(4):                                                               # cables in the tray
        a.solid('Ink', [[(REC_BACK - 38.0 + k * 10.0 + 4.0 * math.cos(2 * math.pi * j / 8), y,
                          608.0 + 4.0 * math.sin(2 * math.pi * j / 8)) for j in range(8)] for y in (y0, y1)])
    nb = int((y1 - y0) / 150.0)
    for k in range(nb + 1):                                                          # tray hangers
        y = y0 + 20.0 + k * (y1 - y0 - 40.0) / max(1, nb)
        a.box('FSteel', REC_BACK - 48.0, REC_BACK, y - 2.0, y + 2.0, 598.0, 600.0)
        a.box('FSteel', REC_BACK - 48.0, REC_BACK - 46.0, y - 2.0, y + 2.0, 600.0, 636.0)
    # strip light under the lintel
    a.box('FSteel', 3470.0, 3486.0, y0 + 40.0, y1 - 40.0, 630.0, 638.0)
    a.box('Lamp', 3474.0, 3482.0, y0 + 44.0, y1 - 44.0, 628.5, 630.0)


def recesses():
    P = stage('Recesses')
    P.clear()
    a = K.Asm('BalconyBays', (3520.0, -1200.0, 400.0))
    # bay A (y -1965..-1435): switchgear line of three sections
    y0, y1 = -1955.0, -1445.0
    w = (y1 - y0) / 3.0
    for k in range(3):
        cabinet(a, y0 + k * w + 2.0, y0 + (k + 1) * w - 2.0, REC_FLOOR, 560.0, 3512.0,
                lamp='GlowB' if k != 1 else 'Lamp')
    recess_services(a, -1965.0, -1435.0)
    # bay B (y -1260..-477): transformer with a marshalling cabinet beside it
    transformer(a, -1250.0, -760.0, REC_FLOOR)
    cabinet(a, -735.0, -487.0, REC_FLOOR, 520.0, 3520.0)
    recess_services(a, -1260.0, -477.0)
    P.bake(a)
    # players walk into these, so they collide as their own triangles (Collision/exterior_fit.py, 2026-12-13)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        ['BF_Recesses_BalconyBays'], save=False)
    P.light('BayLightA', (3500.0, -1700.0, 590.0), 1400.0, 520.0, (190, 215, 255), shadows=False)
    P.light('BayLightB', (3500.0, -870.0, 590.0), 1400.0, 620.0, (190, 215, 255), shadows=False)
    REPORT['recesses'] = 2


# ======================================================================================================
# 5. Towers: better concrete and plate cladding, panel joints, steel corner angles
# ======================================================================================================
# Each tower is a plate-clad core between two battered concrete pilasters. Pilaster front profiles (x, z)
# and their pilaster y spans, from the pier meshes:
TOWERS = {
    'Induction_WestRelayPier': dict(
        front=[(3991.0, 1040.0), (4100.0, 2640.0), (4360.0, 3500.0), (4645.0, 4050.0), (4940.0, 4175.0)],
        back=[(4940.0, 4175.0), (5210.0, 3570.0)], z0=1040.0,
        pil=((-3227.0, -3022.0), (-2278.0, -2073.0)), core=(-3165.0, -2135.0, 1046.0, 3340.0)),
    'Induction_EastRelayPier': dict(
        front=[(3920.0, 0.0), (4100.0, 2310.0), (4360.0, 3170.0), (4645.0, 3720.0), (4940.0, 3845.0)],
        back=[(4940.0, 3845.0), (5210.0, 3240.0)], z0=760.0,
        pil=((2123.0, 2328.0), (3072.0, 3277.0)), core=(2185.0, 3215.0, 5.0, 3010.0)),
}
CONC_B = '/Game/Fab/Megascans/Surfaces/Concrete_Floor_ucenbgdg/Raw/ucenbgdg_tier_0/Textures/T_ucenbgdg_8K_B'
RUSTY = '/Game/Fab/Megascans/Surfaces/Rusty_Metal_Sheet_tdljebpl/Raw/tdljebpl_tier_0/Textures/T_tdljebpl_8k_'


def interp(pts, t, i_in, i_out):
    for p, q in zip(pts, pts[1:]):
        lo, hi = sorted((p[i_in], q[i_in]))
        if lo <= t <= hi and hi > lo:
            f = (t - p[i_in]) / (q[i_in] - p[i_in])
            return p[i_out] + f * (q[i_out] - p[i_out])
    return None


def side_joints(a, T, yf, so):
    """Panel joints on a pilaster side face at y = yf (outward normal so)"""
    front, back = T['front'], T['back']
    ztop = front[-1][1]
    y0, y1 = sorted((yf, yf + so * 0.6))
    z = T['z0'] + 160.0
    while z < ztop - 20.0:
        xf = interp(front, z, 1, 0)
        xb = 5210.0 if z <= back[-1][1] else interp(back, z, 1, 0)
        if xf is not None and xb is not None and xb - xf > 40.0:
            a.box('Ink', xf + 3.0, xb - 3.0, y0, y1, z - 1.5, z + 1.5)
        z += 160.0
    x = 4130.0
    while x < 5200.0:
        zt = interp(front, x, 0, 1) if x <= front[-1][0] else interp(back, x, 0, 1)
        if zt is not None and zt - T['z0'] > 60.0:
            a.box('Ink', x - 1.5, x + 1.5, y0, y1, T['z0'] + 2.0, zt - 3.0)
        x += 270.0


def front_joints(a, T, ya, yb):
    front = T['front']
    z = T['z0'] + 160.0
    while z < front[-1][1] - 20.0:
        xf = interp(front, z, 1, 0)
        a.box('Ink', xf - 0.6, xf + 1.0, ya + 3.0, yb - 3.0, z - 1.5, z + 1.5)
        z += 160.0


def corner_angle(a, T, ye, so):
    """Steel angle along the front edge of a pilaster at y = ye (so = outward y direction of that side)"""
    pts = T['front']
    rings = []
    for (x, z) in pts:
        rings.append([(x - 1.5, ye + so * 1.5, z), (x + 7.0, ye + so * 1.5, z), (x + 7.0, ye - so * 0.2, z),
                      (x - 1.5 + 0.0, ye - so * 7.0, z)])
    for r0, r1 in zip(rings, rings[1:]):
        a.solid('FSteel', [r0, r1])
    # fixing cleats every ~1.6 m along the edge
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        for k in range(1, int(L / 160.0) + 1):
            f = k * 160.0 / L
            if f >= 1.0:
                break
            x, z = x0 + (x1 - x0) * f, z0 + (z1 - z0) * f
            a.box('FSteelLight', x - 2.5, x + 9.0, *sorted((ye + so * 2.5, ye - so * 9.0)), z - 5.0, z + 5.0)


def core_panels(a, T):
    """Joints on the exposed plate-clad core front (x 4085) above the receding pilasters"""
    cy0, cy1, cz0, cz1 = T['core']
    x = 4085.0
    z = cz0 + 120.0
    while z < cz1 - 10.0:
        a.box('Ink', x - 0.6, x, cy0 + 2.0, cy1 - 2.0, z - 1.2, z + 1.2)
        z += 120.0
    y = cy0 + 128.0
    while y < cy1 - 20.0:
        a.box('Ink', x - 0.6, x, y - 1.2, y + 1.2, cz0 + 2.0, cz1 - 2.0)
        y += 128.0
    # coping cap on the core top edge
    a.box('FSteel', x - 6.0, x + 30.0, cy0 - 4.0, cy1 + 4.0, cz1 - 2.0, cz1 + 8.0)
    a.box('FSteelLight', x - 7.0, x - 6.0, cy0 - 4.0, cy1 + 4.0, cz1 - 6.0, cz1 + 8.0)


def towers():
    P = stage('Towers')
    P.clear()
    skin = K.make_mi(ASSETS, 'MI_TowerSkin', '/Game/BombingRun/Materials/Foundry/M_BRFoundry',
                     scalars={'WallTile': 260.0, 'FloorTile': 260.0, 'WearAmount': 0.0},
                     vectors={'WallTint': (0.40, 0.43, 0.48), 'FloorTint': (0.40, 0.43, 0.48)},
                     textures={'WallColor': CONC_B, 'WallNormal': RUSTY + 'N', 'WallRough': RUSTY + 'ORM',
                               'FloorColor': CONC_B, 'FloorNormal': RUSTY + 'N', 'FloorRough': RUSTY + 'ORM'})
    cast = ue.load_asset('/Game/BombingRun/Induction/Facade/MI_FacadeCast')
    for label, T in TOWERS.items():
        act = P.find(label)
        c = act.get_component_by_class(ue.StaticMeshComponent)
        c.modify()
        names = [str(n) for n in c.get_material_slot_names()]
        c.set_material(names.index('Rib'), skin)
        c.set_material(names.index('Stone'), cast)
        a = K.Asm('TowerDetail_' + label.split('_')[1], (4600.0, sum(T['core'][:2]) / 2.0, 2000.0))
        for (ya, yb) in T['pil']:
            for ye, so in ((ya, -1.0), (yb, 1.0)):
                side_joints(a, T, ye, so)
                corner_angle(a, T, ye, so)
            front_joints(a, T, ya, yb)
        core_panels(a, T)
        P.bake(a)
    # 2026-12-13 (Claude): the old blockout only collides up to z 3000..3400, so the pointed pilaster crowns and the
    # receiver masts on top had none. The pier meshes now collide as their own triangles (Collision/exterior_fit.py);
    # the masts are a shared marketplace mesh that is already complex-as-simple, so only their actors change.
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(__file__), 'Collision', 'exterior_fit.py'))['solidify'](
        list(TOWERS), save=False)
    for label in ('Induction_WestReceiver', 'Induction_EastReceiver'):
        act = P.find(label)
        act.modify()
        act.set_actor_enable_collision(True)
        act.static_mesh_component.set_collision_profile_name('BlockAll')
    REPORT['towers'] = len(TOWERS)


# ======================================================================================================
# 6. Floors: carry the gate-ramp deck vocabulary onto the blue base's routes and platforms
# ======================================================================================================
# Overlays sit 1..1.5 cm proud of the walkable collision tops; nothing here collides.


def route_deck(a, x0, x1, y0, y1, z, along, panel=240.0, trench_w=0.0, light=True, mat='Walk'):
    """Tread panels on a dark bed with steel borders, an optional grated centre trench and team-blue edge lights.
    along = 'x' or 'y': the direction of travel (panel joints run across it)"""
    a.box('Ink', x0, x1, y0, y1, z - 6.0, z + 1.0)
    b = 18.0                                                     # border width
    if along == 'y':
        ia, ib = x0 + b, x1 - b                                  # across
        la, lb = y0, y1                                          # along
    else:
        ia, ib = y0 + b, y1 - b
        la, lb = x0, x1
    mid = (ia + ib) / 2.0
    lanes = [(ia, ib)] if not trench_w else [(ia, mid - trench_w / 2 - 10.0), (mid + trench_w / 2 + 10.0, ib)]
    t = la
    while t < lb - 1.0:
        u = min(t + panel, lb)
        for (c0, c1) in lanes:
            g0, g1 = t + (2.0 if t > la else 0.0), u - (2.0 if u < lb else 0.0)
            if along == 'y':
                a.box(mat, c0, c1, g0, g1, z - 3.0, z + 1.5)
            else:
                a.box(mat, g0, g1, c0, c1, z - 3.0, z + 1.5)
        t = u

    def strip(m, c0, c1, z0, z1):
        if along == 'y':
            a.box(m, c0, c1, la, lb, z0, z1)
        else:
            a.box(m, la, lb, c0, c1, z0, z1)
    strip('Trim', ia - b, ia - b + 10.0, z - 3.0, z + 1.9)          # steel edge nosings
    strip('Trim', ib + b - 10.0, ib + b, z - 3.0, z + 1.9)
    if light:
        strip('GlowB', ia - b + 11.0, ia - 3.0, z - 2.0, z + 1.2)
        strip('GlowB', ib + 3.0, ib + b - 11.0, z - 2.0, z + 1.2)
    else:
        strip('Trim', ia - b + 10.0, ia, z - 3.0, z + 1.6)
        strip('Trim', ib, ib + b - 10.0, z - 3.0, z + 1.6)
    if trench_w:
        strip('Trim', mid - trench_w / 2 - 10.0, mid - trench_w / 2, z - 3.0, z + 1.9)
        strip('Trim', mid + trench_w / 2, mid + trench_w / 2 + 10.0, z - 3.0, z + 1.9)
        strip('Ink', mid - trench_w / 2, mid + trench_w / 2, z - 5.0, z + 0.6)
        # bar grating: bearing bars across the trench every 6 cm on a dark sump (the grille texture tiles
        # into a checkerboard at this scale)
        t = la + 3.0
        while t < lb - 3.0:
            if along == 'y':
                a.box('FSteel', mid - trench_w / 2 + 2.0, mid + trench_w / 2 - 2.0, t, t + 1.6, z - 3.0, z + 1.0)
            else:
                a.box('FSteel', t, t + 1.6, mid - trench_w / 2 + 2.0, mid + trench_w / 2 - 2.0, z - 3.0, z + 1.0)
            t += 6.0
        for c in (mid - trench_w / 4, mid + trench_w / 4):
            strip('FSteel', c - 0.8, c + 0.8, z - 3.0, z + 0.9)


def platform_deck(a, x0, x1, y0, y1, z, front_x=None, panel=200.0, mat='Tread', glow_edges=()):
    """Service platform: square tread-plate panels in a steel grid, a nosing on the open edge"""
    a.box('Ink', x0, x1, y0, y1, z - 6.0, z + 1.0)
    x = x0
    while x < x1 - 1.0:
        xe = min(x + panel, x1)
        y = y0
        while y < y1 - 1.0:
            ye = min(y + panel, y1)
            a.box(mat, x + 2.5, xe - 2.5, y + 2.5, ye - 2.5, z - 3.0, z + 1.5)
            y = ye
        x = xe
    if front_x is not None:
        a.box('Trim', front_x, front_x + 16.0, y0, y1, z - 3.0, z + 2.0)
    for edge in glow_edges:                       # team-blue light line set into an open edge
        if edge == 'x0':
            a.box('GlowB', x0 + 18.0, x0 + 24.0, y0 + 10.0, y1 - 10.0, z - 2.0, z + 1.7)
        elif edge == 'y0':
            a.box('GlowB', x0 + 10.0, x1 - 10.0, y0 + 6.0, y0 + 12.0, z - 2.0, z + 1.7)
        elif edge == 'y1':
            a.box('GlowB', x0 + 10.0, x1 - 10.0, y1 - 12.0, y1 - 6.0, z - 2.0, z + 1.7)


def floors():
    P = stage('Floors')
    P.clear()
    a = K.Asm('BlueRouteDecks', (4000.0, 0.0, 1500.0))
    # gantry deck: the main elevated route between the towers
    route_deck(a, 4445.0, 5030.0, -2095.0, 2095.0, 2801.0, 'y', panel=250.0, trench_w=70.0)
    # vault roof walkway from the south ramp to the south tower door
    route_deck(a, 2600.0, 3985.0, -3090.0, -2112.0, 901.0, 'x', panel=240.0, trench_w=0.0)
    # balcony in front of the gate wall: tread panels in a grid, steel nosing and a light line on the drop edge
    platform_deck(a, 3476.0, 5190.0, -2090.0, -500.0, 901.5, front_x=3476.0, panel=240.0, mat='Walk',
                  glow_edges=('x0',))
    # cooling terrace beside the south tower (walkable floor z 400, clear of the fins and exchangers)
    platform_deck(a, 5300.0, 8790.0, -5480.0, -3655.0, 401.5, panel=240.0, mat='Walk', glow_edges=('y0',))
    # side-hall gallery beside the north tower: a route, so it gets the full deck with edge lights
    route_deck(a, 4600.0, 7440.0, 3522.0, 4478.0, 401.5, 'x', panel=240.0)
    # landing where the north catwalk meets the gallery, out to the flank wall
    platform_deck(a, 4600.0, 5290.0, 4478.0, 5495.0, 401.5, panel=240.0, mat='Walk')
    P.bake(a)
    REPORT['floors'] = 6


# ======================================================================================================
# 7. Interior floors: the base's greybox rooms take the deck tile on their floors
# ======================================================================================================
TILE = '/Game/SciFi_Cliff/Textures/Tiled_floor/T_tiled_floor_'


def interior():
    """Level-only material overrides on the visible interior blocks: the same concrete walls, with the
    SciFi_Cliff deck tile on every upward face. Metal catwalk decks keep their tread plate."""
    P = stage('Interior')
    floor_tex = {'FloorColor': TILE + 'D', 'FloorNormal': TILE + 'N', 'FloorRough': TILE + 'AORM'}
    swap = {}
    for src in ('MI_CourseConcrete', 'MI_GraphiteConcrete'):
        swap[src] = K.make_mi(ASSETS, 'MI_Interior' + src[3:], '/Game/BombingRun/Induction/Surfaces/' + src,
                              scalars={'FloorTile': 240.0}, vectors={'FloorTint': (0.34, 0.36, 0.40)},
                              textures=floor_tex)
        swap['MI_Interior' + src[3:]] = swap[src]     # reruns find the blocks already swapped
    n = 0
    for act in ue.EditorLevelLibrary.get_all_level_actors():
        if not act.get_actor_label().startswith('Block'):
            continue
        c = act.get_component_by_class(ue.StaticMeshComponent)
        if not c or not c.static_mesh or not c.is_visible():
            continue
        o, e, r = ue.SystemLibrary.get_component_bounds(c)
        if o.x - e.x < 5150.0 or o.x + e.x > 12700.0 or abs(o.y) > 5600.0:
            continue
        m = c.get_material(0)
        key = m.get_name() if m else None
        if key in swap:
            c.modify()
            c.set_material(0, swap[key])
            n += 1
    REPORT['interior'] = n


# ======================================================================================================
STAGE_FNS = {'banners': banners, 'bridge': bridge, 'vents': vents, 'recesses': recesses, 'towers': towers, 'floors': floors, 'interior': interior}


def build(stages):
    K.load_mats(shared_mats())
    for s in stages:
        STAGE_FNS[s]()
    K.les.save_current_level()
    return REPORT


build(globals().get('STAGES', list(STAGE_FNS)))
