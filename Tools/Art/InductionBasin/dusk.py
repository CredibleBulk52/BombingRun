"""Induction exterior. Use only on the VolcanicDusk duplicate. Distances are metres."""
import unreal as u
import math, runpy
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
OUT='/Game/BombingRun/Induction/Dusk'
MAP='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_VolcanicDusk'
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
les=u.get_editor_subsystem(u.LevelEditorSubsystem)
db=u.get_editor_subsystem(u.EditorAssetSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split('.')[0]==MAP and not les.is_in_play_in_editor()
assert {l.get_path_name().split('.')[0] for l in u.EditorLevelUtils.get_levels(world)}=={MAP,MAP+'_Art'}
assert les.get_current_level().get_outer()==world
A={a.get_actor_label():a for a in ed.get_all_level_actors()}
b=SimpleNamespace(**runpy.run_path(str(HERE/'basin.py')))
api=u.MaterialEditingLibrary
def prop(c,**fields):
    c.modify()
    for k,v in fields.items(): c.set_editor_property(k,v)
def asset(p):
    m=u.load_asset(p)
    if not m: raise RuntimeError(p)
    return m
def save(m):
    assert m and db.save_loaded_asset(m,False)
    return m
def actor(n,folder,kind=u.StaticMeshActor):
    label='Dusk_'+n
    a=A.get(label)
    if not a:
        a=ed.spawn_actor_from_class(kind,u.Vector(0,0,0))
        assert a
        a.set_actor_label(label)
        a.set_folder_path('Induction/Dusk/'+folder)
        A[label]=a
    a.modify()
    return a
def put(n,group,sm,xyz=(0,0,0),scale=(1,1,1),yaw=0,solid=False,shadows=False,material=None):
    a=actor(n,group)
    c=a.static_mesh_component
    c.modify()
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(sm)
    a.set_actor_location_and_rotation(u.Vector(*(100*v for v in xyz)),u.Rotator(yaw=yaw),False,True)
    a.set_actor_scale3d(u.Vector(*scale))
    c.set_mobility(u.ComponentMobility.STATIC)
    a.set_actor_enable_collision(solid)
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    c.set_cast_shadow(shadows)
    if material: c.set_material(0,material)
    return a
def drop(n):
    if n in A:
        assert ed.destroy_actor(A.pop(n))
def sky(alt=9,az=76,lux=8,fill=1.32,coverage=-.19,density=.009):
    path=OUT+'/MI_DuskCloud'
    mi=asset(path) if db.does_asset_exist(path) else db.duplicate_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst',path)
    assert mi
    for k,v in [('Cloud_GlobalCoverage',coverage),('Cloud_GlobalDensity',density),('Layout_CloudGlobalScale',175)]:
        assert api.set_material_instance_scalar_parameter_value(mi,k,v)
    save(mi)
    cl=actor('TradeWinds','Sky',u.VolumetricCloud).root_component
    prop(cl,material=mi,layer_bottom_altitude=1.45,layer_height=4.5,view_sample_count_scale=1.35)
    drop('Induction_OrbitalSky')
    sun=A['Sun']
    sun.modify()
    sun.set_actor_rotation(u.Rotator(pitch=-alt,yaw=az),False)
    # Use the level's existing exposure and calibrated interior luminance.
    prop(sun.root_component,intensity=lux,use_temperature=False,temperature=6000,cast_cloud_shadows=True,light_source_angle=1.5)
    prop(A['SkyLight'].root_component,intensity=fill)
    prop(A['HeightFog'].root_component,fog_density=.022,fog_height_falloff=.135,start_distance=3200.,
          fog_inscattering_luminance=u.LinearColor(.125,.155,.24,1),fog_max_opacity=.88,
          enable_volumetric_fog=True,volumetric_fog_extinction_scale=.55,volumetric_fog_distance=12500.)
    return str(cl.material)
def ranges():
    lib=runpy.run_path(str(HERE/'stage.py'))
    terrain=lib['terrain']
    terrain.__globals__['OUTPUT']=OUT
    rows=b.build()
    ns=b.normals(rows)
    for key in b.BANDS:
        path=OUT+'/SM_Basin'+key
        sm=asset(path) if db.does_asset_exist(path) else save(terrain(u,b,rows,ns,key,asset(lib['ROCK'])))
        put(key,'Geology',sm)
    return [A['Dusk_'+k].get_actor_bounds(False)[1].z for k in b.BANDS]

def center(n,folder,role,x,y,foot,width,depth,height,yaw=0,solid=False):
    sm=asset(b.ASSETS.get(role,role))
    box=sm.get_bounding_box()
    lo,hi=box.min,box.max
    scale=(100*width/(hi.x-lo.x),100*depth/(hi.y-lo.y),100*height/(hi.z-lo.z))
    a=math.radians(yaw)
    dx,dy=scale[0]*(hi.x+lo.x)/200,scale[1]*(hi.y+lo.y)/200
    return put(n,folder,sm,(x-dx*math.cos(a)+dy*math.sin(a),y-dx*math.sin(a)-dy*math.cos(a),foot-scale[2]*lo.z/100),scale,yaw,solid,solid)
def geology():
    # Paired quarry faces follow the rear wall and turn back in steps just outside the roof.
    # Coordinates relative to Blue. Rotate by 180 degrees for the Red run.
    clear_old_scenery()
    beds=[('shelf',174,-46,49,49,41,-4),('column',171,-11,43,46,52,3),
          ('shelf',177,20,51,54,39,172),('column',173,52,45,48,60,-7),
          ('column',206,-40,59,64,81,16),('shelf',214,18,72,82,69,41),
          ('column',217,64,56,71,88,-23),
          ('shelf',134,-82,41,46,33,-4),('column',108,-86,35,45,27,9),
          ('column',134,85,39,48,41,3),('shelf',105,88,43,51,26,-9),
          ('shelf',78,98,32,48,10,16),('column',81,-103,38,53,14,-12),
          ('column',163,-108,68,60,65,-14),('shelf',144,128,72,73,49,32)]
    for i,(role,x,y,w,d,top,yaw) in enumerate(beds):
        for sign,team in [(1,'B'),(-1,'R')]:
            a=center(team+'_Cut_%02d'%i,'Excavation',role,x*sign,y*sign,-44,w,d,top+44,yaw+(180 if sign<0 else 0),True)
            p,e=a.get_actor_bounds(False)
            assert abs(p.x)-e.x>14600 or abs(p.y)-e.y>5750,(i,p,e)
    for i,(role,x,y,w,d,top,yaw) in enumerate([
       ('column',-37,-178,54,66,36,51),('shelf',4,-188,68,83,18,17),('column',-69,-200,46,69,48,35),
       ('shelf',-113,-171,52,70,23,72),('shelf',69,-184,75,72,39,-31),
       ('column',-90,170,58,80,40,25),('shelf',-42,184,75,89,16,40),('column',67,199,56,84,31,23),
       ('column',185,207,94,108,73,59),('shelf',258,-130,106,98,79,11),('column',-257,81,93,111,102,-22)]):
        center('Dike_%02d'%i,'Geology',role,x,y,-52,w,d,top+52,yaw)
    for role,x,y,yaw,s,embed in b.PLANT:
        mesh=asset(b.ASSETS[role])
        box=mesh.get_bounding_box()
        v=box.max-box.min
        center('Plant_'+role+str(abs(x)),'Separator',role,x,y,b.LEVEL-embed,v.x*s/100,v.y*s/100,v.z*s/100,yaw)
    # FallZone.UpdateShape only resets the scale/offset and its dynamic material.
    surface=A['FallZone'].get_components_by_class(u.StaticMeshComponent)[0]
    assert surface.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    surface.modify()
    surface.set_visibility(False)
    surface.set_hidden_in_game(True)
    drop('Induction_FlankHeatBasins')
    put('Crust','Geology',asset('/Engine/BasicShapes/Plane'),(0,0,-15.03),(645,610,1),material=asset('/Game/BombingRun/Induction/Surfaces/MI_Ember'))
    return len([k for k in A if k.startswith('Dusk_')])

FLOW=('/Game/BombingRun/Induction/Collector/T_Kiln_Flow','MASKS')
SCAN='/Game/Fab/Megascans/Surfaces/Icelandic_Lava_Rock_tfyhfgzl/Medium/tfyhfgzl_tier_2/Textures/T_tfyhfgzl_2K_'
def shader(name,pins,extra=(),sky=False,volume=False,unlit=False):
    path=OUT+'/'+name
    code=(HERE/(name+'.hlsl')).read_text(encoding='utf-8-sig')
    if db.does_asset_exist(path):
        m=asset(path)
        node=api.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR if sky or volume or unlit else u.MaterialProperty.MP_BASE_COLOR)
        assert isinstance(node,u.MaterialExpressionCustom)
        prop(node,code=code)
    else:
        m=u.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,u.Material,u.MaterialFactoryNew())
        assert m
        if unlit: prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
        if volume: prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        if sky: prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True,two_sided=True)
        node=api.create_material_expression(m,u.MaterialExpressionCustom,-350,0)
        inp=[]
        for k in pins:
            i=u.CustomInput()
            i.set_editor_property('input_name',k)
            inp.append(i)
        outputs=[]
        for k,size in extra:
            o=u.CustomOutput()
            o.set_editor_property('output_name',k)
            o.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
            outputs.append(o)
        prop(node,inputs=inp,additional_outputs=outputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code=code)
        for j,(k,v) in enumerate(pins.items()):
            tex=isinstance(v,tuple)
            scal=isinstance(v,float)
            typ=u.MaterialExpressionTextureObject if tex else (u.MaterialExpressionScalarParameter if scal else v)
            e=api.create_material_expression(m,typ,-870,j*185-440)
            if tex: prop(e,texture=asset(v[0]),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+v[1]))
            if scal: prop(e,parameter_name=k,default_value=v,group='Induction')
            assert api.connect_material_expressions(e,'',node,k),k
        assert api.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR if sky or volume or unlit else u.MaterialProperty.MP_BASE_COLOR)
        for k,size in extra:
            assert api.connect_material_property(node,k,getattr(u.MaterialProperty,'MP_'+k.upper())),k
    api.recompile_material(m)
    return save(m)
