"""Induction lighting study: three lighting treatments, each in its own copy of the blue-fidelity level.

The baseline (Lvl_BRInduction_BlueFidelity) is never edited. Each treatment duplicates it to
Lvl_BRInduction_Light_<Name>, then changes only lighting, sky tint, fog and post-process actors there.
No geometry, materials on geometry, or decorative assets are touched. Run again to rebuild a treatment.

    runpy.run_path('Tools/Art/lighting_study.py', init_globals={'BUILD': ['Daylight']})
"""
import json
import unreal as ue

BASE = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
MAPS = '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Light_'
ASSETS = '/Game/BombingRun/Induction/LightStudy'
FOLDER = 'LightStudy'
OUT = 'C:/Dev/BombingRun/Saved/proto_probe.txt'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
LOG = []


def lc(r, g, b):
    return ue.LinearColor(r, g, b, 1.0)


def v4(r, g, b, a=1.0):
    return ue.Vector4(r, g, b, a)


# --------------------------------------------------------------------------------------------------
# Treatments. Intensities stay in the level's existing exposure regime (sun ~4 lux, auto exposure
# EV100 0.3..3) so the emissive trims, team lights and screens keep the brightness they were tuned for.
# --------------------------------------------------------------------------------------------------
COMMON_POST = {
    # Lumen bounce light and reflections for this level only (the project default is no GI, SSR)
    'dynamic_global_illumination_method': ue.DynamicGlobalIlluminationMethod.LUMEN,
    'reflection_method': ue.ReflectionMethod.LUMEN,
    'lumen_scene_lighting_quality': 1.0,
    'lumen_final_gather_quality': 1.0,
    'lumen_reflection_quality': 1.0,
    'bloom_intensity': 0.35,
    'vignette_intensity': 0.22,
    'ambient_occlusion_intensity': 0.55,
    'ambient_occlusion_radius': 120.0,
}

PRESETS = {
    'Daylight': dict(
        sun=dict(pitch=-48.0, yaw=42.0, intensity=5.2, kelvin=5600.0, angle=0.6, contact=0.03),
        sky=dict(intensity=1.05, color=(0.93, 0.97, 1.0)),
        dome=(1.0, 1.0, 1.0),
        fog=dict(density=0.010, falloff=0.10, color=(0.30, 0.38, 0.48), dir_color=(0.10, 0.08, 0.05),
                 dir_exp=6.0, start=1500.0, volumetric=False),
        post=dict(auto_exposure_min_brightness=0.3, auto_exposure_max_brightness=3.0, auto_exposure_bias=0.0,
                  white_temp=6400.0, color_saturation=v4(1.0, 1.0, 1.0), color_contrast=v4(1.06, 1.06, 1.06),
                  color_gain_shadows=v4(0.98, 1.0, 1.03)),
        basin=None,
    ),
    'Volcanic': dict(
        sun=dict(pitch=-36.0, yaw=24.0, intensity=3.2, kelvin=7400.0, angle=0.9, contact=0.03),
        sky=dict(intensity=1.30, color=(0.80, 0.89, 1.0)),
        dome=(0.62, 0.70, 0.84),
        fog=dict(density=0.020, falloff=0.16, color=(0.16, 0.21, 0.29), dir_color=(0.0, 0.0, 0.0),
                 dir_exp=4.0, start=800.0, volumetric=True, albedo=(255, 236, 222), extinction=0.6,
                 second=(0.028, 0.45, -900.0)),
        post=dict(auto_exposure_min_brightness=0.3, auto_exposure_max_brightness=3.0, auto_exposure_bias=0.15,
                  white_temp=6700.0, color_saturation=v4(1.0, 0.99, 0.97), color_contrast=v4(1.08, 1.08, 1.08),
                  color_gain_shadows=v4(0.96, 0.99, 1.06), color_gain_highlights=v4(1.03, 1.0, 0.97)),
        basin=dict(intensity=9000.0, radius=5200.0, color=(255, 128, 58), z=-950.0, scatter=1.6),
    ),
    'Afternoon': dict(
        sun=dict(pitch=-17.0, yaw=68.0, intensity=6.2, kelvin=4250.0, angle=0.5, contact=0.04),
        sky=dict(intensity=0.85, color=(0.82, 0.90, 1.0)),
        dome=(1.02, 0.90, 0.78),
        fog=dict(density=0.012, falloff=0.11, color=(0.24, 0.27, 0.34), dir_color=(0.55, 0.30, 0.12),
                 dir_exp=7.0, start=1200.0, volumetric=False),
        post=dict(auto_exposure_min_brightness=0.3, auto_exposure_max_brightness=3.0, auto_exposure_bias=0.1,
                  white_temp=6300.0, color_saturation=v4(1.0, 0.98, 0.96), color_contrast=v4(1.10, 1.10, 1.10),
                  color_gain_shadows=v4(0.95, 0.99, 1.07), color_gain_highlights=v4(1.04, 1.0, 0.95)),
        basin=None,
    ),
    # Fourth direction, developed after reviewing the first three: the afternoon sun's raking shape
    # (a little higher so it is less extreme), a cool sky, the lava as a warm light from below
    # (skylight lower hemisphere, so it is identical for both teams), and a readability floor for
    # covered spaces, which Lumen otherwise leaves darker than the old flat skylight did.
    'Hybrid': dict(
        sun=dict(pitch=-26.0, yaw=68.0, intensity=5.6, kelvin=4800.0, angle=0.55, contact=0.04),
        sky=dict(intensity=1.15, color=(0.84, 0.91, 1.0), lower=(0.30, 0.13, 0.05)),
        dome=(1.0, 0.94, 0.88),
        fog=dict(density=0.012, falloff=0.12, color=(0.24, 0.28, 0.36), dir_color=(0.45, 0.26, 0.12),
                 dir_exp=7.0, start=1500.0, volumetric=False),
        post=dict(auto_exposure_min_brightness=0.3, auto_exposure_max_brightness=3.0, auto_exposure_bias=0.35,
                  white_temp=6400.0, color_saturation=v4(1.0, 0.99, 0.97), color_contrast=v4(1.06, 1.06, 1.06),
                  color_gain_shadows=v4(0.97, 1.0, 1.05), color_gain_highlights=v4(1.03, 1.0, 0.97),
                  lumen_skylight_leaking=0.15, local_exposure_shadow_contrast_scale=0.65),
        basin=None,
    ),
}

