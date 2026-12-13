"""Blue thermal basin. Editor Python, one study asset or map stage per call."""
import runpy
from pathlib import Path
import unreal as u

here=Path(__file__).resolve().parent
kit=runpy.run_path(str(here.parent/'Conduits/build.py'))
lc,F,core,ed,le,db=[kit[k] for k in ('lc','F','core','ed','le','db')]
live=kit['live']
lab='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_BasinFX'
dest='/Game/BombingRun/Induction/BasinFX/'
base='/Game/BombingRun/Induction/'
F['_material'].__globals__['MAT_DIR']=dest.rstrip('/')
mel=u.MaterialEditingLibrary
mp=u.MaterialProperty
ct=u.CustomMaterialOutputType
load=core['load']
flow=base+'Collector/T_Kiln_Flow'
vents=base+'Collector/SM_Kiln_Vents'
grates={'Oxide':('M_Basin_Oxide','Collector/M_Kiln_Oxide'),
        'Steel':('MI_Basin_Black','Surfaces2/MI_S2_SteelDark'),
        'Light':('MI_Basin_Bright','Surfaces2/MI_S2_SteelLight')}

def actors(study=False):
    assert lc['world']==lab or (not study and lc['world']==live)
    assert le.get_current_level().get_outer()==lc['w'] and not le.is_in_play_in_editor()
    assert not u.MultiUserClientStatics.get_multi_user_session_info().valid
    d=core['own']()
    for k,(name,origin,*_) in kit['banks'].items():
        assert d[name].static_mesh_component.static_mesh==load(kit['target'](k))
        assert d[name].get_actor_location().to_tuple()==origin
    a=d['Kiln_Vents']
    assert a.get_actor_location().to_tuple()==(12550.,0.,-900.) and not a.get_actor_enable_collision()
    assert str(a.static_mesh_component.get_collision_profile_name())=='NoCollision'
    return d

def save(m):
    mel.recompile_material(m)
    assert db.save_loaded_asset(m,False)
    return m.get_name()

def extra(node,fields):
    outputs=[]
    for name,typ in fields:
        o=u.CustomOutput()
        o.set_editor_property('output_name',name)
        o.set_editor_property('output_type',typ)
        outputs.append(o)
    node.set_editor_property('additional_outputs',outputs)

def connect(node,prop,out=''):
    assert mel.connect_material_property(node,out,prop),(out,prop)

