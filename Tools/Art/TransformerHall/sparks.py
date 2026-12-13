"""Transformer Hall: occasional flashover arcs between the HV bushing terminals of T1 and T2, with spark showers
falling from the struck terminal and a flash light that flickers with the arc. All of it is material driven
(no Niagara): the arc is a ribbon whose emissive and world-position jitter come from one HLSL hash on time, the
sparks are collapsed streak quads that a world-position-offset shader throws out on ballistic paths, and the light
uses a light function with the same hash, so arc, sparks and light fire together. Visual only, no collision.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/sparks.py', init_globals={'STAGES': ['build']})

Stages: build (re-runnable, clears its own previous actors first), clear.
Cost: four arc ribbons (2 x 40 tris), four 48-spark emitters (192 tris each) and four point lights with a light
function, unshadowed. Shader work is a handful of hashes per vertex.
"""
import json
import math
import os
import runpy
import traceback
from pathlib import Path

import unreal as ue

HERE = Path(__file__).parent
FD = runpy.run_path(str(HERE / 'fidelity.py'))
_material, _custom, _wire, _expr, _scalar, _vector, _finish, _mi = (FD[k] for k in (
    '_material', '_custom', '_wire', '_expr', '_scalar', '_vector', '_finish', '_mi'))
MEL = ue.MaterialEditingLibrary
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
MESH_DIR = '/Game/BombingRun/Induction/TransformerHall/Fidelity'
FOLDER = 'Induction/TransformerHall/Sparks'
P = 'TH_Spark_'
RECORD = str(HERE / 'record_sparks.json')
OUT = 'C:/Dev/BombingRun/Saved/transformer_sparks_out.txt'

# shared timing: an event slot every 1/RATE s, fired when the slot's hash beats CHANCE, lit for DUR of the slot
TIMING = r"""
float ev = T * Rate + Seed * 3.7;
float slot = floor(ev);
float within = frac(ev);
float hit = step(Chance, frac(sin(slot * 91.345 + Seed * 13.1) * 43758.5453));
"""

ARC_EMISSIVE = TIMING + r"""
float on = hit * step(within, Dur);
float flick = step(0.3, frac(sin(floor(T * 38.0) * 12.9898 + Seed * 7.0) * 43758.5453));
float x = (UV.y - 0.5);
float glow = exp(-x * x * 40.0) * 0.35 + exp(-x * x * 160.0) * 1.6;
float ends = saturate(sin(UV.x * 3.14159) * 3.0);
return Col.rgb * Gain * on * (0.35 + 0.65 * flick) * glow * ends;
"""

ARC_WPO = r"""
float k = floor(UV.x * Segs + 0.5);
float tt = floor(T * 22.0);
float h1 = frac(sin(k * 17.13 + tt * 3.7 + Seed * 5.0) * 43758.5453) - 0.5;
float h2 = frac(sin(k * 29.71 + tt * 5.3 + Seed * 2.1) * 43758.5453) - 0.5;
float env = sin(UV.x * 3.14159);
return (D1.xyz * h1 + D2.xyz * h2) * Jit * env;
"""

SPARK_CORE = TIMING + r"""
float s = UV.x;
float h1 = frac(sin(s * 127.1 + slot * 0.37) * 43758.5453);
float h2 = frac(sin(s * 311.7 + slot * 0.91) * 43758.5453);
float h3 = frac(sin(s * 74.7 + slot * 1.71) * 43758.5453);
float bt = within / Rate;
float delay = h3 * Dur / Rate * 0.8;
float t = max(bt - delay, 0.0);
float life = Life * (0.45 + 0.55 * h1);
float ang = h1 * 6.28318 + h2 * 2.0;
float sp = Speed * (0.25 + 0.75 * h2);
float3 v = float3(cos(ang) * sp, sin(ang) * sp, Speed * (0.15 + 0.5 * h3));
float3 pos = v * t + float3(0, 0, -0.5 * Grav * t * t);
float3 vel = v + float3(0, 0, -Grav * t);
float alive = hit * step(delay, bt) * step(t, life) * step(Floor, pos.z);
float age = saturate(t / life);
"""

