"""Second outdoor pass. Executed in the guarded dusk.py context."""
import math as mt
C=u.LinearColor
def tint(r,g,b,a=255): return u.Color(r=r,g=g,b=b,a=a)
def light(key,xyz,power,radius,rgb=(255,73,21),mist=.34,spread=3.8):
    a=actor('Glow_'+key,'Light',u.PointLight)
    c=a.root_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    a.set_actor_location(u.Vector(*(v*100 for v in xyz)),False,True)
    prop(c,use_inverse_squared_falloff=False,light_falloff_exponent=2.35,
         intensity_units=u.LightUnits.UNITLESS,intensity=power,light_color=tint(*rgb,255),
         attenuation_radius=radius*100.,source_radius=spread*100.,soft_source_radius=spread*115.,
         volumetric_scattering_intensity=mist,cast_shadows=False,specular_scale=.36,
         indirect_lighting_intensity=0.,affect_translucent_lighting=False)
def lighting():
    # Matched low-angle bounce on foundations, short enough to spare the main deck.
    for sign,team in [(1,'B'),(-1,'R')]:
        for i,(x,y,z,gain,reach) in enumerate([
         (0,-55,-12.5,7.8,36),(32,-58,-11,10,42),(-32,-58,-12,7.4,40),
         (67,-65,-11,10,47),(72,66,-11,8,44),(117,-66,-10,11,48),
         (128,66,-11,10,44),(155,-11,-10,8,41),(-12,-104,-11,12,56),
         (55,112,-9,11,52),(-61,-118,-9,12,62)]):
            light(team+str(i),(sign*x,sign*y,z),gain,reach,(255,72+i%3*10,24),.64 if abs(y)>90 else .36)
        light(team+'Roof',(sign*97,0,52),1.47,62,(166,191,255),0.,10)
        light(team+'Wall',(sign*124,sign*32,46),1.22,51,(190,202,255),0.,9)
    for k,v in [('ForecourtSky',.98),('CrosscourtFill',1.),('PierWash',1.48),('PierWashEast',1.28),('EastTowerKey',1.3)]:
        prop(A['Induction_'+k].root_component,intensity=v)
    sky(4.15,65,5.7,1.49,-.09,.022)
    prop(A['Sun'].root_component,light_color=tint(255,224,205,255),cloud_shadow_strength=.63)
    prop(A['SkyLight'].root_component,light_color=tint(191,207,255,255),lower_hemisphere_color=C(.22,.045,.016,1))
    prop(A['SkyAtmosphere'].root_component,sky_luminance_factor=C(.69,.68,.99,1),
        mie_scattering_scale=.00265,rayleigh_scattering_scale=.040,ground_albedo=tint(156,69,44,255))
    prop(A['HeightFog'].root_component,fog_density=.026,fog_height_falloff=.22,
         fog_inscattering_luminance=C(.096,.095,.19,1),volumetric_fog_extinction_scale=.72,volumetric_fog_distance=18000.)
    cl=A['Dusk_TradeWinds'].root_component
    prop(cl,ground_albedo=tint(230,84,41,255),layer_bottom_altitude=1.35,layer_height=3.85,view_sample_count_scale=1.7)
    mi=asset(OUT+'/MI_DuskCloud')
    for k,v in [('Noise_Strength',(.92,.155,.069,2.5)),('Cloud_AlbedoColor',(.85,.8,.91,.5)),
        ('Multiscatter_Controls',(.51,.25,.23,1)),('Layout_WindControls',(.65,.57,.36,.27)),
        ('Noise2_Coordinates',(41.,43.,60.,-4.)),('Noise3_Coordinates',(25.,31.,21.,6.))]:
        assert api.set_material_instance_vector_parameter_value(mi,k,C(*v))
    save(mi)
    return len(A)

strata=SimpleNamespace(**runpy.run_path(str(HERE/'strata.py')))
def solid(sm):
    bs=sm.get_editor_property('body_setup')
    prop(bs,collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,double_sided_geometry=True)
    prop(sm,has_navigation_data=False)
    return save(sm)
