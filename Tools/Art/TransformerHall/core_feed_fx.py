"""Core feed 02 effects upgrade (test, 2026-12-13). Run inside Unreal Editor with the blue fidelity map open:
    STAGES = ['build']   puts the upgrade in (re-running rebuilds it)
    STAGES = ['orb']     variant B: a volumetric plasma sphere in the hole instead (see stage_orb)
    STAGES = ['contain'] variant C: a containment unit holding the game ball's own effect (see stage_contain)
    STAGES = ['clear']   takes any of them out again: back to the plasma discs and static arcs of transformer_hall.py

What 'build' adds, all in /Game/BombingRun/Art/FX/CoreFeed (copies; the Free Stylized Laser Beam VFX pack is never
edited, but its textures and materials are used, so the pack folder must be in the project):
  1. a flowing swirl: M_CF_Swirl replaces the opaque PlasmaCore disc's material on TH_Aperture (a component override,
     so 'clear' just removes the override): the pack's noise textures in polar coordinates, drawn inward and wound up
     by differential rotation, domain-warped, three layers with two-phase crossfades; white-amber core to red rim.
  2. heat shimmer: TH_CoreShimmer, a round refractive sheet (M_CF_Shimmer) just in front of the plasma.
  3. the energy ball: TH_CoreBall, NS_CF_CoreBall (our copy of the pack's NS_Hit_02, which already loops).
  4. arcs: TH_CoreArc0..3, NS_CF_Arc (our copy of the pack's NS_Laser_03) from each copper electrode tip into the
     core, amber through the system's user colours.
There is one core feed aperture in the hall (TH_Aperture).
"""
import json
import math
import runpy
import traceback
from pathlib import Path

import unreal as ue

MAP = 'Lvl_BRInduction_BlueFidelity'
DIR = '/Game/BombingRun/Art/FX/CoreFeed'
PACK = '/Game/FreeStylizedLaserBeamVFX'
FOLDER = 'Induction/TransformerHall/FX'
XE = 8600.0                                   # east (core) wall, as transformer_hall.py
C = (XE - 4, 1400.0, 930.0)                   # chamber centre (TH_Aperture's pivot)
AXIS = (-1, 0, 0)                             # out of the wall
APERTURE = 'TH_Aperture'
LABELS = ('TH_CoreBall', 'TH_CoreShimmer', 'TH_CoreArc', 'TH_CoreOrb', 'TH_CoreRing', 'TH_CoreLight')
OUT = 'C:/Dev/BombingRun/Saved/core_feed_fx.txt'

FD = runpy.run_path(str(Path(__file__).parent / 'fidelity.py'))
polar = FD['polar']
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
MEL = ue.MaterialEditingLibrary


def ensure_level():
    assert not les.is_in_play_in_editor()
    assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
    assert les.get_current_level().get_outer().get_name() == MAP


def copy(src, name):
    path = DIR + '/' + name
    if not db.does_asset_exist(path):
        assert db.duplicate_asset(src, path), path
    return ue.load_asset(path)


# ---- materials ------------------------------------------------------------------------------------------------
def material(name):
    path = DIR + '/' + name
    if db.does_asset_exist(path):
        m = ue.load_asset(path)
        MEL.delete_all_material_expressions(m)
        return m
    return ue.AssetToolsHelpers.get_asset_tools().create_asset(name, DIR, ue.Material, ue.MaterialFactoryNew())


