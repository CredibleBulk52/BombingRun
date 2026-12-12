"""Builds M_BRSurface (world-aligned layered surface master, see surface_shader.hlsl) and its instances.

    runpy.run_path('Tools/Art/surface_materials.py', init_globals={'BUILD': ['master', 'instances']})
"""
import json
import unreal as ue

DIR = '/Game/BombingRun/Induction/Surfaces2'
MASTER = DIR + '/M_BRSurface'
HLSL = 'C:/Dev/BombingRun/Tools/Art/surface_shader.hlsl'
OUT = 'C:/Dev/BombingRun/Saved/proto_probe.txt'
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
MEL = ue.MaterialEditingLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
LOG = []

FAB = '/Game/Fab/Megascans/Surfaces/'
BRU = '/Game/SF_Brutalist_city/Textures/'
TEX = {
    'bru_wall1': (BRU + 'T_wall_tiled/T_brutalist_wall_01_D', BRU + 'T_wall_tiled/T_brutalist_wall_01_N', BRU + 'T_wall_tiled/T_brutalist_wall_01_AORM'),
    'bru_wall2': (BRU + 'T_wall_02/T_brutalist_wall_02_D', BRU + 'T_wall_02/T_brutalist_wall_02_N', BRU + 'T_wall_02/T_brutalist_wall_02_AORM'),
    'bru_floor1': (BRU + 'T_floor_01/T_brutalist_floor_01_D', BRU + 'T_floor_01/T_brutalist_floor_01_N', BRU + 'T_floor_01/T_brutalist_floor_01_AORM'),
    'bru_floor2': (BRU + 'T_floor_02/T_brutalist_floor_02_D', BRU + 'T_floor_02/T_brutalist_floor_03_N', BRU + 'T_floor_02/T_brutalist_floor_02_AORM'),
    'mega_conc': (FAB + 'Concrete_Floor_ucenbgdg/Raw/ucenbgdg_tier_0/Textures/T_ucenbgdg_8K_B', FAB + 'Concrete_Floor_ucenbgdg/Raw/ucenbgdg_tier_0/Textures/T_ucenbgdg_8K_N', FAB + 'Concrete_Floor_ucenbgdg/Raw/ucenbgdg_tier_0/Textures/T_ucenbgdg_8K_ORM'),
    'tread': (FAB + 'Metal_Tread_Plate_ukukfgmew/Raw/ukukfgmew_tier_0/Textures/T_ukukfgmew_8k_B', FAB + 'Metal_Tread_Plate_ukukfgmew/Raw/ukukfgmew_tier_0/Textures/T_ukukfgmew_8k_N', FAB + 'Metal_Tread_Plate_ukukfgmew/Raw/ukukfgmew_tier_0/Textures/T_ukukfgmew_8k_ORM'),
    'relay': ('/Game/BombingRun/Induction/Surfaces/T_RelayCast', '/Game/BombingRun/Induction/Surfaces/T_RelayCast_N', FAB + 'Concrete_Floor_ucenbgdg/Raw/ucenbgdg_tier_0/Textures/T_ucenbgdg_8K_ORM'),
    'sci_metal': ('/Game/SciFi_Cliff/Textures/T_Mask/T_white', '/Game/SciFi_Cliff/Textures/T_metal/T_metal_N', '/Game/SciFi_Cliff/Textures/T_metal/T_metal_AORM'),
}
DETAIL = '/Game/SF_Brutalist_city/Textures/T_detail_normal/T_detail_N'

