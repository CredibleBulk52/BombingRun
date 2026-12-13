"""Fidelity pass for the L4-A Transformer Hall: materials, mesh helpers and the detailed assemblies.

Imported by transformer_hall.py (stage 'build'). Nothing here changes the hall's composition: it adds the energy
aperture on the core wall, detailed transformer parts, overhead connections, displays, status lights and props.

Animated materials (all GPU-only, no Blueprint tick):
  M_TH_Plasma   swirling plasma, opaque or additive veil (world position relative to the actor)
  M_TH_Rotor    slow rotation by world-position offset about the actor's origin (rings, cooling fans)
  M_TH_Screen   diagnostic display: waveform, bar graph, header text blocks, scanlines (mesh UV 0..1)
  M_TH_Signal   status lamps (steady or blinking) and brief random arc flashes
"""
import math

import unreal as ue

MAT_DIR = '/Game/BombingRun/Induction/TransformerHall/Materials'
MEL = ue.MaterialEditingLibrary
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
S2 = '/Game/BombingRun/Induction/Surfaces2/'


# ---- vector maths on tuples -----------------------------------------------------------------------------
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def basis(axis):
    d = norm(axis)
    ref = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    u = norm(cross(d, ref))
    v = cross(d, u)
    return d, u, v


AX = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}


# ---- raw triangle emission into a ProfileAssembly ----------------------------------------------------------
def tri(a, mat, pts, nrm, uvs=None, want=None):
    """One triangle. Orientation is fixed so that its front faces 'want' (default: the mean vertex normal)."""
    want = want or norm(add(add(nrm[0], nrm[1]), nrm[2]))
    g = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
    if dot(g, g) < 1e-10:
        return
    # ProfileAssembly.face stores (a, c, b) for triangles whose (b-a)x(c-a) points along the normal
    order = (0, 1, 2) if dot(g, want) > 0 else (0, 2, 1)
    verts, norms, uvl, tris = a.parts[mat]
    s = len(verts)
    o = a.origin
    for i in order:
        p = pts[i]
        verts.append(ue.Vector(p[0] - o[0], p[1] - o[1], p[2] - o[2]))
        norms.append(ue.Vector(*nrm[i]))
        if uvs:
            uvl.append(ue.Vector2D(*uvs[i]))
        else:
            n = nrm[i]
            u, v = (p[1], p[2]) if abs(n[0]) > .7 else ((p[0], p[2]) if abs(n[1]) > .7 else (p[0], p[1]))
            uvl.append(ue.Vector2D(u / 200., v / 200.))
    tris.append(ue.IntVector(s, s + 2, s + 1))


def quad(a, mat, p, n=None, uvs=None):
    """Planar quad p0..p3 (any winding), facing n (default: its own geometric normal)."""
    if n is None:
        n = norm(cross(sub(p[1], p[0]), sub(p[2], p[0])))
    uv = uvs or [(0, 0), (1, 0), (1, 1), (0, 1)]
    tri(a, mat, [p[0], p[1], p[2]], [n] * 3, [uv[0], uv[1], uv[2]] if uvs else None, n)
    tri(a, mat, [p[0], p[2], p[3]], [n] * 3, [uv[0], uv[2], uv[3]] if uvs else None, n)


def screen(a, mat, c, right, up, w, h, out):
    """A display face with 0..1 UVs: centre c, unit right and up vectors in its plane, facing 'out'."""
    r, u = mul(right, w / 2), mul(up, h / 2)
    p = [add(sub(c, r), mul(u, -1)), add(add(c, r), mul(u, -1)), add(add(c, r), u), add(sub(c, r), u)]
    quad(a, mat, p, out, [(0, 0), (1, 0), (1, 1), (0, 1)])