def wire(m,node,pins):
    for i,(name,v) in enumerate(pins.items()):
        x,y=-720,-500+i*147
        if isinstance(v,tuple):
            tex,kind=v
            e=F['_expr'](m,u.MaterialExpressionTextureObject,x,y)
            e.set_editor_property('texture',load(tex))
            e.set_editor_property('sampler_type',getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
        elif isinstance(v,float):
            e=F['_scalar'](m,name,v,x,y)
        else:e=F['_expr'](m,v,x,y)
        F['_wire'](e,node,name)

def guard_panel_math(m):
    # These steel instances disable panel seams with zero sizes. Keep
    # speculative divisions finite on compilers which flatten the branches.
    n=mel.get_material_property_input_node(m,mp.MP_NORMAL)
    code=n.get_editor_property('code')
    code=code.replace('uv / cellSize;', 'uv / max(cellSize,1.);')
    code=code.replace('/ TieSpacing)', '/ max(TieSpacing,1.))')
    for axis in ('T','B'):
        v=f'{axis} - N * dot({axis}, N)'
        code=code.replace(f'normalize({v})',f'({v}) * rsqrt(max(1.e-10,dot({v},{v})))')
    n.set_editor_property('code',code)

def steel(oxide=False,update=False):
    actors(True)
    src=base+('Collector/M_Kiln_Oxide' if oxide else 'Surfaces2/M_BRSurface')
    path=dest+('M_Basin_Oxide' if oxide else 'M_Basin_Steel')
    code=(here/'temper.hlsl').read_text()
    if oxide:
        code=code.replace('return steel;', '''float3 micro = UnpackNormalMap(Texture2DSample(Brush,BrushSampler,grainUV)).xyz;
DetailOut=normalize(lerp(float3(0,0,1),micro,.60*mask));
return steel;''')
    if db.does_asset_exist(path):
        assert update
        m=load(path)
        if not oxide:guard_panel_math(m)
        node=mel.get_material_property_input_node(m,mp.MP_EMISSIVE_COLOR)
        if node:
            assert str(node.get_editor_property('desc'))=='Thermal temper'
            node.set_editor_property('code',code)
            return save(m)
    else:
        m=db.duplicate_asset(src,path)
        if not oxide:guard_panel_math(m)
    pins=dict(P=u.MaterialExpressionWorldPosition,T=u.MaterialExpressionTime,Fx=(flow,'MASKS'),
              Pits=('/Game/MetalMat/Textures/T_Metal2_Roughness','MASKS'),Heat=.05 if oxide else 1.)  # oxide default lowered from 1.0 (2026-12-13)
    fields=[('Glow',ct.CMOT_FLOAT3),('RoughOut',ct.CMOT_FLOAT1)]
    if oxide:
        pins['Brush']=('/Game/MetalMat/Textures/T_Metal2_Normal','NORMAL')
        fields.append(('DetailOut',ct.CMOT_FLOAT3))
    node=F['_custom'](m,code,['Original','RoughIn']+list(pins),ct.CMOT_FLOAT3,-230,400)
    node.set_editor_property('desc','Thermal temper')
    extra(node,fields)
    for prop,name in [(mp.MP_BASE_COLOR,'Original'),(mp.MP_ROUGHNESS,'RoughIn')]:
        e=mel.get_material_property_input_node(m,prop)
        pin=mel.get_material_property_input_node_output_name(m,prop)
        assert mel.connect_material_expressions(e,pin,node,name),(name,pin)
    wire(m,node,pins)
    connect(node,mp.MP_BASE_COLOR)
    connect(node,mp.MP_ROUGHNESS,'RoughOut')
    connect(node,mp.MP_EMISSIVE_COLOR,'Glow')
    if oxide:connect(node,mp.MP_NORMAL,'DetailOut')
    return save(m)

def instances():
    actors(True)
    for slot in ('Steel','Light'):
        name,src=grates[slot]
        mi=load(dest+name) if db.does_asset_exist(dest+name) else db.duplicate_asset(base+src,dest+name)
        mi.set_editor_property('parent',load(dest+'M_Basin_Steel'))
        assert mel.set_material_instance_scalar_parameter_value(mi,'Heat',.06 if slot=='Steel' else .05)  # was .88/.72: a noise field glowing on the slats read as blocky pixels (2026-12-13)
        mel.update_material_instance(mi)
        assert db.save_loaded_asset(mi,False)
    return True

def grate(restore=False):
    d=actors()
    for name,*_ in kit['banks'].values():
        a=d[name]
        c=a.static_mesh_component
        a.modify()
        c.modify()
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            key=str(slot.material_slot_name)
            if key not in grates:continue
            n,src=grates[key]
            assert c.get_material(i) in (load(base+src),load(dest+n))
            c.set_material(i,None if restore else load(dest+n))
    assert le.save_current_level()
    return True

def air(update=False):
    actors(True)
    m,new=F['_material']('M_Basin_Air',update)
    if not new:return m.get_name()
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    m.set_editor_property('refraction_method',u.RefractionMode.RM_2D_OFFSET)
    pins=dict(P=u.MaterialExpressionWorldPosition,Camera=u.MaterialExpressionCameraPositionWS,
              PixelZ=u.MaterialExpressionPixelDepth,SceneZ=u.MaterialExpressionSceneDepth,
              T=u.MaterialExpressionTime,Cloud=('/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape128','MASKS'),
              Vapor=1.,Shimmer=.006)
    node=F['_custom'](m,(here/'air.hlsl').read_text(),list(pins),ct.CMOT_FLOAT3,-250,0)
    extra(node,[('Amount',ct.CMOT_FLOAT1),('Offset',ct.CMOT_FLOAT2)])
    wire(m,node,pins)
    connect(node,mp.MP_EMISSIVE_COLOR)
    connect(node,mp.MP_OPACITY,'Amount')
    connect(node,mp.MP_REFRACTION,'Offset')
    return save(m)

def volume():
    actors(True)
    path=dest+'SM_Basin_Air'
    assert not db.does_asset_exist(path)
    a=core['A']('Air',(10550,0,-900))
    # Preserve the existing spark cards at their original local coordinates.
    lc['s']['function']('InductionCore/collector.py','plume',core)(a)
    del a.parts['Vapour']
    a.box('Air',7240,11860,-2620,2620,-1300,-468)
    mats={'Cinders':load(base+'Collector/M_Kiln_Cinders'),'Air':load(dest+'M_Basin_Air')}
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
        enable_recompute_normals=False,enable_recompute_tangents=True)
    mesh=lc['fit']['buffers'](u,a)
    sm,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
    assert sm and status==u.GeometryScriptOutcomePins.SUCCESS
    sm.set_editor_property('static_materials',[u.StaticMaterial(material_interface=mats[k],material_slot_name=k) for k in a.parts])
    sm.set_editor_property('has_navigation_data',False)
    assert db.save_loaded_asset(sm,False)
    return sm.get_num_triangles(0)

def vapour(restore=False):
    a=actors()['Kiln_Vents']
    c=a.static_mesh_component
    original,new=load(vents),load(dest+'SM_Basin_Air')
    assert c.static_mesh in (original,new) and not any(c.get_editor_property('override_materials'))
    a.modify()
    c.modify()
    if c.static_mesh!=(original if restore else new):
        assert c.set_static_mesh(original if restore else new)
    assert le.save_current_level()
    return c.static_mesh.get_name()

def verify():
    d=actors()
    c=d['Kiln_Vents'].static_mesh_component
    assert c.static_mesh==load(dest+'SM_Basin_Air') and not c.get_editor_property('cast_shadow')
    assert [m.get_name() for m in c.get_materials()]==['M_Kiln_Cinders','M_Basin_Air']
    air_mat=load(dest+'M_Basin_Air')
    assert air_mat.get_editor_property('refraction_method')==u.RefractionMode.RM_2D_OFFSET
    assert mel.get_material_property_input_node(air_mat,mp.MP_REFRACTION)
    for name,*_ in kit['banks'].values():
        c=d[name].static_mesh_component
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            key=str(slot.material_slot_name)
            expected=load(dest+grates[key][0]) if key in grates else slot.material_interface
            assert c.get_material(i)==expected,(name,key)
    if lc['world']==live:
        return kit['verify']()
    return True