# Volcanic basin glow: under the deck edges where the lava fields meet the arena (both teams' sides
# are point-mirrored so neither base is favoured)
BASIN_PTS = [(-8000.0, -6200.0), (-2500.0, -6200.0), (2500.0, -6200.0), (8000.0, -6200.0)]


def actor(cls):
    for a in eas.get_all_level_actors():
        if isinstance(a, cls) and a.get_level() == les.get_current_level():
            return a
    raise RuntimeError('no %s in level' % cls.__name__)


def dump_baseline():
    """Record the live baseline values so they can be restored by hand if ever needed"""
    sun = actor(ue.DirectionalLight).light_component
    sky = actor(ue.SkyLight).light_component
    fog = actor(ue.ExponentialHeightFog).component
    pp = actor(ue.PostProcessVolume)
    r = actor(ue.DirectionalLight).get_actor_rotation()
    d = {'sun': {'pitch': r.pitch, 'yaw': r.yaw, 'intensity': sun.intensity, 'temperature': sun.temperature,
                 'use_temperature': sun.use_temperature, 'source_angle': sun.light_source_angle},
         'skylight': {'intensity': sky.intensity},
         'fog': {'density': fog.fog_density, 'falloff': fog.fog_height_falloff,
                 'inscatter': [fog.fog_inscattering_luminance.r, fog.fog_inscattering_luminance.g,
                               fog.fog_inscattering_luminance.b]},
         'post': {'auto_exposure_min': pp.settings.auto_exposure_min_brightness,
                  'auto_exposure_max': pp.settings.auto_exposure_max_brightness,
                  'bloom': pp.settings.bloom_intensity, 'vignette': pp.settings.vignette_intensity},
         'project': 'r.DynamicGlobalIlluminationMethod=0 (none), r.ReflectionMethod=2 (SSR), VSM off'}
    return d