def crust():
    mat=shader('M_Rift',dict(Pos=u.MaterialExpressionWorldPosition,TimeS=u.MaterialExpressionTime,Flow=FLOW,
        Basalt=(SCAN+'B','COLOR'),Detail=(SCAN+'N','NORMAL'),Masks=(SCAN+'ORM','MASKS'),Heat=3.8),
        [('Emissive_Color',3),('Normal',3),('Roughness',1)])
    A['Dusk_Crust'].static_mesh_component.set_material(0,mat)
    return mat.get_name()
def globe():
    mat=shader('M_Orrery',dict(Eye=u.MaterialExpressionCameraVectorWS,SkyLightRGB=u.MaterialExpressionSkyAtmosphereViewLuminance,
        Weather=('/Game/SF_Brutalist_city/Textures/T_Cloud/T_world_cloud','LINEAR_COLOR'),
        Storm=('/Game/SF_Brutalist_city/Textures/T_sky/T_cloud_04','COLOR'),Flow=FLOW,Radius=.235,Gain=1.25),sky=True)
    put('Orrery','Sky',asset('/Engine/BasicShapes/Sphere'),scale=(50000,50000,50000),material=mat)
    return mat.get_name()

def volcano():
    m=shader('M_Caldera',dict(Pos=u.MaterialExpressionWorldPosition,Flow=FLOW,Rock=('/Game/SciFi_Cliff/Textures/T_rock_02/T_rock_02_D','COLOR'),Basalt=(SCAN+'B','COLOR'),Heat=5.6),[('Emissive_Color',3),('Roughness',1)])
    for key in b.BANDS:
        c=A['Dusk_'+key].static_mesh_component
        c.modify()
        c.set_material(0,m)
    return m.get_name()
