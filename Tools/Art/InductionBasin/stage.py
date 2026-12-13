"""Future staging only. Loading this file does nothing, including outside Unreal."""
from pathlib import Path
from types import SimpleNamespace
import math
import runpy

HERE=Path(__file__).resolve().parent
MAP='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_BasinLab'
OUTPUT='/Game/BombingRun/Induction/BasinLab'
LAYERS=('Apron','Faults','Divide','Outcrops','Station','Sky')
ROCK='/Game/SciFi_Cliff/Materials/Props/MI_rock_02'

def sky_material(u,source,bank):
    api=u.MaterialEditingLibrary
    m=u.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_BasinBank',OUTPUT,u.Material,u.MaterialFactoryNew())
    if not m:
        raise RuntimeError('Could not create private sky material')
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('is_sky',True)
    m.set_editor_property('two_sided',True)
    node=api.create_material_expression(m,u.MaterialExpressionCustom,-300,0)
    node.set_editor_property('code',(HERE/'bank.hlsl').read_text(encoding='utf-8'))
    node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    pins={'SkyRGB':u.MaterialExpressionTextureSample,'UV':u.MaterialExpressionTextureCoordinate,
          'Bank':u.MaterialExpressionTextureObject,'Seconds':u.MaterialExpressionTime,
          'Strength':u.MaterialExpressionScalarParameter}
    inputs=[]
    for pin in pins:
        p=u.CustomInput()
        p.set_editor_property('input_name',pin)
        inputs.append(p)
    node.set_editor_property('inputs',inputs)
    for i,(pin,kind) in enumerate(pins.items()):
        e=api.create_material_expression(m,kind,-800,i*220-440)
        if pin in ('SkyRGB','Bank'):
            tex=source if pin=='SkyRGB' else bank
            e.set_editor_property('texture',tex)
            if not tex.get_editor_property('srgb'):
                e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        if pin=='Strength':
            e.set_editor_property('parameter_name','CloudStrength')
            e.set_editor_property('default_value',.64)
        if not api.connect_material_expressions(e,'RGB' if pin=='SkyRGB' else '',node,pin):
            raise RuntimeError('Sky input failed '+pin)
    if not api.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError('Sky output failed')
    api.recompile_material(m)
    return m

def terrain(u,b,rows,ns,key,mat):
    vertices,triangles=b.mesh(rows,key)
    lo,hi=b.BANDS[key]
    buffers=u.GeometryScriptSimpleMeshBuffers(
        vertices=[u.Vector(100*x,100*y,100*z) for x,y,z in vertices],
        normals=[u.Vector(*n) for row in ns[lo:hi+1] for n in row],
        uv0=[u.Vector2D(x/42,y/42) for x,y,z in vertices],
        triangles=[u.IntVector(*tri) for tri in triangles])
    dm=u.DynamicMesh()
    dm.append_buffers_to_mesh(buffers,0)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
    sm,outcome=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm,OUTPUT+'/SM_Basin'+key,opts)
    if not sm or outcome!=u.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError('Mesh build failed '+key)
    sm.set_editor_property('static_materials',[u.StaticMaterial(material_interface=mat,material_slot_name='Rock')])
    return sm