def tex_param(m, name, path, x, y):
    e = MEL.create_material_expression(m, ue.MaterialExpressionTextureObjectParameter, x, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('texture', ue.load_asset(path))
    return e


SWIRL_HLSL = r"""
// Flowing plasma in polar coordinates (2026-12-13): the noise is drawn inward (log-radius scroll) and wound up by
// differential rotation (faster near the centre), domain-warped by a slower noise, in three layers. Each layer runs
// two phases half a cycle apart and crossfades between them, so the shear never piles up and no reset shows.
float2 d = P.yz / Radius;
float r = max(length(d), 0.03);
float ang = atan2(d.y, d.x) / 6.2831853;
float lr = log(r);
float t = T * Speed;
float2 w = float2(Texture2DSampleLevel(TexC, TexCSampler, d * 0.55 + float2(t * 0.031, -t * 0.023), 0).r,
                  Texture2DSampleLevel(TexC, TexCSampler, d * 0.85 + float2(-t * 0.027, t * 0.036), 0).r) - 0.5;
float acc = 0.0;
for (int L = 0; L < 3; L++) {
    float k = (float)L;
    float sp = 1.0 + 0.4 * k;                    // finer layers flow faster
    float rep = 3.0 + 2.0 * k;                   // whole arms per turn: keeps the atan seam closed
    float v = 0.0;
    for (int ph = 0; ph < 2; ph++) {
        float phase = frac(t * 0.12 * sp + 0.5 * ph + 0.21 * k);
        float wgt = 1.0 - abs(phase * 2.0 - 1.0);
        float tt = phase * 8.0;
        float rot = tt * 0.045 * sp / (r + 0.12);      // differential rotation
        float2 uv = float2((ang + rot) * rep, -lr * (0.55 + 0.25 * k) - tt * 0.22 * sp);
        uv += w * (0.35 - 0.08 * k) + float2(0.37 * ph + 0.13 * k, 0.61 * ph);
        float n = (L == 1) ? Texture2DSampleLevel(TexB, TexBSampler, uv, 0).r
                           : Texture2DSampleLevel(TexA, TexASampler, uv * float2(1.0, 0.7 + 0.3 * k), 0).r;
        v += n * wgt;
    }
    acc += v * (0.62 - 0.16 * k);
}
float fil = pow(saturate(acc * 1.05), 2.0) * 1.9;
float core = exp(-r * r * 7.0);
float heat = saturate(fil * (0.55 + 0.6 * core) + core * 0.85);
float3 col = lerp(ColA.rgb, ColB.rgb, saturate(heat * 1.6));
col = lerp(col, ColC.rgb, saturate(heat * heat * 1.6 - 0.3));
return col * Gain * (1.0 - 0.55 * smoothstep(0.88, 1.0, r));
"""


def mat_swirl():
    m = material('M_CF_Swirl')
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    names = ['P', 'T', 'TexA', 'TexB', 'TexC', 'Radius', 'Speed', 'Gain', 'ColA', 'ColB', 'ColC']
    c = FD['_custom'](m, SWIRL_HLSL, names, ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    FD['_wire'](FD['_local_pos'](m, -900, -400), c, 'P')
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionTime, -600, -250), c, 'T')
    for i, (k, t) in enumerate((('TexA', 'T_NoiseLight_03'), ('TexB', 'T_CausticNoise_1'), ('TexC', 'T_PerlinNoise_1'))):
        FD['_wire'](tex_param(m, k, PACK + '/Textures/' + t, -600, -150 + 160 * i), c, k)
    for i, (k, v) in enumerate((('Radius', 300.), ('Speed', 1.), ('Gain', 2.2))):
        FD['_wire'](FD['_scalar'](m, k, v, -600, 350 + 60 * i), c, k)
    for i, (k, v) in enumerate((('ColA', (.30, .04, .005, 1)), ('ColB', (1., .40, .06, 1)), ('ColC', (1.5, 1.1, .65, 1)))):
        FD['_wire'](FD['_vector'](m, k, v, -600, 560 + 120 * i), c, k)
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    assert db.save_loaded_asset(m)
    return m


SHIMMER_HLSL = r"""
float2 d = UV * 2.0 - 1.0;
float r = length(d);
float m = saturate((1.0 - r) * 8.0);
float2 n1 = Texture2DSampleLevel(TexN, TexNSampler, UV * 1.3 + float2(0.0, T * 0.09), 0).rg * 2.0 - 1.0;
float2 n2 = Texture2DSampleLevel(TexN, TexNSampler, UV * 2.1 + float2(T * 0.05, -T * 0.13), 0).rg * 2.0 - 1.0;
float2 n = (n1 + n2) * 0.5 * Strength * m;
return float3(n, 1.0);
"""