def plumes():
    m=shader('M_Column',dict(P=u.MaterialExpressionWorldPosition,Camera=u.MaterialExpressionCameraPositionWS,
         PixelZ=u.MaterialExpressionPixelDepth,SceneZ=u.MaterialExpressionSceneDepth,
         ScaleXYZ=u.MaterialExpressionObjectBounds,Center=u.MaterialExpressionObjectPositionWS,
         T=u.MaterialExpressionTime,Cloud=('/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape128','MASKS')),
         [('Opacity',1)],volume=True)
    for i,(x,y,z,w,h) in enumerate([(-236,-951,335,556,510),(-62,-132,-19,26,34),(17,-135,-19,42,53),
        (56,-104,-19,20,36),(-68,138,-19,34,47),(14,134,-19,27,34),(-170,294,69,29,53),
        (114,66,-19,16,34),(-114,-66,-19,16,34),(84,-69,-19,19,39),(-84,69,-19,19,39)]):
        put('Vapour%02d'%i,'Air',asset('/Engine/BasicShapes/Cube'),(x,y,z+h*.5),(w,w,h),material=m)
    return m.get_name()

def tie():
    # Slope the second row, keeping the players' side clear. Asset bounds include the pivot offset.
    for team,sign in [('B',1),('R',-1)]:
        for i,angle in [(4,23),(5,-14),(6,31),(13,-24),(14,18)]:
            a=A['Dusk_%s_Cut_%02d'%(team,i)]
            r=a.get_actor_rotation()
            a.modify()
            a.set_actor_rotation(u.Rotator(yaw=r.yaw,pitch=angle,roll=angle*.37),False)
            p,e=a.get_actor_bounds(False)
            assert abs(p.x)-e.x>14600 or abs(p.y)-e.y>5750,(i,p,e)
        # Ribbed braces are set into the wall and extend below the molten shelf.
        for side in [-1,1]:
            angle=(180 if side*sign>0 else 0)
            prefix=team+('N' if side==1 else 'S')
            for j,x in enumerate((108,120,139)):
                center(prefix+'Drum'+str(j),'Retaining',b.CL+'Circular_module/SM_circular_module_01',
                       sign*x,sign*side*56.84,-19.5,8.6,4.5,38.8,angle,True)
            center(prefix+'Link','Retaining','dogleg',sign*114,sign*side*57.3,13.5,13,1.36,2.6,angle,True)
            center(prefix+'Return','Retaining','dogleg',sign*129.5,sign*side*56.98,8.2,18.3,1.48,2.8,angle,True)
            center(prefix+'Toe','Excavation','shelf',sign*114,sign*side*71,-27,44,27,33,0 if sign>0 else 180,True)
            center(prefix+'Shelf','Excavation','column',sign*136,sign*side*69,-32,23,26,48,0 if sign>0 else 180,True)
            center(prefix+'Spur','Excavation','shelf',sign*97,sign*side*75,-27,32,24,23,side*12+(0 if sign>0 else 180),True)
    # Uncouple distant silhouettes from the symmetric play boundary.
    for i,angle in enumerate([24,-13,7,29,-36,14,-21,31,17,-14,21]):
        a=A['Dusk_Dike_%02d'%i]
        a.modify()
        a.set_actor_rotation(u.Rotator(yaw=a.get_actor_rotation().yaw,roll=angle,pitch=-angle*.7),False)
    for i,(x,y,z,w,d,h) in enumerate([(-55,172,-41,38,29,105),(-29,177,-40,18,20,76)]):
        center('Intake'+str(i),'Separator',b.CL+'Large_module/SM_large_module_0'+str(1+i),x,y,z,w,d,h,0)
    center('Rail','Separator','dogleg',-42,170,23,31,2.8,5,0)
    center('Neck','Separator','separator',-50,162,54,14,8,16,0)
    center('Crown','Separator','mast',-56,170,60,7,7,23,0)
    return len(A)