SCALARS = {  # name: default
    'WallTile': 400.0, 'FloorTile': 300.0, 'DetailTile': 45.0, 'DetailStrength': 0.15, 'TopThreshold': 0.7,
    'MacroScale': 2400.0, 'MacroAmount': 0.07, 'RoughVar': 0.06, 'AntiTile': 1.0,
    'PanelW': 0.0, 'PanelH': 0.0, 'JointW': 1.6, 'JointDepth': 0.35, 'JointDark': 0.35, 'JointRough': 0.15,
    'PanelVar': 0.05, 'TieSpacing': 0.0, 'TieRadius': 1.3,
    'SlabW': 0.0, 'SlabH': 0.0, 'SlabJointW': 1.2, 'SlabVar': 0.05,
    'RoughMul': 1.0, 'RoughAdd': 0.0, 'MetalMul': 0.0, 'AOAmount': 0.6, 'NormalStrength': 1.0, 'GreenSign': 1.0,
    'ChRough': 1.0, 'ChMetal': 2.0, 'ChAO': 0.0, 'ORMGamma': 1.0, 'FaceProj': 1.0,
}
VECTORS = {'WallTint': (1, 1, 1), 'FloorTint': (1, 1, 1)}
TEXTURES = ['WallColor', 'WallNormal', 'WallORM', 'FloorColor', 'FloorNormal', 'FloorORM', 'DetailNormal']