def mesh(key,points,tris,mat,block=True,uv=None):
    buffers=u.GeometryScriptSimpleMeshBuffers(vertices=[u.Vector(*[100*t for t in v]) for v in points],
        uv0=[u.Vector2D(x*.12,y*.12) for x,y,z in points] if uv is None else [u.Vector2D(*p) for p in uv],triangles=[u.IntVector(*tri) for tri in tris])
    dm=u.DynamicMesh()
    dm.append_buffers_to_mesh(buffers,0)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
         enable_recompute_normals=True,enable_recompute_tangents=True)
    path=OUT+'/SM_'+key
    if db.does_asset_exist(path):
        sm=asset(path)
        o=u.GeometryScriptCopyMeshToAssetOptions()
        o.set_editor_property('enable_recompute_normals',True)
        _,res=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,sm,o,u.GeometryScriptMeshWriteLOD())
    else: sm,res=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
    assert sm and res==u.GeometryScriptOutcomePins.SUCCESS
    prop(sm,static_materials=[u.StaticMaterial(material_interface=mat,material_slot_name='Basalt')])
    return solid(sm) if block else save(sm)
def stone():
    path=OUT+'/M_Bedrock'
    tex='/Game/Fab/Megascans/3D/Volcanic_Dolerite_Cliff_qkofQ/High/qkofQ_tier_1/Textures/T_qkofQ_4K_N'
    if db.does_asset_exist(path):
        m=asset(path)
        n=api.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
        if not api.get_material_property_input_node(m,u.MaterialProperty.MP_NORMAL):
            for k,t,j in [('Nrm',u.MaterialExpressionTextureObject,550),('Eye',u.MaterialExpressionCameraVectorWS,760)]:
                api.add_custom_input(n,k)
                e=api.create_material_expression(m,t,-870,j)
                if k=='Nrm':prop(e,texture=asset(tex),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                assert api.connect_material_expressions(e,'',n,k)
            api.add_custom_output(n,'Normal',u.CustomMaterialOutputType.CMOT_FLOAT3)
            assert api.connect_material_property(n,'Normal',u.MaterialProperty.MP_NORMAL)
    m=shader('M_Bedrock',dict(Pos=u.MaterialExpressionWorldPosition,Flow=FLOW,
       Face=('/Game/Fab/Megascans/3D/Volcanic_Dolerite_Cliff_qkofQ/High/qkofQ_tier_1/Textures/T_qkofQ_4K_B','COLOR'),
       Top=(SCAN+'B','COLOR'),Masks=(SCAN+'ORM','MASKS'),Nrm=(tex,'NORMAL'),Eye=u.MaterialExpressionCameraVectorWS),
       [('Emissive_Color',3),('Roughness',1),('Normal',3)])
    prop(m,tangent_space_normal=False)
    api.recompile_material(m)
    return save(m)
def mass(k,bake=False):
    path=OUT+'/SM_Cut'+k
    mat=asset(OUT+'/M_Bedrock')
    sm=mesh('Cut'+k,*strata.field(k),mat) if bake or not db.does_asset_exist(path) else asset(path)
    for team,yaw in [('B',0),('R',180)]:
        put(team+'Rock'+k,'Strata',sm,yaw=yaw,solid=True,shadows=True,material=mat)
    return sm.get_num_triangles(0)
def retire():
    # The new shoulders replace the low placeholder shelves and rear monoliths.
    for t in ['B','R']:
        for j in [0,2,5,8,10,11,12]:drop('Dusk_'+t+'_Cut_%02d'%j)
        for side in ['S','N']:
            for name in ['Toe','Shelf','Spur']:drop('Dusk_'+t+side+name)
    for i in (0,1,2,3,4,5,6,7):drop('Dusk_Toe%02d'%i)
    return len(A)
def facing(i):
    key=['Keel','Mantle'][i]
    path=OUT+'/SM_'+key
    if not db.does_asset_exist(path):
        import numpy as np
        f=np.load(HERE.parents[2]/'Saved/VolcanicPlayback'/('quarry%d.npz'%i))
        k=['qkofQ','qjycI'][i]
        mat=asset(f'/Game/Fab/Megascans/3D/Volcanic_Dolerite_Cliff_{k}/High/{k}_tier_1/Materials/MI_{k}')
        sm=mesh(key,f['pts'][:,:3].tolist(),f['tri'].tolist(),mat,uv=f['pts'][:,3:].tolist())
    else:sm=asset(path)
    for team,yaw in [('B',0),('R',180)]:
        put(team+'Rock'+key,'Strata',sm,yaw=yaw,solid=True,shadows=True)
    return sm.get_num_triangles(0)

def peak():
    import json
    path=OUT+'/SM_CrownDivide'
    m=asset(OUT+'/M_Caldera')
    if not db.does_asset_exist(path):
        v,t=json.loads((HERE.parents[2]/'Saved/VolcanicPlayback/summit.json').read_text())
        sm=mesh('CrownDivide',v,t,m,False)
    else:sm=asset(path)
    put('Divide','Geology',sm,material=m)
    return sm.get_num_triangles(0)

def clouds():
    for key,num,density,color in [('SummitBank','009',.018,(1.,.38,.18)),('Umbra','004',.023,(.49,.51,.76)),('Anvil','007',.019,(.78,.57,.55))]:
        path=OUT+'/MI_Bank'+num
        m=asset(path) if db.does_asset_exist(path) else db.duplicate_asset('/Game/Cloudz_Hi5/Materials/Instances/MI_Cloudz_Hi5_'+num,path)
        assert api.set_material_instance_scalar_parameter_value(m,'Density Multiplier',density)
        assert api.set_material_instance_vector_parameter_value(m,'Scattering Color',C(*color,1))
        save(m)
        a=actor(key,'Sky',u.HeterogeneousVolume)
        c=a.get_component_by_class(u.HeterogeneousVolumeComponent)
        c.modify()
        c.set_material(0,m)
        c.set_cast_shadow(False)
        a.set_actor_enable_collision(False)
        a.set_actor_scale3d(u.Vector(100,100,100))
        a.set_actor_location(u.Vector(0,-35000,22500),False,True)
def position_banks():
    out=[]
    for key,xyz,size in [('SummitBank',(-110,-169,120),(162,105,63)),('Umbra',(-128,115,105),(176,133,65)),('Anvil',(39,167,98),(191,94,59))]:
        a=A['Dusk_'+key]
        a.modify()
        p,e=a.get_actor_bounds(False)
        sc=a.get_actor_scale3d()
        a.set_actor_scale3d(u.Vector(*(s*50.*k/d for s,k,d in zip(size,sc.to_tuple(),e.to_tuple()))))
        p,e=a.get_actor_bounds(False)
        a.set_actor_location(a.get_actor_location()-p+u.Vector(*(v*100 for v in xyz)),False,True)
        out.append(a.get_actor_bounds(False))
    return out

def installation():
    leg=b.CL+'Circular_module/SM_circular_module_01'
    pipe=b.CL+'Pipes/SM_pipe_01'
    lamp=b.CL+'Details/SM_small_light'
    amber=asset('/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_LampAmber')
    red=asset('/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_LampRed')
    def beacon(name,x,y,z,sz,mat):
        a=center(name,'Separator',lamp,x,y,z,sz,sz,.55*sz,0,True)
        a.static_mesh_component.set_material(1,mat)
    for team,sign in [('B',1),('R',-1)]:
        for side,code in [(1,'N'),(-1,'S')]:
            key=team+'Harness'+code
            for j,(x,z) in enumerate(((57,2.6),(73,1.65),(89,3.1))):
                center(key+'Pile'+str(j),'Tie',leg,x*sign,55.47*side*sign,-21,5.6,3.3,z+21,180 if side*sign>0 else 0,True)
            for j,z in enumerate((.15,-2.15)):
                for i,x in enumerate((65,81,98.5)):
                    center(key+'Trunk%d%d'%(i,j),'Tie',pipe,x*sign,56.22*side*sign,z-1.03,1.95,15.65 if i!=2 else 18.68,1.95,90*sign,True)
            light(key,(64*sign,62*side*sign,-5.6),3.4,16,(255,117,52),.28,1.)
            light(key+'Cap',(91*sign,62*side*sign,9.5),1.85,19,(167,212,255),.16,1.)
    # An intake crossfeed and the return pipe are both buried into the two terminal housings.
    for j,z in enumerate((29.,32.2)):
        center('Collector'+str(j),'Separator',pipe,-73,171,z,2.55,27,2.55,43,True)
    for name,x,y,z,r,mat in [('Top',-56,169.72,82.74,1.36,red),('Bypass',-66.72,158,57.37,1.05,red),
          ('South',-125.72,290,57.85,1.32,red),('Stack',-174,294,71.86,2.24,amber)]:
        beacon('Signal'+name,x,y,z,r,mat)
    for name,x,y,z,power,rad,col in [('Pump',-54,149,45,6.6,37,(255,154,68)),
        ('Cap',-55,165,72,5.3,15,(255,67,29)),('West',-31,164,31,4.3,26,(129,191,255)),
        ('Riser',-140,254,43,6.4,34,(255,149,52)),('Intake',-80,166,23,4.8,32,(175,222,255)),
        ('Station',234,229,94,4.8,84,(255,118,56))]:
        light('Yard'+name,(x,y,z),power,rad,col,.4,1.2)
    # Local vents rise from the molten channels and from the separator exhaust.
    for j,(x,y,z,wx,wy,h) in enumerate([(-34,-67,-16,9,11,24),(19,77,-16,11,14,26),
        (42,-84,-16,8,9,16),(-79,182,43,16,16,40),(-53,168,62,10,11,25)]):
        put('VapourT'+str(j),'Air',asset('/Engine/BasicShapes/Cube'),(x,y,z+h*.5),(wx,wy,h),material=asset(OUT+'/M_Column'))
    return len(A)

def toes():
    # Place scree on paired foot slopes only, against the actual surface collision.
    import random
    rng=random.Random(233)
    old=[a for n,a in A.items() if n.startswith(('Dusk_BTalus','Dusk_RTalus'))]
    keep=set()
    count=0
    for x,y in [(-34,-85),(-21,-97),(5,-106),(45,-114),(65,-69),(81,-63),(62,79),(116,72)]:
        for j in range(4):
            ux=x+rng.uniform(-5.6,5.6)
            uy=y+rng.uniform(-3.1,3.1)
            width=[6.3,3.4,2.1,1.35][j]
            depth=width*rng.uniform(.75,1.35)
            h=width*rng.uniform(.54,1.02)
            angle=rng.uniform(-80,80)
            def floor(x,y):
                hit=u.SystemLibrary.line_trace_single(world,u.Vector(x*100,y*100,8500),u.Vector(x*100,y*100,-1600),
                    u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,old,u.DrawDebugTrace.NONE,True)
                if not hit:return None
                t=hit.to_tuple()
                if not t[9].get_actor_label().startswith(('Dusk_BRoc','Dusk_RRoc')):return None
                return t[4].z/100
            z,rev=floor(ux,uy),floor(-ux,-uy)
            if z is None or rev is None or abs(z-rev)>.04 or z<-15. or z>12:continue
            for key,sgn in [('B',1),('R',-1)]:
                label=key+'Talus%02d'%count
                a=center(label,'Strata','shelf' if j%2 else 'column',ux*sgn,uy*sgn,z-.54*h,width,depth,h,angle+(180 if sgn<0 else 0),True)
                a.set_actor_rotation(u.Rotator(yaw=a.get_actor_rotation().yaw,pitch=angle*.53,roll=14.),False)
                keep.add('Dusk_'+label)
                old.append(a)
            count+=1
    for n in list(A):
        if n.startswith(('Dusk_BTalus','Dusk_RTalus')) and n not in keep:drop(n)
    return count
def check_pairs():
    n=0
    for key,a in A.items():
        if not key.startswith(('Dusk_BRoc','Dusk_BHarness','Dusk_BTalus')):continue
        c=A['Dusk_R'+key[6:]]
        p,e=a.get_actor_bounds(True)
        q,f=c.get_actor_bounds(True)
        assert max(abs(p.x+q.x),abs(p.y+q.y),abs(p.z-q.z),(e-f).length())<.1,key
        if key.startswith(('Dusk_BTalus','Dusk_BHarness')):
            assert abs(p.y)-e.y>5350 and (p.z+e.z)<1690,key
        n+=1
    return n
def finish():
    lighting()
    stone()
    for k in ['West','East','Spine','Gorge']:mass(k)
    retire()
    for i in (0,1):facing(i)
    peak()
    installation()
    toes()
    position_banks()
    collision()
    check_pairs()

