"""Core feed 02 effects upgrade (test, 2026-12-13). Run inside Unreal Editor with the blue fidelity map open:
    STAGES = ['build']   puts the upgrade in (re-running rebuilds it)
    STAGES = ['clear']   takes it all out again: back to the plasma discs and static arcs of transformer_hall.py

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
LABELS = ('TH_CoreBall', 'TH_CoreShimmer', 'TH_CoreArc')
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
    c.set_material(i, c.static_mesh.static_materials[i].material_interface)    # back to the asset's own material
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


if __name__ == '__main__' or True:
    result = {}
    try:
        for s in globals().get('STAGES', []):
            result[s] = globals()['stage_' + s]()
        open(OUT, 'w').write('ok ' + json.dumps(result))
    except Exception:
        open(OUT, 'w').write(traceback.format_exc())