def mat_shimmer():
    m = material('M_CF_Shimmer')
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT)
    for prop, val in (('refraction_method', 'RM_PIXEL_NORMAL_OFFSET'),):
        enum = getattr(ue, 'RefractionMode', None)
        if enum is not None and hasattr(enum, val):
            m.set_editor_property(prop, getattr(enum, val))
    uv = MEL.create_material_expression(m, ue.MaterialExpressionTextureCoordinate, -700, 0)
    c = FD['_custom'](m, SHIMMER_HLSL, ['UV', 'T', 'TexN', 'Strength'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    FD['_wire'](uv, c, 'UV')
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionTime, -700, 120), c, 'T')
    FD['_wire'](tex_param(m, 'TexN', PACK + '/Textures/T_Water_N', -700, 240), c, 'TexN')
    FD['_wire'](FD['_scalar'](m, 'Strength', .35, -700, 420), c, 'Strength')
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_NORMAL)
    # a faint amber haze, strongest in the middle, so the sheet itself reads as hot air
    haze = FD['_custom'](m, 'float r = length(UV * 2.0 - 1.0); return saturate(1.0 - r) * saturate(1.0 - r) * Amount;',
                         ['UV', 'Amount'], ue.CustomMaterialOutputType.CMOT_FLOAT1, 0, 300)
    FD['_wire'](uv, haze, 'UV')
    FD['_wire'](FD['_scalar'](m, 'Haze', .06, -700, 520), haze, 'Amount')
    MEL.connect_material_property(haze, '', ue.MaterialProperty.MP_OPACITY)
    MEL.connect_material_property(FD['_vector'](m, 'HazeColour', (1., .45, .1, 1), -300, 400), '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(FD['_scalar'](m, 'IOR', 1.08, -300, 520), '', ue.MaterialProperty.MP_REFRACTION)
    MEL.recompile_material(m)
    assert db.save_loaded_asset(m)
    return m


# ---- stages ---------------------------------------------------------------------------------------------------
def aperture():
    a = [x for x in eas.get_all_level_actors() if x.get_actor_label() == APERTURE]
    assert len(a) == 1, APERTURE
    c = a[0].static_mesh_component
    slots = [str(s.material_slot_name) for s in c.static_mesh.static_materials]
    return a[0], c, slots.index('PlasmaCore')


def slot_index(c, name):
    return [str(x.material_slot_name) for x in c.static_mesh.static_materials].index(name)


def remove_actors():
    gone = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(LABELS):
            gone.append(a.get_actor_label())
            eas.destroy_actor(a)
    return gone


def stage_clear():
    ensure_level()
    gone = remove_actors()
    act, c, i = aperture()
    act.modify()
    for slot in ('PlasmaCore', 'PlasmaVeilA', 'PlasmaVeilB'):
        k = slot_index(c, slot)
        c.set_material(k, c.static_mesh.static_materials[k].material_interface)   # back to the asset's own material
    les.save_current_level()
    return gone


def stage_build():
    ensure_level()
    remove_actors()
    # 1. swirl
    act, comp, i = aperture()
    act.modify()
    comp.set_material(i, mat_swirl())
    # 2. shimmer: a 6 m round sheet at depth 58, in front of the ball and plasma, behind the rings' front faces
    sh = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Plane'), ue.Vector(*polar(C, AXIS, 58, 0, 0)),
                                     ue.Rotator(0, 90, 0))      # pitch 90: the plane's +Z normal turns to -X
    sh.set_actor_label('TH_CoreShimmer')
    sh.set_actor_scale3d(ue.Vector(6.0, 6.0, 1.0))
    sh.static_mesh_component.set_material(0, mat_shimmer())
    # 3. energy ball, 10 cm in front of the front plasma veil
    ball = eas.spawn_actor_from_object(copy(PACK + '/VFX/Hit/NS_Hit_02', 'NS_CF_CoreBall'),
                                       ue.Vector(*polar(C, AXIS, 52, 0, 0)), ue.Rotator(0, 0, 180))
    ball.set_actor_label('TH_CoreBall')
    ball.set_actor_scale3d(ue.Vector(2.2, 2.2, 2.2))
    # 4. arcs: from each copper tip (depth 80, r 288, at 45/135/225/315 deg) to a point near the core
    arc = copy(PACK + '/VFX/NS_Laser_03', 'NS_CF_Arc')
    arcs = []
    for k in range(4):
        dm = 45 + 90 * k
        tip = polar(C, AXIS, 80, 288, dm)
        end = polar(C, AXIS, 46, 70, dm + 25)
        a = eas.spawn_actor_from_object(arc, ue.Vector(*tip))
        a.set_actor_label('TH_CoreArc%d' % k)
        n = a.get_component_by_class(ue.NiagaraComponent)
        n.set_variable_linear_color('Color_01', ue.LinearColor(60.0, 18.0, 2.0, 1.0))
        n.set_variable_linear_color('Color_02', ue.LinearColor(4.0, 1.2, .1, 1.0))
        n.set_variable_vec3('LaserEnd', ue.Vector(*end))
        arcs.append(a)
    for a in [sh, ball] + arcs:
        a.set_folder_path(FOLDER)
        a.set_actor_enable_collision(False)
    les.save_current_level()
    return dict(slot=i, arcs=len(arcs))