def scree():
    # Buried toe ledges and tilted beds continuous with the tall dikes; all beyond the catwalk.
    for i,(x,y,w,d,top,r) in enumerate([(-33,-147,57,40,1,13),(4,-157,44,51,-6,44),
       (48,-151,35,40,7,-19),(53,156,42,41,-3,22),(-12,153,52,42,0,-32),
       (-79,132,32,31,8,26),(84,-142,62,57,14,27),(-115,-150,58,52,4,17)]):
        a=center('Toe%02d'%i,'Geology','shelf',x,y,-44,w,d,44+top,r,True)
        a.set_actor_rotation(u.Rotator(yaw=r,pitch=r*.59,roll=-r*.34),False)
    for i,(x,y,z,yaw) in enumerate([(22,-77,-11,14),(27,-79,-9,46),(-14,93,-10,13),
        (-15,95,-12,63),(52,86,-12,180),(-52,-86,-12,0),(19,-129,-10,36),(-71,127,-9,21)]):
        a=put('Sparks%02d'%i,'Air',asset('/Engine/BasicShapes/Plane'),(x,y,z),(5,10,1),yaw,material=asset('/Game/BombingRun/Induction/Collector/M_Kiln_Cinders'))
        a.set_actor_rotation(u.Rotator(yaw=yaw,roll=84),False)
    # A second riser braces the manifold at the shoreline.
    center('Uptake','Separator',b.CL+'Circular_module/SM_circular_module_01',-46,154,-21,16,10,52,0)
    # IntakePump was replaced by the bypass assembly.
    center('Connector','Separator',b.CL+'Pipes/SM_pipe_01',-46,160,24,2.1,20,2.1,0)
    center('PumpStack','Separator','stack',-83,183,-23,25,25,68,0)
    # Align the plant attachments with the recessed rooftop rather than its bounding box.
    for key in ('separator151','separator139','mast126','dogleg141'):
        a=A['Dusk_Plant_'+key]
        pos=a.get_actor_location()
        a.modify()
        a.set_actor_location(u.Vector(pos.x,pos.y,4210),False,True)
    return len(A)