def lathe(a, mat, c, axis, prof, n=24, deg0=0, deg1=360, smooth=True):
    """Surface of revolution. prof: list of (h, r) along the axis, ordered so the outside lies to the left of travel
    (start at the axis at the bottom, go out, up the side, back in at the top)."""
    d, u, v = basis(AX[axis] if isinstance(axis, str) else axis)
    full = abs(deg1 - deg0) >= 360
    steps = n if full else max(1, int(n * abs(deg1 - deg0) / 360))
    angs = [math.radians(deg0 + (deg1 - deg0) * k / steps) for k in range(steps + 1)]

    def P(h, r, t):
        return add(add(c, mul(d, h)), add(mul(u, r * math.cos(t)), mul(v, r * math.sin(t))))

    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        dh, dr = h1 - h0, r1 - r0
        L = math.hypot(dh, dr)
        if L < 1e-6:
            continue
        nh, nr = -dr / L, dh / L      # outward normal in the (h, r) plane
        for t0, t1 in zip(angs, angs[1:]):
            def N(t):
                tt = t if smooth else (t0 + t1) / 2
                return norm(add(mul(d, nh), mul(add(mul(u, math.cos(tt)), mul(v, math.sin(tt))), nr)))
            q = [P(h0, r0, t0), P(h0, r0, t1), P(h1, r1, t1), P(h1, r1, t0)]
            nn = [N(t0), N(t1), N(t1), N(t0)]
            uv = [(t0 * max(r0, 1) / 200, h0 / 200), (t1 * max(r0, 1) / 200, h0 / 200),
                  (t1 * max(r1, 1) / 200, h1 / 200), (t0 * max(r1, 1) / 200, h1 / 200)]
            if r0 > 1e-6:
                tri(a, mat, [q[0], q[1], q[2]], [nn[0], nn[1], nn[2]], [uv[0], uv[1], uv[2]])
            if r1 > 1e-6:
                tri(a, mat, [q[0], q[2], q[3]], [nn[0], nn[2], nn[3]], [uv[0], uv[2], uv[3]])


def tube(a, mat, p0, p1, r, n=10, caps=True):
    """Cylinder between two arbitrary points."""
    axis = sub(p1, p0)
    L = math.sqrt(dot(axis, axis))
    if L < 1e-3:
        return
    prof = [(0, 0), (0, r), (L, r), (L, 0)] if caps else [(0, r), (L, r)]
    lathe(a, mat, p0, axis, prof, n)


def polyline_tube(a, mat, pts, r, n=10):
    for p, q in zip(pts, pts[1:]):
        tube(a, mat, p, q, r, n, caps=True)
    for p in pts[1:-1]:
        lathe(a, mat, p, (0, 0, 1), [(-r, 0), (-r, r * 1.02), (r, r * 1.02), (r, 0)], n)   # joint collar


def bolt_ring(a, mat, c, axis, radius, count, br=2.2, length=2.5, n=6, phase=0.0):
    d, u, v = basis(AX[axis] if isinstance(axis, str) else axis)
    for k in range(count):
        t = 2 * math.pi * (k + phase) / count
        p = add(c, add(mul(u, radius * math.cos(t)), mul(v, radius * math.sin(t))))
        lathe(a, mat, p, d, [(0, 0), (0, br), (length, br), (length, 0)], n)


def bolt_row(a, mat, p0, p1, count, axis, br=2.0, length=2.0, n=6):
    for k in range(count):
        p = add(p0, mul(sub(p1, p0), (k + .5) / count))
        lathe(a, mat, p, axis, [(0, 0), (0, br), (length, br), (length, 0)], n)


# ---- materials ------------------------------------------------------------------------------------------------
def _expr(m, cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)