SPARK_WPO = SPARK_CORE + r"""
float3 tgt = lerp(pos, pos - vel * Len, UV.y);
return alive * (tgt + Pl) - Pl;
"""

SPARK_EMISSIVE = SPARK_CORE + r"""
float3 hot = float3(1.0, 0.92, 0.7);
float3 cool = float3(1.0, 0.38, 0.06);
float fade = (1.0 - age * age) * (1.0 - UV.y * 0.85);
return lerp(hot, cool, saturate(age * 1.6)) * Gain * alive * fade;
"""

FLASH = TIMING + r"""
float on = hit * step(within, Dur);
float flick = step(0.3, frac(sin(floor(T * 38.0) * 12.9898 + Seed * 7.0) * 43758.5453));
return on * (0.35 + 0.65 * flick);
"""


def _uv(m, x, y):
    return _expr(m, ue.MaterialExpressionTextureCoordinate, x, y)


def _local(m, x, y):
    wp = _expr(m, ue.MaterialExpressionWorldPosition, x, y)
    t = _expr(m, ue.MaterialExpressionTransformPosition, x + 200, y)
    t.set_editor_property('transform_source_type', ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    t.set_editor_property('transform_type', ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    _wire(wp, t, '')
    return t


def _timing_inputs(m, node, x, y, defaults):
    _wire(_expr(m, ue.MaterialExpressionTime, x, y), node, 'T')
    for i, (k, v) in enumerate(defaults.items()):
        _wire(_scalar(m, k, v, x, y + 60 + 60 * i), node, k)


TIME_DEFAULTS = dict(Rate=.45, Seed=0., Chance=.55, Dur=.28)


def mat_arc(rebuild):
    m, fresh = _material('M_TH_ArcBolt', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('two_sided', True)
    e = _custom(m, ARC_EMISSIVE, ['UV', 'T', 'Rate', 'Seed', 'Chance', 'Dur', 'Gain', 'Col'],
                ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    _wire(_uv(m, -600, -200), e, 'UV')
    _timing_inputs(m, e, -600, -100, dict(TIME_DEFAULTS, Gain=30.))
    _wire(_vector(m, 'Col', (.55, .75, 1., 1), -600, 300), e, 'Col')
    MEL.connect_material_property(e, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    w = _custom(m, ARC_WPO, ['UV', 'T', 'Seed', 'Segs', 'Jit', 'D1', 'D2'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 500)
    _wire(_uv(m, -600, 500), w, 'UV')
    _wire(_expr(m, ue.MaterialExpressionTime, -600, 560), w, 'T')
    for i, (k, v) in enumerate(dict(Seed=0., Segs=10., Jit=14.).items()):
        _wire(_scalar(m, k + ('' if k != 'Seed' else ''), v, -600, 620 + 60 * i), w, k)
    _wire(_vector(m, 'D1', (0, 0, 1, 0), -600, 820), w, 'D1')
    _wire(_vector(m, 'D2', (0, 1, 0, 0), -600, 940), w, 'D2')
    MEL.connect_material_property(w, '', ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    return _finish(m)


def mat_sparks(rebuild):
    m, fresh = _material('M_TH_SparkShower', rebuild)
    if not fresh:
        return m
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('two_sided', True)
    names = ['UV', 'T', 'Rate', 'Seed', 'Chance', 'Dur', 'Speed', 'Grav', 'Life', 'Floor']
    extra = dict(Speed=260., Grav=980., Life=1.1, Floor=-300.)
    e = _custom(m, SPARK_EMISSIVE, names + ['Gain'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    w = _custom(m, SPARK_WPO, names + ['Len', 'Pl'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 600)
    uv = _uv(m, -700, -200)
    tm = _expr(m, ue.MaterialExpressionTime, -700, -120)
    params = {}
    for i, (k, v) in enumerate(dict(TIME_DEFAULTS, **extra, Gain=60., Len=.05).items()):
        params[k] = _scalar(m, k, v, -700, -40 + 60 * i)
    for node, keys in ((e, names + ['Gain']), (w, names + ['Len'])):
        _wire(uv, node, 'UV')
        _wire(tm, node, 'T')
        for k in keys[2:]:
            _wire(params[k], node, k)
    _wire(_local(m, -900, 900), w, 'Pl')
    MEL.connect_material_property(e, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(w, '', ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    return _finish(m)


def mat_flash(rebuild):
    m, fresh = _material('M_TH_ArcFlashFn', rebuild)
    if not fresh:
        return m
    m.set_editor_property('material_domain', ue.MaterialDomain.MD_LIGHT_FUNCTION)
    e = _custom(m, FLASH, ['T', 'Rate', 'Seed', 'Chance', 'Dur'], ue.CustomMaterialOutputType.CMOT_FLOAT1, 0, 0)
    _timing_inputs(m, e, -600, -100, TIME_DEFAULTS)
    MEL.connect_material_property(e, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    return _finish(m)


# ---- meshes ------------------------------------------------------------------------------------------------
def _save_mesh(name, verts, uvs, tris, mat):
    path = MESH_DIR + '/' + name
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    mesh = ue.DynamicMesh()
    norms = [ue.Vector(0, 0, 1)] * len(verts)
    mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(
        vertices=[ue.Vector(*v) for v in verts], normals=norms, uv0=[ue.Vector2D(*u) for u in uvs],
        triangles=[ue.IntVector(*t) for t in tris]), 0)
    opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                            enable_recompute_normals=False, enable_recompute_tangents=False)
    sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm, str(outcome)
    sm.set_editor_property('static_materials', [ue.StaticMaterial(material_interface=mat, material_slot_name='Fx')])
    assert db.save_loaded_asset(sm)
    return sm


def arc_mesh(name, length, mat, segs=10, width=22.0):
    """Two crossed ribbons along +x from 0 to length; u runs along, v across. The shader jitters each section."""
    verts, uvs, tris = [], [], []
    for axis in ((0, 1, 0), (0, 0, 1)):
        base = len(verts)
        for k in range(segs + 1):
            u = k / segs
            for s in (-1, 1):
                verts.append((length * u, axis[1] * s * width / 2, axis[2] * s * width / 2))
                uvs.append((u, (s + 1) / 2))
        for k in range(segs):
            a, b, c, d = base + 2 * k, base + 2 * k + 1, base + 2 * k + 2, base + 2 * k + 3
            tris += [(a, c, b), (b, c, d), (a, b, c), (b, d, c)]          # both faces
    return _save_mesh(name, verts, uvs, tris, mat)


def spark_mesh(name, mat, count=48, width=1.6):
    """count streaks, each two crossed quads collapsed at the origin. u = the spark's seed, v = 0 head / 1 tail.
    The local vertex offset is only the streak width; the shader adds the flight path."""
    verts, uvs, tris = [], [], []
    for i in range(count):
        seed = (i + .5) / count
        for axis, along in (((width, 0, 0), (0, .3, 0)), ((0, 0, width), (.3, 0, 0))):
            base = len(verts)
            for v in (0, 1):
                for s in (-1, 1):
                    # a 3 mm stub along the quad keeps the triangles from being dropped as degenerate
                    verts.append((axis[0] * s / 2 + along[0] * v, axis[1] * s / 2 + along[1] * v, axis[2] * s / 2))
                    uvs.append((seed, v))
            tris += [(base, base + 2, base + 1), (base + 1, base + 2, base + 3)]
    return _save_mesh(name, verts, uvs, tris, mat)


# ---- placement ---------------------------------------------------------------------------------------------
def terminals():
    """HV bushing terminal clamps, as transformer() in transformer_hall.py places them (z 1080)."""
    out = {}
    for tag, (x0, x1, yb), back in (('T1', (5850., 6750., 650.), False), ('T2', (7400., 8050., 450.), True)):
        W, xc, yf = x1 - x0, (x0 + x1) / 2, 840.
        td = min(yf - yb - 20, 180.)
        tw = min(W * (.6 if back else .44), 420.)
        by = yf - td * .55
        out[tag] = [(xc + k * tw * .3, by, 1080.) for k in (-1, 0, 1)]
    return out


EVENTS = [
    # transformer, terminal pair, seed (sets which time slots fire), spark terminal index
    ('T1', (0, 1), 1.0, 0),
    ('T1', (1, 2), 4.3, 2),
    ('T2', (0, 1), 7.9, 1),
    ('T2', (1, 2), 11.2, 2),
]


def load_record():
    return json.load(open(RECORD)) if os.path.exists(RECORD) else {}


def stage_clear():
    rec = load_record()
    labels = set(rec.get('spawned', []))
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in labels and str(a.get_folder_path()).startswith(FOLDER):
            eas.destroy_actor(a)
    json.dump({}, open(RECORD, 'w'))
    return 'cleared'


def stage_build():
    assert les.get_current_level().get_outermost().get_name() == LEVEL
    stage_clear()
    rebuild = globals().get('REBUILD_MATS', True)
    arc_m, spark_m, flash_m = mat_arc(rebuild), mat_sparks(rebuild), mat_flash(rebuild)
    rec = dict(spawned=[])
    term = terminals()
    spark_sm = None
    arc_meshes = {}
    try:
        for i, (tag, (ia, ib), seed, si) in enumerate(EVENTS):
            a, b = term[tag][ia], term[tag][ib]
            length = math.dist(a, b)
            key = round(length)
            if key not in arc_meshes:
                arc_meshes[key] = arc_mesh('SM_TH_ArcBolt_%d' % key, length, arc_m)
            mi_arc = _mi('MI_TH_ArcBolt_%d' % i, arc_m, dict(Seed=seed, Jit=16.), dict(D1=(0, 0, 1, 0), D2=(0, 1, 0, 0)))
            act = eas.spawn_actor_from_object(arc_meshes[key], ue.Vector(*a))
            act.set_actor_label(P + 'Arc%d' % i)
            act.set_folder_path(FOLDER)
            c = act.static_mesh_component
            c.set_material(0, mi_arc)
            c.set_collision_profile_name('NoCollision')
            c.set_editor_property('bounds_scale', 4.0)
            c.set_cast_shadow(False)
            act.set_actor_enable_collision(False)
            rec['spawned'].append(act.get_actor_label())
            if spark_sm is None:
                spark_sm = spark_mesh('SM_TH_SparkShower', spark_m)
            mi_sp = _mi('MI_TH_SparkShower_%d' % i, spark_m, dict(Seed=seed, Floor=814. - 1080. - 4.))
            s = term[tag][si]
            sp = eas.spawn_actor_from_object(spark_sm, ue.Vector(s[0], s[1], s[2] + 4))
            sp.set_actor_label(P + 'Sparks%d' % i)
            sp.set_folder_path(FOLDER)
            c = sp.static_mesh_component
            c.set_material(0, mi_sp)
            c.set_collision_profile_name('NoCollision')
            c.set_editor_property('bounds_scale', 400.0)
            c.set_cast_shadow(False)
            sp.set_actor_enable_collision(False)
            rec['spawned'].append(sp.get_actor_label())
            mi_fl = _mi('MI_TH_ArcFlashFn_%d' % i, flash_m, dict(Seed=seed))
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] + 10)
            lt = eas.spawn_actor_from_class(ue.PointLight, ue.Vector(*mid))
            lt.set_actor_label(P + 'Flash%d' % i)
            lt.set_folder_path(FOLDER)
            lc = lt.light_component
            lc.set_editor_property('intensity_units', ue.LightUnits.CANDELAS)
            lc.set_intensity(60.)                                    # a flicker on the bay, not a flash-bang
            lc.set_light_color(ue.LinearColor(.62, .78, 1., 1))
            lc.set_editor_property('attenuation_radius', 550.)    # the setter does not stick in the editor
            lc.set_cast_shadows(False)
            lc.set_editor_property('light_function_material', mi_fl)
            rec['spawned'].append(lt.get_actor_label())
    finally:
        json.dump(rec, open(RECORD, 'w'), indent=1)
    les.save_current_level()
    return dict(spawned=len(rec['spawned']))


result = {}
try:
    for s in globals().get('STAGES', []):
        result[s] = globals()['stage_' + s]()
    open(OUT, 'w').write('ok ' + json.dumps(result))
except Exception:
    open(OUT, 'w').write(traceback.format_exc())
    raise