def build_master():
    if db.does_asset_exist(MASTER):
        m = ue.load_asset(MASTER)
        MEL.delete_all_material_expressions(m)
    else:
        m = tools.create_asset('M_BRSurface', DIR, ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property('tangent_space_normal', False)
    cust = MEL.create_material_expression(m, ue.MaterialExpressionCustom, -400, 0)
    cust.set_editor_property('code', open(HLSL).read())
    cust.set_editor_property('description', 'BRSurface')
    cust.set_editor_property('output_type', ue.CustomMaterialOutputType.CMOT_FLOAT3)
    names = ['WP', 'WN'] + TEXTURES + list(SCALARS) + list(VECTORS)
    ins = []
    for n in names:
        ci = ue.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    cust.set_editor_property('inputs', ins)
    outs = []
    for n, t in (('NormalWS', ue.CustomMaterialOutputType.CMOT_FLOAT3), ('Rough', ue.CustomMaterialOutputType.CMOT_FLOAT1),
                 ('Metal', ue.CustomMaterialOutputType.CMOT_FLOAT1), ('AO', ue.CustomMaterialOutputType.CMOT_FLOAT1)):
        co = ue.CustomOutput()
        co.set_editor_property('output_name', n)
        co.set_editor_property('output_type', t)
        outs.append(co)
    cust.set_editor_property('additional_outputs', outs)
    y = 0
    wp = MEL.create_material_expression(m, ue.MaterialExpressionWorldPosition, -900, y)
    MEL.connect_material_expressions(wp, '', cust, 'WP')
    wn = MEL.create_material_expression(m, ue.MaterialExpressionVertexNormalWS, -900, y + 80)
    MEL.connect_material_expressions(wn, '', cust, 'WN')
    y = 200
    defaults = {'WallColor': TEX['bru_wall1'][0], 'WallNormal': TEX['bru_wall1'][1], 'WallORM': TEX['bru_wall1'][2],
                'FloorColor': TEX['bru_floor2'][0], 'FloorNormal': TEX['bru_floor2'][1], 'FloorORM': TEX['bru_floor2'][2],
                'DetailNormal': DETAIL}
    for n in TEXTURES:
        e = MEL.create_material_expression(m, ue.MaterialExpressionTextureObjectParameter, -900, y)
        e.set_editor_property('parameter_name', n)
        t = ue.load_asset(defaults[n])
        e.set_editor_property('texture', t)
        e.set_editor_property('sampler_type', ue.MaterialSamplerType.SAMPLERTYPE_NORMAL if 'Normal' in n else
                              (ue.MaterialSamplerType.SAMPLERTYPE_COLOR if 'Color' in n else ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
        MEL.connect_material_expressions(e, '', cust, n)
        y += 90
    for n, v in SCALARS.items():
        e = MEL.create_material_expression(m, ue.MaterialExpressionScalarParameter, -1200, y)
        e.set_editor_property('parameter_name', n)
        e.set_editor_property('default_value', v)
        MEL.connect_material_expressions(e, '', cust, n)
        y += 60
    for n, v in VECTORS.items():
        e = MEL.create_material_expression(m, ue.MaterialExpressionVectorParameter, -1200, y)
        e.set_editor_property('parameter_name', n)
        e.set_editor_property('default_value', ue.LinearColor(v[0], v[1], v[2], 1))
        MEL.connect_material_expressions(e, '', cust, n)
        y += 60
    MEL.connect_material_property(cust, '', ue.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(cust, 'NormalWS', ue.MaterialProperty.MP_NORMAL)
    MEL.connect_material_property(cust, 'Rough', ue.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(cust, 'Metal', ue.MaterialProperty.MP_METALLIC)
    MEL.connect_material_property(cust, 'AO', ue.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.recompile_material(m)
    db.save_loaded_asset(m)
    return 'built'


def make_mi(name, tex_wall=None, tex_floor=None, scalars=None, vectors=None):
    path = DIR + '/' + name
    mi = ue.load_asset(path) if db.does_asset_exist(path) else tools.create_asset(
        name, DIR, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', ue.load_asset(MASTER))
    MEL.clear_all_material_instance_parameters(mi)
    for prefix, key in (('Wall', tex_wall), ('Floor', tex_floor)):
        if key:
            c, n, r = TEX[key] if isinstance(key, str) else key
            MEL.set_material_instance_texture_parameter_value(mi, prefix + 'Color', ue.load_asset(c))
            MEL.set_material_instance_texture_parameter_value(mi, prefix + 'Normal', ue.load_asset(n))
            orm = ue.load_asset(r)
            MEL.set_material_instance_texture_parameter_value(mi, prefix + 'ORM', orm)
            if orm.get_editor_property('srgb'):
                MEL.set_material_instance_scalar_parameter_value(mi, 'ORMGamma', 1.0 / 2.2)
    for k, v in (scalars or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, ue.LinearColor(v[0], v[1], v[2], 1))
    MEL.update_material_instance(mi)
    db.save_loaded_asset(mi)
    return mi


# The surface library. Tints are linear multipliers on the photo textures.
CONC_JOINTS = dict(JointW=1.4, JointDepth=0.35, JointDark=0.3, JointRough=0.15, TieRadius=1.2)
LIBRARY = {
    # light architectural cast concrete: formwork pours 2.4 x 1.2 m, tie holes at 60 cm
    'MI_S2_CastLight': dict(tex_wall='relay', tex_floor='relay', scalars=dict(AOAmount=0.35, AntiTile=0, 
        WallTile=480, FloorTile=420, PanelW=0, PanelH=0, TieSpacing=60, PanelVar=0.045,
        SlabW=0, SlabH=0, SlabVar=0.04, MacroAmount=0.05, RoughAdd=0.02, DetailStrength=0.12, **CONC_JOINTS),
        vectors=dict(WallTint=(0.76, 0.79, 0.82), FloorTint=(0.85, 0.91, 1.0))),
    'MI_S2_FormConcrete': dict(tex_wall='bru_wall2', tex_floor='bru_floor2', scalars=dict(AOAmount=0.35, 
        WallTile=420, FloorTile=320, PanelW=300, PanelH=150, TieSpacing=75, PanelVar=0.05,
        SlabW=300, SlabH=300, SlabVar=0.04, MacroAmount=0.05, **CONC_JOINTS),
        vectors=dict(WallTint=(0.55, 0.65, 0.72), FloorTint=(0.53, 0.59, 0.64))),
    'MI_S2_CourseConcrete': dict(tex_wall='bru_wall1', tex_floor='bru_floor2', scalars=dict(AOAmount=0.35, 
        WallTile=480, FloorTile=320, PanelW=150, PanelH=75, JointW=1.0, JointDepth=0.3, JointDark=0.25,
        PanelVar=0.04, SlabW=300, SlabH=300, SlabVar=0.04, MacroAmount=0.05),
        vectors=dict(WallTint=(0.40, 0.49, 0.57), FloorTint=(0.53, 0.59, 0.64))),
    'MI_S2_Graphite': dict(tex_wall='bru_wall1', tex_floor='bru_floor2', scalars=dict(AOAmount=0.35, 
        WallTile=440, FloorTile=320, PanelW=300, PanelH=150, PanelVar=0.06, JointW=1.4, JointDepth=0.3,
        JointDark=0.22, SlabW=300, SlabH=300, SlabVar=0.04, MacroAmount=0.04),
        vectors=dict(WallTint=(0.15, 0.20, 0.26), FloorTint=(0.53, 0.59, 0.64))),
    # midfield court: three slab modules so the field reads as laid, not textured
    'MI_S2_CourtA': dict(tex_wall='relay', tex_floor='relay', scalars=dict(AOAmount=0.35, AntiTile=0, 
        WallTile=480, FloorTile=470, PanelW=0, PanelH=0, SlabW=0, SlabH=0, SlabJointW=1.0, SlabVar=0.05,
        PanelVar=0.04, MacroAmount=0.05, **CONC_JOINTS),
        vectors=dict(WallTint=(0.8, 0.84, 0.88), FloorTint=(0.8, 0.84, 0.88))),
    'MI_S2_CourtB': dict(tex_wall='relay', tex_floor='relay', scalars=dict(AOAmount=0.35, AntiTile=0, 
        WallTile=480, FloorTile=470, PanelW=0, PanelH=0, SlabW=0, SlabH=0, SlabJointW=1.0, SlabVar=0.05,
        PanelVar=0.04, MacroAmount=0.05, **CONC_JOINTS),
        vectors=dict(WallTint=(0.76, 0.8, 0.85), FloorTint=(0.76, 0.8, 0.85))),
    'MI_S2_CourtC': dict(tex_wall='relay', tex_floor='relay', scalars=dict(AOAmount=0.35, AntiTile=0, 
        WallTile=480, FloorTile=470, PanelW=0, PanelH=0, SlabW=0, SlabH=0, SlabJointW=0.9, SlabVar=0.045,
        PanelVar=0.04, MacroAmount=0.05, **CONC_JOINTS),
        vectors=dict(WallTint=(0.86, 0.88, 0.9), FloorTint=(0.86, 0.88, 0.9))),
    # tower core: painted steel plate cladding, 1.5 x 3 m plates
    'MI_S2_TowerPlate': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(RoughVar=0.05, 
        WallTile=300, FloorTile=300, PanelW=150, PanelH=300, JointW=1.2, JointDepth=0.5, JointDark=0.45,
        JointRough=0.1, PanelVar=0.035, SlabW=150, SlabH=150, RoughMul=0.35, RoughAdd=0.42, NormalStrength=0.8,
        MacroAmount=0.03, AOAmount=0.5, DetailStrength=0.08),
        vectors=dict(WallTint=(0.13, 0.15, 0.185), FloorTint=(0.13, 0.15, 0.185))),
    # pass 2: structural steel (gantry knees, trusses, receiver frames) in place of the worn Foundry_Trim,
    # a clean mid-grey paint that reads against both the blue-black trim steel and the sky
    'MI_S2_Structural': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.45, RoughAdd=0.22, MacroAmount=0.04, RoughVar=0.08,
        NormalStrength=0.9, DetailStrength=0.1, AOAmount=0.5),
        vectors=dict(WallTint=(0.15, 0.155, 0.165), FloorTint=(0.15, 0.155, 0.165))),
    # pass 2: plate cladding on authored meshes in place of the ribbed Foundry_Cladding photo texture
    'MI_S2_Cladding': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=300, FloorTile=300, RoughMul=0.35, RoughAdd=0.45, MacroAmount=0.04, RoughVar=0.06,
        NormalStrength=0.8, DetailStrength=0.08, AOAmount=0.5),
        vectors=dict(WallTint=(0.3, 0.32, 0.355), FloorTint=(0.3, 0.32, 0.355))),
    # painted structural steel and trims. Roughness and tint match the approved originals (about 0.4):
    # an earlier rougher setting read as grey haze under the sky light and flattened the two-tone design.
    'MI_S2_SteelDark': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.45, RoughAdd=0.16, MacroAmount=0.03, RoughVar=0.08,
        NormalStrength=0.9, DetailStrength=0.1, AOAmount=0.5),
        vectors=dict(WallTint=(0.05, 0.056, 0.064), FloorTint=(0.05, 0.056, 0.064))),
    'MI_S2_SteelLight': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.45, RoughAdd=0.2, MacroAmount=0.03, RoughVar=0.08,
        NormalStrength=0.9, DetailStrength=0.1, AOAmount=0.5),
        vectors=dict(WallTint=(0.27, 0.28, 0.29), FloorTint=(0.27, 0.28, 0.29))),
    'MI_S2_Ink': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.45, RoughAdd=0.19, MacroAmount=0.03, RoughVar=0.08,
        NormalStrength=0.9, DetailStrength=0.1, AOAmount=0.5),
        vectors=dict(WallTint=(0.009, 0.014, 0.019), FloorTint=(0.009, 0.014, 0.019))),
    'MI_S2_Cobalt': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.15, RoughAdd=0.38, MacroAmount=0.03, RoughVar=0.05,
        NormalStrength=0.5, DetailStrength=0.04, AOAmount=0.5),
        vectors=dict(WallTint=(0.03, 0.12, 0.3), FloorTint=(0.03, 0.12, 0.3))),
    'MI_S2_Bone': dict(tex_wall='sci_metal', tex_floor='sci_metal', scalars=dict(
        WallTile=220, FloorTile=220, RoughMul=0.15, RoughAdd=0.48, MacroAmount=0.03, RoughVar=0.05,
        NormalStrength=0.5, DetailStrength=0.04, AOAmount=0.5),
        vectors=dict(WallTint=(0.62, 0.61, 0.55), FloorTint=(0.62, 0.61, 0.55))),
}