def _scalar(m, name, val, x, y):
    e = _expr(m, ue.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', val)
    return e


def _vector(m, name, rgba, x, y):
    e = _expr(m, ue.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', ue.LinearColor(*rgba))
    return e


def _custom(m, code, inputs, out_type, x, y):
    e = _expr(m, ue.MaterialExpressionCustom, x, y)
    e.set_editor_property('code', code)
    e.set_editor_property('output_type', out_type)
    ins = []
    for n in inputs:
        ci = ue.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    e.set_editor_property('inputs', ins)
    return e


def _wire(src, dst, pin):
    assert MEL.connect_material_expressions(src, '', dst, pin), pin


def _local_pos(m, x, y):
    """Position relative to the actor's pivot. (ObjectPositionWS is the bounds centre, which is not the pivot for an
    asymmetric mesh such as the aperture with its pedestal: that made the plasma and rings turn off-centre.)
    The hall actors are never rotated or scaled, so local axes equal world axes."""
    wp = _expr(m, ue.MaterialExpressionWorldPosition, x, y)
    t = _expr(m, ue.MaterialExpressionTransformPosition, x + 200, y)
    t.set_editor_property('transform_source_type', ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    t.set_editor_property('transform_type', ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    _wire(wp, t, '')
    return t


PLASMA_HLSL = r"""
float2 d = P.yz / max(Radius, 1.0);
float r = length(d);
float ang = atan2(d.y, d.x);
float t = T * Speed;
float sw = ang + Twist * (1.0 - r) * (1.0 - r) + t;
float2 p = float2(cos(sw), sin(sw)) * r * Scale + Seed + float2(t * 0.11, -t * 0.07);
float acc = 0.0; float amp = 0.55;
for (int i = 0; i < 5; i++) {
    float2 ip = floor(p); float2 fp = frac(p); float2 w = fp * fp * (3.0 - 2.0 * fp);
    float a00 = frac(sin(dot(ip, float2(127.1, 311.7))) * 43758.5453);
    float a10 = frac(sin(dot(ip + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
    float a01 = frac(sin(dot(ip + float2(0, 1), float2(127.1, 311.7))) * 43758.5453);
    float a11 = frac(sin(dot(ip + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
    acc += amp * lerp(lerp(a00, a10, w.x), lerp(a01, a11, w.x), w.y);
    p = float2(p.x * 1.7 - p.y * 1.1, p.x * 1.1 + p.y * 1.7) + 3.1;
    amp *= 0.5;
}
float fil = pow(saturate(1.0 - abs(acc - 0.5) * 5.0), 3.0);
float core = exp(-r * r * 7.0);
float edge = saturate((1.0 - r) * 7.0);
float heat = saturate(acc * 0.9 + core * 0.7 + fil * 0.5);
float3 col = lerp(ColA.rgb, ColB.rgb, smoothstep(0.3, 0.8, heat));
col = lerp(col, ColC.rgb, saturate(core * 0.6 + fil * 0.45));
float pulse = 0.88 + 0.12 * sin(T * 1.1 + r * 6.0);
float wgt = lerp(0.25 + heat, fil * 1.6 + core * 0.4, FilOnly);
return col * Gain * edge * wgt * pulse;
"""

ROTOR_HLSL = r"""
float a = T * Speed;
float3 k = normalize(Axis.xyz);
float c = cos(a); float s = sin(a);
float3 q = P * c + cross(k, P) * s + k * dot(k, P) * (1.0 - c);
return q - P;
"""

SCREEN_HLSL = r"""
float t = T + Seed * 7.13;
float2 uv = UV;
float g = 0.0;
float2 gr = abs(frac(uv * float2(12.0, 7.0)) - 0.5);
g += 0.10 * step(0.47, max(gr.x, gr.y));
float wy = 0.66 + 0.10 * sin(uv.x * 17.0 + t * 1.9) * sin(uv.x * 5.3 - t * 0.6 + Seed);
g += smoothstep(0.016, 0.0, abs(uv.y - wy)) * step(0.46, uv.y) * step(uv.y, 0.86);
float bi = floor(uv.x * 9.0);
float bh = 0.06 + 0.30 * frac(sin(bi * 91.7 + floor(t * 1.5 + bi * 0.37) * 13.1 + Seed) * 4375.5);
g += 0.65 * step(uv.y, 0.07 + bh) * step(0.07, uv.y) * step(frac(uv.x * 9.0), 0.68) * step(uv.y, 0.42);
float hb = step(0.89, uv.y) * step(uv.y, 0.95) * step(0.45, frac(sin(floor(uv.x * 26.0) * 12.9 + Seed) * 437.5));
g += 0.55 * hb;
float cur = step(0.89, uv.y) * step(uv.y, 0.95) * step(abs(uv.x - 0.92), 0.02) * step(0.5, frac(t * 0.8));
g += cur;
float sl = 0.86 + 0.14 * sin(uv.y * 320.0 + t * 9.0);
float bd = step(min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)), 0.018);
return (Col.rgb * 0.035 + Col.rgb * (g * sl + bd * 0.5)) * Gain;
"""

SIGNAL_HLSL = r"""
float ph = frac(sin(dot(floor(WP / Cell), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float blink = step(frac(T * Rate + ph), Duty);
float slot = floor(T * Rate * 3.0 + ph * 17.0);
float flash = step(0.9, frac(sin(slot * 91.345 + ph * 13.0) * 4375.5453));
float on = lerp(lerp(1.0, blink, step(0.001, Rate)), flash, Mode);
return Col.rgb * Gain * (Floor + (1.0 - Floor) * on);
"""


def _material(name, rebuild):
    path = MAT_DIR + '/' + name
    if db.does_asset_exist(path):
        m = ue.load_asset(path)
        if not rebuild:
            return m, False
        MEL.delete_all_material_expressions(m)
        return m, True
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, MAT_DIR, ue.Material, ue.MaterialFactoryNew())
    return m, True


def _finish(m):
    MEL.recompile_material(m)
    db.save_loaded_asset(m)
    return m


def mat_plasma(rebuild, additive):
    m, fresh = _material('M_TH_PlasmaVeil' if additive else 'M_TH_Plasma', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    if additive:
        m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE)
        m.set_editor_property('two_sided', True)
    names = ['P', 'T', 'Radius', 'Speed', 'Twist', 'Scale', 'Seed', 'Gain', 'FilOnly', 'ColA', 'ColB', 'ColC']
    c = _custom(m, PLASMA_HLSL, names, ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    _wire(_local_pos(m, -700, -300), c, 'P')
    _wire(_expr(m, ue.MaterialExpressionTime, -500, -150), c, 'T')
    defaults = dict(Radius=300., Speed=.3, Twist=4., Scale=3., Seed=0., Gain=5., FilOnly=1. if additive else 0.)
    for i, (k, v) in enumerate(defaults.items()):
        _wire(_scalar(m, k, v, -500, -50 + 60 * i), c, k)
    for i, (k, v) in enumerate(dict(ColA=(.35, .05, .01, 1), ColB=(1., .38, .07, 1), ColC=(1.4, 1.05, .6, 1)).items()):
        _wire(_vector(m, k, v, -500, 400 + 120 * i), c, k)
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    return _finish(m)


def mat_rotor(rebuild):
    m, fresh = _material('M_TH_Rotor', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_DEFAULT_LIT)
    c = _custom(m, ROTOR_HLSL, ['P', 'T', 'Speed', 'Axis'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 300)
    _wire(_local_pos(m, -700, 300), c, 'P')
    _wire(_expr(m, ue.MaterialExpressionTime, -500, 420), c, 'T')
    _wire(_scalar(m, 'Speed', .3, -500, 480), c, 'Speed')
    _wire(_vector(m, 'Axis', (1, 0, 0, 0), -500, 540), c, 'Axis')
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    MEL.connect_material_property(_vector(m, 'BaseColor', (.3, .3, .32, 1), -300, -300), '', ue.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(_scalar(m, 'Metallic', 1., -300, -180), '', ue.MaterialProperty.MP_METALLIC)
    MEL.connect_material_property(_scalar(m, 'Roughness', .35, -300, -120), '', ue.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(_vector(m, 'Emissive', (0, 0, 0, 1), -300, -60), '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    return _finish(m)


def mat_screen(rebuild):
    m, fresh = _material('M_TH_Screen', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    c = _custom(m, SCREEN_HLSL, ['UV', 'T', 'Seed', 'Gain', 'Col'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    _wire(_expr(m, ue.MaterialExpressionTextureCoordinate, -500, -100), c, 'UV')
    _wire(_expr(m, ue.MaterialExpressionTime, -500, 0), c, 'T')
    _wire(_scalar(m, 'Seed', 0., -500, 60), c, 'Seed')
    _wire(_scalar(m, 'Gain', 2.5, -500, 120), c, 'Gain')
    _wire(_vector(m, 'Col', (.25, .8, 1., 1), -500, 180), c, 'Col')
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    return _finish(m)


def mat_signal(rebuild, additive=False):
    m, fresh = _material('M_TH_SignalAdd' if additive else 'M_TH_Signal', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    if additive:
        m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE)
    c = _custom(m, SIGNAL_HLSL, ['WP', 'T', 'Rate', 'Duty', 'Mode', 'Floor', 'Gain', 'Cell', 'Col'],
                ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    _wire(_expr(m, ue.MaterialExpressionWorldPosition, -500, -100), c, 'WP')
    _wire(_expr(m, ue.MaterialExpressionTime, -500, 0), c, 'T')
    for i, (k, v) in enumerate(dict(Rate=0., Duty=.5, Mode=0., Floor=.12, Gain=4., Cell=6.).items()):
        _wire(_scalar(m, k, v, -500, 60 + 60 * i), c, k)
    _wire(_vector(m, 'Col', (.2, 1., .3, 1), -500, 400), c, 'Col')
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    return _finish(m)


def _mi(name, parent, scalars=None, vectors=None):
    path = MAT_DIR + '/' + name
    if db.does_asset_exist(path):
        mi = ue.load_asset(path)
    else:
        mi = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, MAT_DIR, ue.MaterialInstanceConstant,
                                                                 ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', parent)
    for k, v in (scalars or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, ue.LinearColor(*v))
    MEL.update_material_instance(mi)
    db.save_loaded_asset(mi)
    return mi


def _surface(name, base, tint, **scalars):
    """Instance of the Induction world-aligned surface (same detail normal and joint logic as the hall)."""
    return _mi(name, ue.load_asset(S2 + base), scalars, {'WallTint': tint, 'FloorTint': tint})


def materials(rebuild=False):
    """Create (once) and return the fidelity-pass material set keyed by slot name."""
    plasma, veil = mat_plasma(rebuild, False), mat_plasma(rebuild, True)
    rotor, scr, sig, sig_add = mat_rotor(rebuild), mat_screen(rebuild), mat_signal(rebuild), mat_signal(rebuild, True)
    out = {}
    # surfaces: each reads as its own material through colour, roughness and metalness, not through noise
    out['Porcelain'] = _surface('MI_TH_Porcelain', 'MI_S2_Bone', (.17, .075, .04, 1), RoughMul=.05, RoughAdd=.07,
                                DetailStrength=.0, MacroAmount=.0, NormalStrength=.15)
    out['Copper'] = _surface('MI_TH_Copper', 'MI_S2_SteelLight', (.80, .42, .26, 1), MetalMul=1., RoughMul=.3,
                             RoughAdd=.18, NormalStrength=.4)
    out['CopperDark'] = _surface('MI_TH_CopperDark', 'MI_S2_SteelLight', (.46, .22, .12, 1), MetalMul=1., RoughMul=.4,
                                 RoughAdd=.3, NormalStrength=.5)
    out['Alu'] = _surface('MI_TH_Alu', 'MI_S2_SteelLight', (.62, .63, .65, 1), MetalMul=1., RoughMul=.35, RoughAdd=.22)
    out['Paint'] = _surface('MI_TH_TankPaint', 'MI_S2_Structural', (.19, .22, .23, 1), RoughMul=.25, RoughAdd=.26,
                            DetailStrength=.0, MacroAmount=.02, NormalStrength=.35)
    out['PaintLight'] = _surface('MI_TH_PaintLight', 'MI_S2_Structural', (.36, .38, .38, 1), RoughMul=.25, RoughAdd=.3,
                                 DetailStrength=.0, MacroAmount=.02, NormalStrength=.35)
    out['Yellow'] = _surface('MI_TH_SafetyYellow', 'MI_S2_Structural', (.62, .42, .04, 1), RoughMul=.25, RoughAdd=.32,
                             DetailStrength=.03)
    out['Rubber'] = _surface('MI_TH_Rubber', 'MI_S2_Structural', (.025, .025, .027, 1), RoughMul=.2, RoughAdd=.65,
                             NormalStrength=.2)
    out['Dial'] = _surface('MI_TH_DialFace', 'MI_S2_Bone', (.78, .78, .74, 1), RoughMul=.1, RoughAdd=.35,
                           DetailStrength=.0, NormalStrength=.0)
    out['Gel'] = _surface('MI_TH_SilicaGel', 'MI_S2_Bone', (.75, .30, .04, 1), RoughMul=.2, RoughAdd=.45)
    # painted steel with a real surface: the mechanic kit's painted-metal master (orange-peel normal, roughness
    # breakup, faint edge dust) recoloured to the hall's palette; replaces the flat-colour paints above
    kp = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_08')
    kit = dict(DUST_INTENSITY=.12, DIRT_INTENSITY=.25, NORMAL_UV=8., ROU_UV=4., COLOR_VAR_UV=2., PATTERN_NORMAL_INTENSITY=0., SECOND_COLOR_INTENSITY=.7, ROU_MIN=.28)   # mesh UV 1 = 2 m
    out['Paint'] = _mi('MI_TH_KitPaintTank', kp, kit, dict(BASE_COLOR=(.07, .085, .09, 1), SECOND_COLOR=(.085, .1, .105, 1)))
    out['PaintLight'] = _mi('MI_TH_KitPaintLight', kp, kit, dict(BASE_COLOR=(.30, .32, .32, 1), SECOND_COLOR=(.34, .36, .36, 1)))
    out['PaintDark'] = _mi('MI_TH_KitPaintDark', kp, kit, dict(BASE_COLOR=(.03, .033, .036, 1), SECOND_COLOR=(.045, .047, .05, 1)))
    out['Hazard'] = ue.load_asset('/Game/BombingRun/Materials/Foundry/M_BRHazardStripe')
    out['Glass'] = ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Glass')
    # plasma layers: opaque core, two additive veils turning at different rates
    out['PlasmaCore'] = _mi('MI_TH_PlasmaCore', plasma, dict(Radius=300., Speed=.22, Twist=5., Scale=2.6, Seed=1.7, Gain=1.7),
                            dict(ColA=(.30, .04, .008, 1), ColB=(1., .34, .05, 1), ColC=(1.25, .72, .3, 1)))
    out['PlasmaVeilA'] = _mi('MI_TH_PlasmaVeilA', veil, dict(Radius=296., Speed=.5, Twist=8., Scale=3.6, Seed=9.2, Gain=.7), dict(ColB=(1., .42, .08, 1), ColC=(1.2, .8, .4, 1)))
    out['PlasmaVeilB'] = _mi('MI_TH_PlasmaVeilB', veil, dict(Radius=292., Speed=-.31, Twist=-6., Scale=4.4, Seed=23.,
                                                              Gain=.5), dict(ColB=(1., .5, .1, 1), ColC=(1.2, .9, .5, 1)))
    # rotors: containment rings (x axis), cooling fans (y and z axes)
    # containment rings: slow, heavy machinery (2026-12-13: were .21 / -.14 with bright amber plates, read cartoony)
    out['RingA'] = _mi('MI_TH_RingA', rotor, dict(Speed=.06, Metallic=1., Roughness=.32), dict(Axis=(1, 0, 0, 0), BaseColor=(.30, .31, .33, 1)))
    out['RingACu'] = _mi('MI_TH_RingACu', rotor, dict(Speed=.06, Metallic=1., Roughness=.42), dict(Axis=(1, 0, 0, 0), BaseColor=(.42, .25, .17, 1)))
    out['RingAGlow'] = _mi('MI_TH_RingAGlow', rotor, dict(Speed=.06, Metallic=0., Roughness=.5),
                           dict(Axis=(1, 0, 0, 0), BaseColor=(.05, .02, .01, 1), Emissive=(.9, .42, .14, 1)))
    out['RingB'] = _mi('MI_TH_RingB', rotor, dict(Speed=-.035, Metallic=1., Roughness=.38), dict(Axis=(1, 0, 0, 0), BaseColor=(.14, .145, .155, 1)))
    out['RingBGlow'] = _mi('MI_TH_RingBGlow', rotor, dict(Speed=-.035, Metallic=0., Roughness=.5),
                           dict(Axis=(1, 0, 0, 0), BaseColor=(.05, .02, .01, 1), Emissive=(.7, .3, .1, 1)))
    out['FanY'] = _mi('MI_TH_FanY', rotor, dict(Speed=7., Metallic=.6, Roughness=.45), dict(Axis=(0, 1, 0, 0), BaseColor=(.12, .13, .14, 1)))
    out['FanZ'] = _mi('MI_TH_FanZ', rotor, dict(Speed=-6., Metallic=.6, Roughness=.45), dict(Axis=(0, 0, 1, 0), BaseColor=(.12, .13, .14, 1)))
    # displays and signals
    out['ScreenCyan'] = _mi('MI_TH_ScreenCyan', scr, dict(Seed=1., Gain=2.2), dict(Col=(.22, .75, 1., 1)))
    out['ScreenAmber'] = _mi('MI_TH_ScreenAmber', scr, dict(Seed=4., Gain=2.2), dict(Col=(1., .55, .12, 1)))
    out['ScreenGreen'] = _mi('MI_TH_ScreenGreen', scr, dict(Seed=7., Gain=2.0), dict(Col=(.35, 1., .45, 1)))
    out['LampGreen'] = _mi('MI_TH_LampGreen', sig, dict(Rate=0., Gain=5.), dict(Col=(.15, 1., .3, 1)))
    out['LampAmber'] = _mi('MI_TH_LampAmber', sig, dict(Rate=.7, Duty=.5, Gain=6.), dict(Col=(1., .5, .08, 1)))
    out['LampRed'] = _mi('MI_TH_LampRed', sig, dict(Rate=.35, Duty=.15, Gain=7.), dict(Col=(1., .08, .04, 1)))
    out['LampBlue'] = _mi('MI_TH_LampBlue', sig, dict(Rate=1.4, Duty=.5, Gain=4.), dict(Col=(.2, .5, 1., 1)))
    out['Arc'] = _mi('MI_TH_Arc', sig_add, dict(Rate=2.2, Mode=1., Floor=0., Gain=8., Cell=120.), dict(Col=(.65, .8, 1., 1)))
    assert all(out.values()), [k for k, v in out.items() if not v]
    return out


# ---- solids in polar coordinates ------------------------------------------------------------------------------
def polar(c, axis, h, r, deg):
    d, u, v = basis(AX[axis] if isinstance(axis, str) else axis)
    t = math.radians(deg)
    return add(add(c, mul(d, h)), add(mul(u, r * math.cos(t)), mul(v, r * math.sin(t))))


def ring(a, mat, c, axis, h0, h1, ri, ro, deg0=0, deg1=360, n=48):
    """Annular solid (or an annular sector with end caps) about an axis through c; h along the axis."""
    lathe(a, mat, c, axis, [(h0, ri), (h0, ro), (h1, ro), (h1, ri), (h0, ri)], n, deg0, deg1)
    if abs(deg1 - deg0) < 360:
        d, u, v = basis(AX[axis] if isinstance(axis, str) else axis)
        for deg, s in ((deg0, -1), (deg1, 1)):
            t = math.radians(deg)
            tang = mul(add(mul(u, -math.sin(t)), mul(v, math.cos(t))), s * (1 if deg1 > deg0 else -1))
            quad(a, mat, [polar(c, axis, h0, ri, deg), polar(c, axis, h0, ro, deg), polar(c, axis, h1, ro, deg),
                          polar(c, axis, h1, ri, deg)], tang)


def disk(a, mat, c, axis, h, r, n=48):
    lathe(a, mat, c, axis, [(h, r), (h, 0)], n)


def obox(a, mat, c, ex, ey, ez):
    """Oriented box: centre c and three half-extent vectors."""
    for e1, e2, e3 in ((ex, ey, ez), (ey, ez, ex), (ez, ex, ey)):
        for s in (1, -1):
            f = add(c, mul(e3, s))
            n = norm(mul(e3, s))
            quad(a, mat, [add(f, add(mul(e1, -1), mul(e2, -1))), add(f, add(e1, mul(e2, -1))), add(f, add(e1, e2)),
                          add(f, add(mul(e1, -1), e2))], n)


def insulator(a, mat, base, axis, length, core, sheds, big, small, n=20):
    """Porcelain insulator: core cylinder with alternating big/small sheds (drip edges slope away from the top)."""
    prof = [(0, 0), (0, core * 1.3), (6, core * 1.3), (8, core)]
    pitch = (length - 16) / max(1, sheds)
    for i in range(sheds):
        h = 10 + i * pitch
        r = big if i % 2 == 0 else small
        prof += [(h, core), (h + 1.5, r), (h + 3.5, r), (h + 6.5, core + 1.5)]
    prof += [(length - 4, core), (length, core * 1.1), (length, 0)]
    lathe(a, mat, base, axis, prof, n)


def jagged(p0, p1, kinks, amp, seed):
    """A lightning-like polyline between two points."""
    import random
    rnd = random.Random(seed)
    d = sub(p1, p0)
    _, u, v = basis(d)
    pts = [p0]
    for k in range(1, kinks + 1):
        f = k / (kinks + 1)
        off = add(mul(u, rnd.uniform(-amp, amp)), mul(v, rnd.uniform(-amp, amp)))
        pts.append(add(add(p0, mul(d, f)), off))
    return pts + [p1]