# ---- variant B: a volumetric plasma sphere (2026-12-13) --------------------------------------------------------
ORB_R = 130.0                  # sphere radius, cm
ORB_H = 175.0                  # centre this far out from the chamber's back (the plasma disc sits at 30..42)
ORB_SPEED = 1.0                # material time scale
ORB_GAIN = 3.0                 # brightness
RING_R = 178.0                 # crackling ring radius
LIGHT = dict(intensity=60.0, radius=900.0)

ORB_HLSL = r"""
// One additive sphere, ray-marched through in six steps: each step is a shell of triplanar noise turning about two
// axes, faster towards the centre, so the filaments read as volume with a white-hot core behind them.
float3 p = P / 50.0;                                   // the engine sphere is 50 cm in radius
float3 v = normalize(V);
float chord = max(2.0 * dot(p, v), 0.0);
float t = T * Speed;
float2 wv = Texture2DSampleLevel(TexC, TexCSampler, p.yz * 0.45 + float2(t * 0.03, -t * 0.02), 0).rg - 0.5;
float acc = 0.0;
for (int i = 0; i < 6; i++) {
    float f = (i + 0.5) / 6.0;
    float3 q = p - v * chord * f;
    float r = length(q);
    float a1 = t * (0.22 + 0.55 * (1.0 - r));
    float c1 = cos(a1), s1 = sin(a1);
    float3 qa = float3(c1 * q.x - s1 * q.y, s1 * q.x + c1 * q.y, q.z);
    float a2 = -t * (0.13 + 0.2 * f);
    float c2 = cos(a2), s2 = sin(a2);
    float3 qb = float3(qa.x, c2 * qa.y - s2 * qa.z, s2 * qa.y + c2 * qa.z) * Scale;
    float3 bw = abs(q) + 0.001;
    bw = bw * bw;
    bw /= (bw.x + bw.y + bw.z);
    float2 o = wv * 0.35 + f * 0.17;
    float nx = Texture2DSampleLevel(TexA, TexASampler, qb.yz + o, 0).r;
    float ny = Texture2DSampleLevel(TexA, TexASampler, qb.zx + o + 0.31, 0).r;
    float nz = Texture2DSampleLevel(TexB, TexBSampler, qb.xy + o + 0.57, 0).r;
    float n = nx * bw.x + ny * bw.y + nz * bw.z;
    acc += pow(saturate(n * 1.3), 3.0) * (0.35 + saturate(1.0 - r));
}
acc /= 6.0;
float rc = length(p - v * chord * 0.5);
float pulse = 0.85 + 0.15 * sin(T * 2.3) * sin(T * 0.7 + 1.0);
float core = exp(-rc * rc * 9.0) * pulse;
float rim = pow(saturate(1.0 - dot(p, v)), 3.0);
float heat = saturate(acc * 2.4 + core * 1.3 + rim * 0.45);
float3 col = lerp(ColA.rgb, ColB.rgb, saturate(heat * 1.4));
col = lerp(col, ColC.rgb, saturate(heat * heat * 1.5 - 0.25));
return col * Gain * saturate(heat * 1.3 + 0.03);
"""