def build():
    assert not u.MultiUserClientStatics.get_multi_user_session_info().valid
    sky(6.5,63,7.7,1.58,-.12,.012)
    ranges()
    geology()
    tie()
    scree()
    crust()
    simmer()
    jovian()
    volcano()
    plumes()
    finish_station()
    # This study already has the three loaded sparse volumes. Wait for their
    # streaming transforms before using their bounds to fit them to the sky.
    ext=runpy.run_path(str(HERE/'afterglow.py'),init_globals=globals())
    ext['finish']()
    return les.save_current_level()

def finish_station():
    # Use dark panelled concrete on the Brutalist City substrate. The main towers use the detailed Cliff trim kit.
    cladding=asset('/Game/BombingRun/Induction/Surfaces2/MI_S2_TowerPlate')
    for name in ['Dusk_Plant_plant141','Dusk_Plant_stack174','Dusk_PumpStack','Induction_DistrictTower']:
        c=A[name].static_mesh_component
        c.modify()
        c.set_material(0,cladding)
    drop('Dusk_IntakePump')
    center('Bypass','Separator',b.CL+'Large_module/SM_large_module_02',-66,157,-32,21,16,77,6)
    center('Suction','Separator',b.CL+'Circular_module/SM_circular_module_03',-58,151,-24,18,9,45,0)
    center('Bridge','Separator','dogleg',-55,153,26,21,2.3,4.9,0)
    center('BypassMast','Separator','mast',-67,158,42,5.2,5.2,16,0)
    for j,x in enumerate((-156,-145,-134,-125)):
        center('HeatExchanger'+str(j),'Separator',b.CL+'Circular_module/SM_circular_module_01',x,262,16,8.5,5.3,28 if j%3==0 else 23,0)
    center('PlantFeed','Separator','dogleg',-143,259.9,32,27,2.6,4.2,0)
    center('PlantRiser','Separator',b.CL+'Large_module/SM_large_module_02',-165,275,13,17,14,50,0)
    # The base of each individual riser is inside the cast retaining block.
    for k,h in [('separator151',44.2),('separator139',44.2),('mast126',44.4),('dogleg141',45.55)]:
        a=A['Dusk_Plant_'+k]
        a.modify()
        v=a.get_actor_location()
        a.set_actor_location(u.Vector(v.x,v.y,h*100),False,True)
    return len(A)

def collision():
    # A long low-gravity flight or a teleport disc can still touch the dikes and intake.
    for n,a in A.items():
        if not n.startswith('Dusk_') or not isinstance(a,u.StaticMeshActor): continue
        if str(a.get_folder_path()).split('/')[-1] not in ('Excavation','Retaining','Separator','Geology'): continue
        if n in ('Dusk_Crust','Dusk_Divide','Dusk_Faults','Dusk_Apron'): continue
        c=a.static_mesh_component
        assert c.static_mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,n
        a.modify()
        c.modify()
        a.set_actor_enable_collision(True)
        c.set_collision_profile_name('BlockAll')
    return verify()