def stage(layers=LAYERS,limits=(175,175,80)):
    """Select disjoint layers in a new scratch map. No level loading or saving."""
    import unreal as u
    b=SimpleNamespace(**runpy.run_path(str(HERE/'basin.py')))
    layers=tuple(layers)
    if not layers or set(layers)-set(LAYERS) or len(layers)!=len(set(layers)):
        raise ValueError('Choose distinct known layers')
    les=u.get_editor_subsystem(u.LevelEditorSubsystem)
    ed=u.get_editor_subsystem(u.EditorActorSubsystem)
    db=u.get_editor_subsystem(u.EditorAssetSubsystem)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    level=les.get_current_level()
    if (les.is_in_play_in_editor() or u.MultiUserClientStatics.get_multi_user_session_info().valid
        or world.get_path_name().split('.')[0]!=MAP or level.get_outer()!=world
        or len(u.EditorLevelUtils.get_levels(world))!=1):
        raise RuntimeError('Requires isolated BasinLab only, single level, outside PIE and Multi-User')
    old=ed.get_all_level_actors()
    folders={'BasinLab/'+k for k in layers}
    if any(str(a.get_folder_path()) in folders for a in old):
        raise RuntimeError('Requested layer already staged')
    if 'Sky' in layers and any(a.get_actor_label()=='Induction_OrbitalSky' for a in old):
        raise RuntimeError('Stage the sky in a blank lab without a second dome')
    names=['SM_Basin'+k for k in layers if k in b.BANDS]
    if 'Sky' in layers:
        names.append('M_BasinBank')
    for name in names:
        if db.does_asset_exist(OUTPUT+'/'+name):
            raise RuntimeError('Will not replace an existing asset '+name)
    rows=b.build(limits)
    ns=b.normals(rows)
    kit=[]
    for layer,items in [('Outcrops',b.ROCKS),('Station',b.PLANT)]:
        if layer in layers:
            for role,x,y,yaw,s,embed in items:
                kit.append((layer,role,x,y,b.ground(rows,x,y)-embed,yaw,s))
    paths={b.ASSETS[k[1]] for k in kit}
    if set(layers)&set(b.BANDS):
        paths.add(ROCK)
    dome,sky=b.SKY+'SM_OrbitalSky',b.SKY+'T_InductionSky'
    if 'Sky' in layers:
        paths.update([dome,sky,b.CLOUD])
    lib={p:u.load_asset(p) for p in sorted(paths)}
    if not all(lib.values()):
        raise RuntimeError('Missing source asset '+str([k for k,v in lib.items() if not v]))
    spawned=[]
    def place(layer,name,asset,pos,yaw=0,scale=1):
        a=ed.spawn_actor_from_object(asset,u.Vector(*pos),u.Rotator(yaw=yaw))
        if not a:
            raise RuntimeError('Spawn failed '+name)
        spawned.append(a)
        a.set_actor_enable_collision(False)
        c=a.static_mesh_component
        c.set_collision_profile_name('NoCollision')
        c.set_cast_shadow(False)
        a.set_actor_label('BasinLab_'+name)
        a.set_folder_path('BasinLab/'+layer)
        a.set_actor_scale3d(u.Vector(scale,scale,scale))
        return c
    try:
        for key in layers:
            if key in b.BANDS:
                place(key,key,terrain(u,b,rows,ns,key,lib[ROCK]),(0,0,0))
        for i,(layer,role,x,y,z,yaw,s) in enumerate(kit):
            asset=lib[b.ASSETS[role]]
            box=asset.get_bounding_box()
            cx,cy=(box.min.x+box.max.x)*s/2,(box.min.y+box.max.y)*s/2
            c,sn=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
            rx=abs(c)*(box.max.x-box.min.x)+abs(sn)*(box.max.y-box.min.y)
            ry=abs(sn)*(box.max.x-box.min.x)+abs(c)*(box.max.y-box.min.y)
            if abs(y)-ry*s/200<=limits[2] and abs(x)-rx*s/200<=(limits[0] if x>=0 else limits[1]):
                raise ValueError('Kit bounds inside reserved space '+role)
            pos=(x*100-c*cx+sn*cy,y*100-sn*cx-c*cy,z*100-s*box.min.z)
            place(layer,role+str(i),asset,pos,yaw,s)
        if 'Sky' in layers:
            mat=sky_material(u,lib[sky],lib[b.CLOUD])
            place('Sky','Orbital',lib[dome],(0,0,0)).set_material(0,mat)
    except Exception:
        for actor in reversed(spawned):
            ed.destroy_actor(actor)
        raise
    return [a.get_actor_label() for a in spawned]