RING_HLSL = r"""
float2 d = UV * 2.0 - 1.0;
float r = length(d);
float ang = atan2(d.y, d.x) / 6.2831853;
float j1 = Texture2DSampleLevel(TexA, TexASampler, float2(ang * 4.0 + T * 0.13, T * 0.9), 0).r;
float j2 = Texture2DSampleLevel(TexA, TexASampler, float2(ang * 11.0 - T * 0.21, T * 1.7 + 0.5), 0).r;
float rr = R0 + (j1 - 0.5) * 0.04 + (j2 - 0.5) * 0.025;
float w = Width * (0.5 + j2);
float band = exp(-pow((r - rr) / w, 2.0));
float flick = 0.6 + 0.4 * Texture2DSampleLevel(TexA, TexASampler, float2(T * 3.1, ang * 2.0), 0).r;
return Col.rgb * band * flick * Gain;
"""


def mat_custom(name, hlsl, inputs, textures, scalars, colours, blend, local=False, camera=False):
    m = material(name)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', blend)
    c = FD['_custom'](m, hlsl, inputs, ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    if local:
        FD['_wire'](FD['_local_pos'](m, -900, -400), c, 'P')
    if camera:
        FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionCameraVectorWS, -600, -320), c, 'V')
    if 'UV' in inputs:
        FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionTextureCoordinate, -600, -320), c, 'UV')
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionTime, -600, -250), c, 'T')
    for i, (k, t) in enumerate(textures):
        FD['_wire'](tex_param(m, k, PACK + '/Textures/' + t, -600, -150 + 160 * i), c, k)
    for i, (k, v) in enumerate(scalars):
        FD['_wire'](FD['_scalar'](m, k, v, -600, 350 + 60 * i), c, k)
    for i, (k, v) in enumerate(colours):
        FD['_wire'](FD['_vector'](m, k, v, -600, 600 + 120 * i), c, k)
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    assert db.save_loaded_asset(m)
    return m


def instance(name, parent, scalars, vectors=None):
    path = DIR + '/' + name
    mi = ue.load_asset(path) if db.does_asset_exist(path) else ue.AssetToolsHelpers.get_asset_tools().create_asset(
        name, DIR, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', parent)
    for k, v in scalars.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, ue.LinearColor(*v))
    assert db.save_loaded_asset(mi)
    return mi