# Authored meshes (the hand-built SM_* pieces) already carry their own panel breaks and many of
# their faces lean a few degrees, which skews a world-space joint grid into stray diagonals.
# They get a grid-free twin; the generic Cube blocks keep the procedural joints.
GRID_FREE = {}
for _n, _spec in list(LIBRARY.items()):
    _sc = _spec.get('scalars', {})
    if _n != 'MI_S2_TowerPlate' and any(_sc.get(k, 0) for k in ('PanelW', 'PanelH', 'SlabW', 'SlabH')):  # tower plating reads well gridded
        _twin = dict(_spec)
        _twin['scalars'] = dict(_sc, PanelW=0, PanelH=0, SlabW=0, SlabH=0)
        LIBRARY[_n + '_Authored'] = _twin
        GRID_FREE[_n] = _n + '_Authored'
GRID_MESHES = ('Cube', 'Cylinder')

# old material name -> new instance (applied as overrides on this level's actors only)
REMAP = {
    'MI_FacadeCast': 'MI_S2_CastLight', 'MI_RelayCast': 'MI_S2_CastLight',
    'MI_FormConcrete': 'MI_S2_FormConcrete', 'MI_CourseConcrete': 'MI_S2_CourseConcrete',
    'MI_GraphiteConcrete': 'MI_S2_Graphite',
    'MI_CourtCastA': 'MI_S2_CourtA', 'MI_CourtCastB': 'MI_S2_CourtB', 'MI_CourtCastC': 'MI_S2_CourtC',
    'MI_TowerSkin': 'MI_S2_TowerPlate',
    'MI_FacadeSteel': 'MI_S2_SteelDark', 'MI_FacadeSteelLight': 'MI_S2_SteelLight', 'MI_Ink': 'MI_S2_Ink',
    'MI_Cobalt': 'MI_S2_Cobalt', 'MI_Bone': 'MI_S2_Bone',
}
# pass 2: older Foundry materials still on hand-built meshes. Cube gameplay blocks keep theirs.
REMAP2 = {'MI_Foundry_Trim': 'MI_S2_Structural', 'MI_Foundry_Cladding': 'MI_S2_Cladding'}

if __name__ == '__main__' or True:
    try:
        res = {}
        for b in globals().get('BUILD', []):
            if b == 'master':
                res['master'] = build_master()
        todo = dict(LIBRARY) if 'instances' in globals().get('BUILD', []) else {}
        todo = {k: v for k, v in todo.items() if not globals().get('ONLY') or k in globals()['ONLY']}
        for name, spec in todo.items():
            make_mi(name, **spec)
            res[name] = 'ok'
        open(OUT, 'w').write('ok ' + json.dumps(res) + '\n' + '\n'.join(LOG))
    except Exception:
        import traceback
        open(OUT, 'w').write(traceback.format_exc() + '\n' + '\n'.join(LOG))