def verify():
    seen=set()
    count=0
    for a in ed.get_all_level_actors():
        n=a.get_actor_label()
        if not n.startswith('Dusk_'): continue
        assert n not in seen,n
        seen.add(n)
        if not isinstance(a,u.StaticMeshActor): continue
        c=a.static_mesh_component
        assert c.static_mesh and all(c.get_materials()),n
        if n in ('Dusk_Crust','Dusk_Divide','Dusk_Faults','Dusk_Apron','Dusk_Orrery','Dusk_RiftAir','Dusk_Blisters') or n.startswith(('Dusk_Vapour','Dusk_Sparks')):
            assert not a.get_actor_enable_collision(),n
            continue
        assert a.get_actor_enable_collision() and str(c.get_collision_profile_name())=='BlockAll',n
        count+=1
        if str(a.get_folder_path()).endswith(('Excavation','Retaining')):
            other=A['Dusk_'+('B' if n[5]=='R' else 'R')+n[6:]]
            p,e=a.get_actor_bounds(False)
            q,f=other.get_actor_bounds(False)
            assert max(abs(p.x+q.x),abs(p.y+q.y),abs(p.z-q.z),(e-f).length())<.1,n
            assert abs(p.x)-e.x>14600 or abs(p.y)-e.y>5450,n
    assert not A['FallZone'].get_components_by_class(u.StaticMeshComponent)[0].is_visible()
    assert not any(n.startswith(('Induction_Escarpment','Induction_OrbitalSky','Induction_FlankHeatBasins','ART_Front_B_Sky','ART_Front_R_Sky')) for n in A)
    return len(seen),count

def clear_old_scenery():
    # Only retire props in the private art sublevel or the duplicate persistent level.
    for a in ed.get_all_level_actors():
        n=a.get_actor_label()
        if n.startswith(('ART_Front_B_Sky_','ART_Front_R_Sky_','Induction_Escarpment_')):
            assert a.get_path_name().split('.')[0] in (MAP,MAP+'_Art')
            c=a.static_mesh_component
            assert not a.get_actor_enable_collision() or c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
            assert ed.destroy_actor(a)
            A.pop(n,None)
    sub=next(l for l in u.EditorLevelUtils.get_levels(world) if l.get_path_name().split('.')[0]==MAP+'_Art')
    save(sub.get_outer())

def bank(source='009',pos=(-9,-181,108),size=(152,135,78),density=.036):
    path=OUT+'/MI_Bank'+source
    m=asset(path) if db.does_asset_exist(path) else db.duplicate_asset('/Game/Cloudz_Hi5/Materials/Instances/MI_Cloudz_Hi5_'+source,path)
    assert m and api.set_material_instance_scalar_parameter_value(m,'Density Multiplier',density)
    save(m)
    a=actor('SummitBank','Sky',u.HeterogeneousVolume)
    c=a.get_component_by_class(u.HeterogeneousVolumeComponent)
    c.modify()
    c.set_material(0,m)
    c.set_cast_shadow(False)
    a.set_actor_enable_collision(False)
    a.set_actor_scale3d(u.Vector(1,1,1))
    p,e=a.get_actor_bounds(False)
    a.set_actor_scale3d(u.Vector(*(s*50./d for s,d in zip(size,e.to_tuple()))))
    p,e=a.get_actor_bounds(False)
    a.set_actor_location(a.get_actor_location()-p+u.Vector(*(v*100 for v in pos)),False,True)
    return str(a.get_actor_bounds(False))

def jovian():
    m=shader('M_Jovian',dict(Eye=u.MaterialExpressionCameraVectorWS,SkyLightRGB=u.MaterialExpressionSkyAtmosphereViewLuminance,
        Jove=('/Game/Fab/Jupiter/Uv1_jupiter1_diff','COLOR'),Radius=.219,Gain=1.13,Longitude=.518),sky=True)
    put('Orrery','Sky',asset('/Engine/BasicShapes/Sphere'),scale=(50000,50000,50000),material=m)
    return m.get_name()