def stage_orb():
    """Variant B: the discs go dim and deep red so the hole reads as a recess, and a volumetric plasma sphere floats in
    it, with a crackling ring round it and an amber light. Knobs: ORB_R, ORB_H, ORB_SPEED, ORB_GAIN, RING_R, LIGHT."""
    ensure_level()
    remove_actors()
    act, comp, _ = aperture()
    act.modify()
    comp.set_material(slot_index(comp, 'PlasmaCore'), instance('MI_CF_SwirlDeep', mat_swirl(), dict(Gain=.35, Speed=.5)))
    for slot in ('PlasmaVeilA', 'PlasmaVeilB'):
        k = slot_index(comp, slot)
        base = comp.static_mesh.static_materials[k].material_interface
        names = [str(n) for n in MEL.get_scalar_parameter_names(base)]
        if 'Gain' not in names:
            continue
        g = MEL.get_material_instance_scalar_parameter_value(base, 'Gain') if isinstance(base, ue.MaterialInstance) \
            else MEL.get_material_default_scalar_parameter_value(base, 'Gain')
        comp.set_material(k, instance('MI_CF_' + slot + 'Dim', base, dict(Gain=g * .2)))
    centre = polar(C, AXIS, ORB_H, 0, 0)
    orb_mat = mat_custom('M_CF_Orb', ORB_HLSL, ['P', 'V', 'T', 'TexA', 'TexB', 'TexC', 'Speed', 'Scale', 'Gain',
                                                 'ColA', 'ColB', 'ColC'],
                         (('TexA', 'T_NoiseLight_03'), ('TexB', 'T_CausticNoise_1'), ('TexC', 'T_PerlinNoise_1')),
                         (('Speed', ORB_SPEED), ('Scale', .55), ('Gain', ORB_GAIN)),
                         (('ColA', (.30, .03, .0, 1)), ('ColB', (1., .38, .05, 1)), ('ColC', (1.6, 1.15, .7, 1))),
                         ue.BlendMode.BLEND_ADDITIVE, local=True, camera=True)
    orb = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Sphere'), ue.Vector(*centre))
    orb.set_actor_label('TH_CoreOrb')
    orb.set_actor_scale3d(ue.Vector(*([ORB_R / 50.0] * 3)))
    orb.static_mesh_component.set_material(0, orb_mat)
    orb.static_mesh_component.set_editor_property('cast_shadow', False)
    ring_mat = mat_custom('M_CF_Ring', RING_HLSL, ['UV', 'T', 'TexA', 'R0', 'Width', 'Gain', 'Col'],
                          (('TexA', 'T_NoiseLight_05'),), (('R0', .85), ('Width', .012), ('Gain', 6.)),
                          (('Col', (1., .42, .08, 1)),), ue.BlendMode.BLEND_ADDITIVE)
    ring = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Plane'), ue.Vector(*centre), ue.Rotator(0, 90, 0))
    ring.set_actor_label('TH_CoreRing')
    ring.set_actor_scale3d(ue.Vector(RING_R / .85 / 50.0, RING_R / .85 / 50.0, 1.0))
    ring.static_mesh_component.set_material(0, ring_mat)
    ring.static_mesh_component.set_editor_property('cast_shadow', False)
    light = eas.spawn_actor_from_class(ue.PointLight, ue.Vector(*polar(C, AXIS, ORB_H + ORB_R + 40, 0, 0)))
    light.set_actor_label('TH_CoreLight')
    lc = light.get_component_by_class(ue.PointLightComponent)
    lc.set_editor_property('intensity', LIGHT['intensity'])
    lc.set_editor_property('attenuation_radius', LIGHT['radius'])
    lc.set_editor_property('light_color', ue.Color(255, 140, 50, 255))
    lc.set_editor_property('cast_shadows', False)
    for a in (orb, ring, light):
        a.set_folder_path(FOLDER)
        a.set_actor_enable_collision(False)
    les.save_current_level()
    return dict(centre=[round(x) for x in centre])


# ---- variant C: containment unit (2026-12-13) -----------------------------------------------------------------
# The chamber holds the same energy ball the players carry (NS_BR_Ball, used by ABRBall), in a 1 m deep drum cut into
# the hall's half of the east wall (PumpHall/fidelity2.py CORE_CHAMBER, dressed by transformer_hall.py chamber()); the
# Z1-facing half of the wall stays. NS_CF_ContainedBall is NS_BR_Ball with its light emitter off: it would shine
# through the wall into Z1, so the chamber uses its own shadowed light instead.
BALL = DIR + '/NS_CF_ContainedBall'
BALL_MESH_R = 93.0             # the effect's ball radius at scale 1 (SM_NoiseSphere_2 72.5 cm x 1.3)
CONTAIN_R = 40.0               # contained ball radius, cm (the carried ball is 28)
CONTAIN_H = -50.0              # ball centre along the axis from the aperture origin (wall face h -4, back h -103)
FIELD_H = 62.0                 # containment field sheet, in front of the turning rings and behind the collar lip
TETHER_R = 46.0                # where the four electrode tethers meet the ball's field