def study_sky_material():
    path = ASSETS + '/M_StudySky'
    if db.does_asset_exist(path):
        return ue.load_asset(path)
    tools = ue.AssetToolsHelpers.get_asset_tools()
    m = tools.create_asset('M_StudySky', ASSETS, ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('is_sky', True)
    E = ue.MaterialEditingLibrary
    tex = E.create_material_expression(m, ue.MaterialExpressionTextureSample)
    tex.set_editor_property('texture', ue.load_asset('/Game/BombingRun/Induction/Sky/T_InductionSky'))
    tint = E.create_material_expression(m, ue.MaterialExpressionVectorParameter)
    tint.set_editor_property('parameter_name', 'Tint')
    tint.set_editor_property('default_value', lc(1, 1, 1))
    mul = E.create_material_expression(m, ue.MaterialExpressionMultiply)
    E.connect_material_expressions(tex, 'RGB', mul, 'A')
    E.connect_material_expressions(tint, '', mul, 'B')
    E.connect_material_property(mul, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    E.recompile_material(m)
    db.save_loaded_asset(m)
    return m


def clear_study_actors():
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == FOLDER and a.get_level() == les.get_current_level():
            eas.destroy_actor(a)


def apply(name):
    P = PRESETS[name]
    clear_study_actors()
    # Sun
    sa = actor(ue.DirectionalLight)
    s = P['sun']
    sa.set_actor_rotation(ue.Rotator(roll=0.0, pitch=s['pitch'], yaw=s['yaw']), False)
    c = sa.light_component
    c.set_editor_property('intensity', s['intensity'])
    c.set_editor_property('use_temperature', True)
    c.set_editor_property('temperature', s['kelvin'])
    c.set_editor_property('light_color', ue.Color(255, 255, 255, 255))
    c.set_editor_property('light_source_angle', s['angle'])
    c.set_editor_property('contact_shadow_length', s['contact'])
    c.set_editor_property('dynamic_shadow_distance_movable_light', 26000.0)
    c.set_editor_property('cascade_distribution_exponent', 2.4)
    # Skylight
    k = actor(ue.SkyLight).light_component
    k.set_editor_property('intensity', P['sky']['intensity'])
    r, g, b = P['sky']['color']
    k.set_editor_property('light_color', ue.Color(int(b * 255), int(g * 255), int(r * 255), 255))
    lower = P['sky'].get('lower')
    k.set_editor_property('lower_hemisphere_is_black', lower is None)
    if lower:
        k.set_editor_property('lower_hemisphere_color', lc(*lower))
    # Height fog
    f = actor(ue.ExponentialHeightFog).component
    F = P['fog']
    f.set_editor_property('fog_density', F['density'])
    f.set_editor_property('fog_height_falloff', F['falloff'])
    f.set_editor_property('fog_inscattering_luminance', lc(*F['color']))
    f.set_editor_property('directional_inscattering_luminance', lc(*F['dir_color']))
    f.set_editor_property('directional_inscattering_exponent', F['dir_exp'])
    f.set_editor_property('start_distance', F['start'])
    f.set_editor_property('fog_max_opacity', 0.85)
    f.set_editor_property('enable_volumetric_fog', F['volumetric'])
    if F['volumetric']:
        a0 = F['albedo']
        f.set_editor_property('volumetric_fog_albedo', ue.Color(a0[2], a0[1], a0[0], 255))
        f.set_editor_property('volumetric_fog_extinction_scale', F['extinction'])
        f.set_editor_property('volumetric_fog_distance', 9000.0)
    if 'second' in F:
        d, fo, off = F['second']
        sd = f.get_editor_property('second_fog_data')
        sd.set_editor_property('fog_density', d)
        sd.set_editor_property('fog_height_falloff', fo)
        sd.set_editor_property('fog_height_offset', off)
        f.set_editor_property('second_fog_data', sd)
    # Post
    pp = actor(ue.PostProcessVolume)
    st = pp.settings
    vals = dict(COMMON_POST)
    vals.update(P['post'])
    for key, val in vals.items():
        try:
            st.set_editor_property(key, val)
            st.set_editor_property('override_' + key, True)
        except Exception as e:
            LOG.append('post %s: %s' % (key, e))
    pp.settings = st
    # Sky dome tint: this copy's dome gets a tinted copy of the sky material
    sky_mat = study_sky_material()
    mi = ue.AssetToolsHelpers.get_asset_tools().create_asset('MI_StudySky_' + name, ASSETS,
                                                             ue.MaterialInstanceConstant,
                                                             ue.MaterialInstanceConstantFactoryNew()) \
        if not db.does_asset_exist(ASSETS + '/MI_StudySky_' + name) else ue.load_asset(ASSETS + '/MI_StudySky_' + name)
    mi.set_editor_property('parent', sky_mat)
    ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, 'Tint', lc(*P['dome']))
    db.save_loaded_asset(mi)
    for a in eas.get_all_level_actors():           # the sky dome lives in this level's own copy
        if a.get_actor_label() == 'Induction_OrbitalSky' and a.get_level() == les.get_current_level():
            a.static_mesh_component.set_material(0, mi)
    # Basin glow
    B = P['basin']
    if B:
        for i, (x, y) in enumerate(BASIN_PTS):
            for sgn in (1, -1):
                a = eas.spawn_actor_from_class(ue.PointLight, ue.Vector(x * sgn, y * sgn, B['z']))
                pc = a.point_light_component
                pc.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
                pc.set_editor_property('intensity', B['intensity'])
                pc.set_editor_property('attenuation_radius', B['radius'])
                pc.set_editor_property('light_color', ue.Color(B['color'][2], B['color'][1], B['color'][0], 255))
                pc.set_editor_property('cast_shadows', False)
                pc.set_editor_property('volumetric_scattering_intensity', B['scatter'])
                pc.set_editor_property('source_radius', 400.0)
                a.set_actor_label('Study_BasinGlow_%d_%s' % (i, 'A' if sgn > 0 else 'B'))
                a.set_folder_path(FOLDER)
    actor(ue.SkyLight).light_component.recapture_sky()


def build(names):
    rep = {}
    for name in names:
        path = MAPS + name
        if not db.does_asset_exist(path):
            assert db.duplicate_asset(BASE, path), 'duplicate failed'
            db.save_asset(path, only_if_is_dirty=False)
        assert les.load_level(path)
        apply(name)
        assert les.save_current_level()
        rep[name] = 'ok'
    return rep


if __name__ == '__main__' or True:
    try:
        what = globals().get('BUILD', [])
        res = {}
        if globals().get('BASELINE'):
            res['baseline'] = dump_baseline()
        if what:
            res['built'] = build(what)
        if globals().get('RETURN_TO'):
            les.load_level(globals()['RETURN_TO'])
        open(OUT, 'w').write('ok ' + json.dumps(res, default=str) + '\n' + '\n'.join(LOG))
    except Exception:
        import traceback
        open(OUT, 'w').write(traceback.format_exc() + '\n' + '\n'.join(LOG))