def hot_air():
    # Copy the core's refraction graph to keep all outdoor changes private.
    path=OUT+'/M_RiftAir'
    m=asset(path) if db.does_asset_exist(path) else db.duplicate_asset('/Game/BombingRun/Induction/BasinFX/M_Basin_Air',path)
    assert m and m.get_editor_property('refraction_method')==u.RefractionMode.RM_2D_OFFSET
    n=api.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert n==api.get_material_property_input_node(m,u.MaterialProperty.MP_REFRACTION)
    m.modify()
    prop(n,code=(HERE/'M_RiftAir.hlsl').read_text(encoding='utf-8-sig'))
    api.recompile_material(m)
    save(m)
    put('RiftAir','Air',asset('/Engine/BasicShapes/Cube'),(0,0,-11.78),(370,312,6.5),material=m)
    return m.get_name()

def blister_mesh(m):
    import csv,random
    path=OUT+'/SM_Blisters'
    if db.does_asset_exist(path): return asset(path)
    verts,uv,tris=[],[],[]
    rng=random.Random(63649)
    rings,steps=13,18
    # Each row is a local maximum of the blurred heat mask on a 25 cm grid.
    with (HERE/'vents.csv').open() as f:
        for row in csv.DictReader(f):
            x,y,heat=map(float,row.values())
            seed=rng.random()
            size=115.+heat*64.+rng.random()*51.
            angle=rng.random()*6.28
            start=len(verts)
            verts.append(u.Vector(x*100,y*100,0))
            uv.append(u.Vector2D(0,seed))
            for j in range(1,rings+1):
                radius=j/rings
                for i in range(steps):
                    phi=i*math.tau/steps+angle
                    r=size*radius*(1.+.034*math.sin(phi*3.+seed*19.))
                    verts.append(u.Vector(x*100+r*math.cos(phi),y*100+.92*r*math.sin(phi),0))
                    uv.append(u.Vector2D(radius,seed))
                    a=start+1+(j-1)*steps+i
                    b=start+1+(j-1)*steps+(i+1)%steps
                    if j==1: tris.append(u.IntVector(start,b,a))
                    else: tris.extend([u.IntVector(a-steps,b,a),u.IntVector(a-steps,b-steps,b)])
    dm=u.DynamicMesh()
    dm.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(vertices=verts,uv0=uv,
        normals=[u.Vector(0,0,1)]*len(verts),triangles=tris),0)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
        enable_recompute_normals=False,enable_recompute_tangents=True)
    sm,res=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
    assert sm and res==u.GeometryScriptOutcomePins.SUCCESS
    prop(sm,static_materials=[u.StaticMaterial(material_interface=m,material_slot_name='Melt')],
         has_navigation_data=False,positive_bounds_extension=u.Vector(0,0,210))
    return save(sm)

def simmer():
    m=shader('M_Blisters',dict(Pos=u.MaterialExpressionWorldPosition,UV=u.MaterialExpressionTextureCoordinate,
             T=u.MaterialExpressionTime,Flow=FLOW),unlit=True)
    # Use a dedicated vertex expression so the lift works in the depth pass.
    n=api.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
    wpo=api.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    if not wpo:
        wpo=api.create_material_expression(m,u.MaterialExpressionCustom,-350,480)
        assert api.connect_material_property(wpo,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    assert wpo!=n
    types={'UV':u.MaterialExpressionTextureCoordinate,'T':u.MaterialExpressionTime,'Pos':u.MaterialExpressionWorldPosition}
    inputs=list(wpo.get_editor_property('inputs'))
    if [str(i.get_editor_property('input_name')) for i in inputs]!=list(types):
        pins=[]
        for k in types:
            i=u.CustomInput()
            i.set_editor_property('input_name',k)
            pins.append(i)
        prop(wpo,inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        for k,typ in types.items():
            src=next(t for t in api.get_inputs_for_material_expression(m,n) if isinstance(t,typ))
            assert api.connect_material_expressions(src,'',wpo,k)
    prop(wpo,code=(HERE/'VentLift.hlsl').read_text(encoding='utf-8-sig'))
    api.recompile_material(m)
    save(m)
    sm=blister_mesh(m)
    put('Blisters','Air',sm,(0,0,-15.105),material=m)
    return sm.get_num_triangles(0),hot_air()