def stage_contain():
    """Variant C: dim the plasma to a deep red chamber glow, float the game ball's effect inside the ring tunnel,
    hold it with four tethers from the copper electrodes (field emitters) and a crackling field ring, put a faint
    refractive containment sheet across the opening and an amber light that stays in the chamber's corner of the hall.
    Knobs: CONTAIN_R, CONTAIN_H, FIELD_H, TETHER_R, and the light below."""
    ensure_level()
    remove_actors()
    act, comp, _ = aperture()
    act.modify()
    # the plasma discs (h 30..42) become invisible, so the view runs on into the chamber; they still collide, which
    # keeps players out of it
    off = instance('MI_CF_Invisible', ue.load_asset(DIR + '/M_CF_Ring'), dict(Gain=0.0))
    for slot in ('PlasmaCore', 'PlasmaVeilA', 'PlasmaVeilB'):
        comp.set_material(slot_index(comp, slot), off)
    centre = polar(C, AXIS, CONTAIN_H, 0, 0)
    ball = eas.spawn_actor_from_object(ue.load_asset(BALL), ue.Vector(*centre))
    ball.set_actor_label('TH_CoreBall')
    ball.set_actor_scale3d(ue.Vector(*([CONTAIN_R / BALL_MESH_R] * 3)))
    # field ring round the ball, facing out of the hole
    ring_mat = instance('MI_CF_FieldRing', ue.load_asset(DIR + '/M_CF_Ring'), dict(Gain=2.2, Width=.007),
                        dict(Col=(1., .55, .25, 1)))     # thin and soft, not neon
    ring = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Plane'), ue.Vector(*polar(C, AXIS, CONTAIN_H + 2, 0, 0)),
                                       ue.Rotator(0, 90, 0))
    ring.set_actor_label('TH_CoreRing')
    half = (CONTAIN_R + 14.0) / .85
    ring.set_actor_scale3d(ue.Vector(half / 50.0, half / 50.0, 1.0))
    ring.static_mesh_component.set_material(0, ring_mat)
    ring.static_mesh_component.set_editor_property('cast_shadow', False)
    # containment sheet across the opening
    sh = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Plane'), ue.Vector(*polar(C, AXIS, FIELD_H, 0, 0)),
                                     ue.Rotator(0, 90, 0))
    sh.set_actor_label('TH_CoreShimmer')
    sh.set_actor_scale3d(ue.Vector(6.0, 6.0, 1.0))
    sh.static_mesh_component.set_material(0, mat_shimmer())
    sh.static_mesh_component.set_editor_property('cast_shadow', False)
    # tethers: one from each copper electrode tip (h 80, r 288) to the ball's field. Round beams rather than the
    # laser pack's camera-facing ribbons (flat from the side): a white-hot core and a wider amber sheath, both
    # cylinders whose brightness falls off towards their silhouette and carries the pack's noise flowing to the ball,
    # with a hot spot at each end
    core, sheath, spot = beam_materials()
    arcs = []
    for k in range(4):
        dm = 45 + 90 * k
        tip = polar(C, AXIS, 80, 286, dm)
        end = polar(C, AXIS, CONTAIN_H + 6, TETHER_R, dm)
        for j, (mat, r) in enumerate(((core, 1.6), (sheath, 7.0))):
            arcs.append(beam(tip, end, r, mat, 'TH_CoreArc%d_%s' % (k, 'core' if j == 0 else 'glow')))
        for j, (p, r) in enumerate(((tip, 7.0), (end, 10.0))):
            g = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Sphere'), ue.Vector(*p))
            g.set_actor_label('TH_CoreArc%d_spot%d' % (k, j))
            g.set_actor_scale3d(ue.Vector(*([r / 50.0] * 3)))
            g.static_mesh_component.set_material(0, spot)
            g.static_mesh_component.set_editor_property('cast_shadow', False)
            arcs.append(g)
    # lights: one in the chamber, shadowed so the wall stops it; one in the hall whose reach ends short of x 8800
    lights = []
    for label, h, inten, radius, shadows in (('TH_CoreLight', -20, 20.0, 330.0, True),
                                             ('TH_CoreLightHall', 150, 25.0, 330.0, False)):
        light = eas.spawn_actor_from_class(ue.PointLight, ue.Vector(*polar(C, AXIS, h, 0, 0)))
        light.set_actor_label(label)
        lc = light.get_component_by_class(ue.PointLightComponent)
        lc.set_editor_property('intensity', inten)
        lc.set_editor_property('attenuation_radius', radius)
        lc.set_editor_property('light_color', ue.Color(255, 120, 40, 255))
        lc.set_editor_property('cast_shadows', shadows)
        lights.append(light)
    for x in [ball, ring, sh] + lights + arcs:
        x.set_folder_path(FOLDER)
        x.set_actor_enable_collision(False)
    les.save_current_level()
    return dict(centre=[round(v) for v in centre], scale=round(CONTAIN_R / BALL_MESH_R, 3))


