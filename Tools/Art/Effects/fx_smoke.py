# Stack smoke: NS_BR_StackSmoke, a tuned copy of Epic's Niagara Fluids 3D gas template
# (/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Smoke). It is a real volumetric gas
# simulation on a 3D grid, so the plume billows and shears differently every second and reads as
# solid volume from every angle (no camera-facing cards, no looping flipbook).
#
#   fs = {}; exec(open(r'C:/Dev/BombingRun/Tools/Art/Effects/fx_smoke.py').read(), fs)
#   await fs['build'](call_tool)
import json
import unreal

SRC = '/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Smoke'
DIR = '/Game/BombingRun/Induction/Effects'
NAME = 'NS_BR_StackSmoke'
SYS = DIR + '/' + NAME + '.' + NAME
NF = r'C:/Dev/BombingRun/Tools/Art/Effects/nfx.py'

# grid box in cm (x, y, z); the actor sits at the centre of the box FLOOR (template pivot), the source just above it
SIZE = (900, 900, 2400)
EMIT = (0, 0, 60)
RES = 160
# Detail. The first pass was blocky: 128 cells over a 38 m plume is 30 cm voxels, drawn with lighting at
# half resolution. Now the sim runs at 160, the render grid is upsampled 2x from it (cheaper than a 2x sim),
# the volume ray-marches at half step with full-resolution lighting, and density is gentler so the
# edges feather instead of ending in hard voxel steps.
ATTR_MULT = 2
VOLUME = {'StepFactor': 0.5, 'LightingDownsampleFactor': 1, 'ShadowStepFactor': 1}

E = 'Grid3D_Gas_Master_Emitter'
# smoke, not fire: no black-body glow, neutral grey soot, denser so it reads at range. Niagara binds
# Smoke Color onto the material, so the material instance's own Smoke Color is not used.
LOOK = [
    (E, 'EmitterSpawnScript', 'Grid3D_Gas_InitializeMaterialControls', 'Render Temperature', ('enum', 'None')),
    (E, 'EmitterUpdateScript', 'Grid3D_Gas_MaterialControls', 'Smoke Color', ('col', (0.62, 0.62, 0.66, 1.0))),
    (E, 'EmitterUpdateScript', 'Grid3D_Gas_MaterialControls', 'Density Gain', ('float', 0.75)),
    (E, 'EmitterSpawnScript', 'Grid3D_Gas_QualityOverrides', 'Attribute Resolution Multiplier', ('float', float(ATTR_MULT))),
    (E, 'EmitterUpdateScript', 'Grid3D_Gas_MaterialControls', 'Density Albedo', ('float', 0.7)),
]

# simulation stages (index into the emitter's stage list, see the template)
SRC_ST, FORCE_ST, ADVECT_ST = 10, 9, 15
SIM = [
    # source at the stack mouth: neutral grey (the template tints each puff a random hue), a real
    # exhaust push upward, hotter so buoyancy keeps lifting it
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'Color', ('col', (0.5, 0.5, 0.5, 1.0))),
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'AdjustHue', ('bool', False)),
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'Emit Radius', ('float', 140.0)),
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'Density', ('float', 14.0)),
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'Temperature', ('float', 45.0)),
    (E, SRC_ST, 'Grid3D_Gas_SphereSource', 'Velocity', ('vec', (0.0, 0.0, 320.0))),
    (E, FORCE_ST, 'Grid3D_Gas_Buoyancy', 'TemperatureBuoyancy', ('float', 0.35)),
    # template default is off; on, it curls the finer grid into stringy noodles
    (E, FORCE_ST, 'Grid3D_VorticityConfinementForce', 'Calculate Vorticity Confinement', ('bool', False)),
    (E, FORCE_ST, 'Grid3D_SmallScaleForce', 'Gain', ('float', 90.0)),
    # long-lived plume: slow density fade so it climbs the whole box and thins out at the top
    (E, ADVECT_ST, 'Grid3D_Advect_FluidAttribute', 'Dissipation Rate Density', ('float', 0.06)),
    (E, ADVECT_ST, 'Grid3D_Advect_FluidAttribute', 'Subtraction Amount Density', ('float', 0.003)),
    (E, ADVECT_ST, 'Grid3D_Advect_FluidAttribute', 'Dissipation Rate Temperature', ('float', 0.45)),
]
# Volume material. The plume is lit almost only by the low orange sun (the volume gets little sky
# light), so a neutral grey reads as rust. A cool, slightly blue tint brings it back to grey smoke.
MI = 'MI_BR_StackSmoke'
MI_PARENT = DIR + '/M_BR_SmokeVolume'
# Heterogeneous volumes get no sky light, so shadowed smoke goes black and lit smoke takes the pure
# colour of the orange sun. M_BR_SmokeVolume is Epic's M_3DGas_Base plus one term: emissive +=
# albedo * extinction * AmbientSky, a stand-in for the dusk sky lighting the plume from all sides.
MAT_SRC = '/NiagaraFluids/Materials/Grid3D/M_3DGas_Base'
AMBIENT = (0.020, 0.024, 0.040, 0.0)
MI_VEC = {'AmbientSky': AMBIENT}
MI_SCALAR = {'Albedo': 0.85}
STAGE = SYS + ':' + E + '.NiagaraSimulationStageGeneric_10_%d'