# ---- volumetric beams (2026-12-13) ------------------------------------------------------------------------------
BEAM_HLSL = r"""
// A round beam on a cylinder (local z along the beam, -50..50): bright where the surface faces the camera, falling
// off to the silhouette, so it reads as a glowing rod from any side; noise flows along it towards +z.
float facing = saturate(abs(dot(normalize(N), normalize(V))));
float ang = atan2(P.y, P.x) / 6.2831853;
float along = P.z / 100.0 + 0.5;
float t = T * Speed;
float n1 = Texture2DSampleLevel(TexA, TexASampler, float2(ang + along * 0.37, along * Tile - t), 0).r;
float n2 = Texture2DSampleLevel(TexB, TexBSampler, float2(ang * 2.0 - t * 0.21, along * Tile * 1.7 - t * 1.6), 0).r;
float flick = 0.82 + 0.18 * Texture2DSampleLevel(TexA, TexASampler, float2(T * 1.7 + Seed, Seed * 0.37), 0).r;
float body = pow(facing, Sharp);
float noise = lerp(1.0, 0.35 + 1.3 * n1 * (0.6 + 0.8 * n2), NoiseMix);
return Col.rgb * Gain * body * noise * flick;
"""


def beam_materials():
    m = material('M_CF_Beam')
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE)
    c = FD['_custom'](m, BEAM_HLSL, ['N', 'V', 'P', 'T', 'TexA', 'TexB', 'Speed', 'Tile', 'Sharp', 'NoiseMix', 'Gain',
                                     'Seed', 'Col'], ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionVertexNormalWS, -600, -500), c, 'N')
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionCameraVectorWS, -600, -440), c, 'V')
    FD['_wire'](FD['_local_pos'](m, -900, -380), c, 'P')
    FD['_wire'](MEL.create_material_expression(m, ue.MaterialExpressionTime, -600, -300), c, 'T')
    FD['_wire'](tex_param(m, 'TexA', PACK + '/Textures/T_NoiseLight_03', -600, -200), c, 'TexA')
    FD['_wire'](tex_param(m, 'TexB', PACK + '/Textures/T_CausticNoise_1', -600, -40), c, 'TexB')
    for i, (k, v) in enumerate(dict(Speed=1.2, Tile=3., Sharp=2., NoiseMix=1., Gain=4., Seed=0.).items()):
        FD['_wire'](FD['_scalar'](m, k, v, -600, 140 + 60 * i), c, k)
    FD['_wire'](FD['_vector'](m, 'Col', (1., .4, .08, 1), -600, 520), c, 'Col')
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    assert db.save_loaded_asset(m)
    core = instance('MI_CF_BeamCore', m, dict(Sharp=1.2, NoiseMix=.35, Gain=6., Speed=1.6), dict(Col=(1.3, .95, .6, 1)))
    sheath = instance('MI_CF_BeamSheath', m, dict(Sharp=3.5, NoiseMix=1., Gain=1.6, Speed=1.1, Tile=2.2),
                      dict(Col=(1., .34, .06, 1)))
    spot = instance('MI_CF_BeamSpot', m, dict(Sharp=2.5, NoiseMix=.5, Gain=3., Speed=.6, Tile=1.), dict(Col=(1.2, .6, .2, 1)))
    return core, sheath, spot


def beam(p0, p1, r, mat, label):
    """A cylinder from p0 to p1 (the engine cylinder: 100 cm tall on z, radius 50, pivot at its centre)."""
    d = ue.Vector(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    length = d.length()
    mid = ue.Vector((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2)
    a = eas.spawn_actor_from_object(ue.load_asset('/Engine/BasicShapes/Cylinder'), mid,
                                    ue.MathLibrary.make_rot_from_z(d.normal()))
    a.set_actor_label(label)
    a.set_actor_scale3d(ue.Vector(r / 50.0, r / 50.0, length / 100.0))
    a.static_mesh_component.set_material(0, mat)
    a.static_mesh_component.set_editor_property('cast_shadow', False)
    return a


if __name__ == '__main__' or True:
    result = {}
    try:
        for s in globals().get('STAGES', []):
            result[s] = globals()['stage_' + s]()
        open(OUT, 'w').write('ok ' + json.dumps(result))
    except Exception:
        open(OUT, 'w').write(traceback.format_exc())