def _uv(nf, name, t, val):
    keys = {'vec': 'xyz', 'pos': 'xyz', 'col': 'rgba'}
    v = dict(zip(keys[t], val)) if t in keys else {'value': val}
    return {'name': name, 'type': nf['tdef'](t), 'defaultValue': {'struct': {'refPath': nf['TYPEDEF'][t]}, 'value': v}}


def make_volume_material():
    mel = unreal.MaterialEditingLibrary
    eal = unreal.EditorAssetLibrary
    eal.duplicate_asset(MAT_SRC, MI_PARENT)
    m = unreal.load_asset(MI_PARENT)
    MP = unreal.MaterialProperty
    emis = mel.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    alb = mel.get_material_property_input_node(m, MP.MP_BASE_COLOR)
    ext = mel.get_material_property_input_node(m, MP.MP_SUBSURFACE_COLOR)
    x0, y0 = emis.get_editor_property('material_expression_editor_x') + 300, emis.get_editor_property('material_expression_editor_y')
    amb = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x0, y0 + 260)
    amb.set_editor_property('parameter_name', 'AmbientSky')
    amb.set_editor_property('default_value', unreal.LinearColor(*AMBIENT))
    m1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, x0 + 200, y0 + 160)
    mel.connect_material_expressions(alb, '', m1, 'A')
    mel.connect_material_expressions(ext, '', m1, 'B')
    m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, x0 + 400, y0 + 200)
    mel.connect_material_expressions(m1, '', m2, 'A')
    mel.connect_material_expressions(amb, 'RGB', m2, 'B')
    add = mel.create_material_expression(m, unreal.MaterialExpressionAdd, x0 + 600, y0)
    mel.connect_material_expressions(emis, '', add, 'A')
    mel.connect_material_expressions(m2, '', add, 'B')
    mel.connect_material_property(add, '', MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_asset(MI_PARENT)


async def build(call_tool, fresh=True):
    nf = {}
    exec(open(NF).read(), nf)
    T = nf['T']
    eal = unreal.EditorAssetLibrary
    if fresh:
        if eal.does_asset_exist(DIR + '/' + NAME):
            eal.delete_asset(DIR + '/' + NAME)
        eal.duplicate_asset(SRC, DIR + '/' + NAME)
    # keep each template variable's own type, only change the defaults
    want = {'User.WorldSpaceSize': dict(zip('xyz', SIZE)), 'User.Emit Position': dict(zip('xyz', EMIT)),
            'User.ResolutionMaxAxis': {'value': RES}, 'User.DrawBounds': {'value': 0}}
    cur = nf['_j'](await call_tool(T + 'GetUserVariables', system={'refPath': SYS}))
    cur = cur.get('userVariables', cur) if isinstance(cur, dict) else cur
    add = []
    for u in cur:
        if u['name'] in want:
            add.append({'name': u['name'], 'type': u['type'],
                        'defaultValue': {'struct': u['defaultValue']['struct'], 'value': want[u['name']]}})
    r = [await call_tool(T + 'AddUserVariables', system={'refPath': SYS}, variablesToAdd=add)]
    base_ref = nf['ref']

    def ref(sys_path, emitter=None, script=None, module=None, inputs=None, renderer=-1):
        if isinstance(script, int):   # simulation stage by index
            d = base_ref(sys_path, emitter, None, module, inputs, renderer)
            d['simulationStage'] = {'refPath': STAGE % script}
            return d
        return base_ref(sys_path, emitter, script, module, inputs, renderer)
    nf['ref'] = ref
    for em, sc, mod, inp, val in LOOK + SIM:
        try:
            await nf['setin'](call_tool, SYS, em, sc, mod, [inp], val)
            r.append((inp, 'ok'))
        except Exception as e:
            r.append((inp, str(e)[:200]))
    # own material instance on the volume renderer (index 1)
    mel = unreal.MaterialEditingLibrary
    if not eal.does_asset_exist(MI_PARENT):
        make_volume_material()
    if not eal.does_asset_exist(DIR + '/' + MI):
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            MI, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi = unreal.load_asset(DIR + '/' + MI)
    mel.set_material_instance_parent(mi, unreal.load_asset(MI_PARENT))
    for k, v in MI_VEC.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    for k, v in MI_SCALAR.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    eal.save_asset(DIR + '/' + MI)
    try:
        props = dict(VOLUME, Material={'refPath': DIR + '/' + MI + '.' + MI})
        await call_tool(T + 'SetRendererData', rendererRef=nf['ref'](SYS, E, renderer=1),
                        rendererData={'propertyValues': json.dumps(props)})
        r.append(('material', 'ok'))
    except Exception as e:
        r.append(('material', str(e)[:300]))
    eal.save_asset(DIR + '/' + NAME)
    return r
