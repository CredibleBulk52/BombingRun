"""Z5 Sump. Run via runpy in Unreal with a clean editor world.
Bake only in the fresh Sump study. Place the same assets there and in
BlueFidelity with apply('Drain'), etc. Each stage refreshes its own actors.
"""
from pathlib import Path
import runpy, unreal as u
here=Path(__file__).resolve().parent
geo=runpy.run_path(str(here/'geometry.py'))
fit=runpy.run_path(str(here.parent/'CollisionFit/stage.py'))
db,ed,le,ue=[u.get_editor_subsystem(t) for t in
    (u.EditorAssetSubsystem,u.EditorActorSubsystem,u.LevelEditorSubsystem,u.UnrealEditorSubsystem)]
lab='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Sump'
live='/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
trial='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Fault'
access='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CoreAccess'
folder='/Game/BombingRun/Induction/Sump/'
wet=folder+'MI_Z5_Condensate'
def actors(baking=False):
    assert not le.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    world=ue.get_editor_world()
    level=le.get_current_level()
    assert level.get_outer()==world
    path=world.get_outermost().get_name()
    assert path==lab or (not baking and path in (live,trial,access))
    d={a.get_actor_label():a for a in ed.get_all_level_actors() if a.get_level()==level}
    assert d['Blue_Goal'].get_actor_location().x==13200
    assert d['Blue_Stairs_Flight2'].get_actor_location().x==8500
    assert d['Z1_Decks'].static_mesh_component.static_mesh.get_name()=='SM_Long_decks'
    return d

def materials(d=None):
    if d is None:d=actors(True)
    result={}
    for n in ('CX_Spine','CX_Walls','CX_Pier','Z1_Decks','Z1_Observation','Z1_Manifolds'):
        c=d[n].static_mesh_component
        for i,mat in enumerate(c.static_mesh.get_editor_property('static_materials')):
            result.setdefault(str(mat.material_slot_name),c.get_material(i))
    if not db.does_asset_exist(wet):
        m=db.duplicate_asset(result['Steel'].get_path_name().split('.')[0],wet)
        L=u.MaterialEditingLibrary
        for key,value in [('RoughMul',.26),('RoughAdd',.084),('RoughVar',.16),('MacroAmount',.10),
                          ('SlabW',98.),('SlabH',99.),('SlabJointW',.7),('MetalMul',.28)]:
            assert L.set_material_instance_scalar_parameter_value(m,key,value),key
        L.set_material_instance_vector_parameter_value(m,'FloorTint',u.LinearColor(.064,.081,.083,1))
        L.update_material_instance(m)
        assert db.save_loaded_asset(m,False)
    result['Wet']=u.load_asset(wet)
    return result

def path(n):return folder+'SM_Z5_'+n

def bake(n,update=False):
    m=materials()
    a=geo['shape'](n)
    return write_mesh(n,a,m,path(n),update)

def write_mesh(n,a,m,dest,update=False):
    study=ue.get_editor_world().get_outermost().get_name()
    assert ((study==lab and dest==path(n)) or (study==trial and dest==folder+'Fault/SM_Fault_'+n)
            or (study==access and dest==folder+'Access/SM_Access_'+n))
    slots=[u.StaticMaterial(material_interface=m[key],material_slot_name=key) for key in a.parts]
    mesh=fit['buffers'](u,a)
    if db.does_asset_exist(dest):
        assert update,n
        sm=u.load_asset(dest)
        if study==lab:
            assert list(a.parts)==[str(s.material_slot_name) for s in sm.get_editor_property('static_materials')]
        else:
            if n!='Flight':
                assert not any(actors()['Z5_'+n].static_mesh_component.get_editor_property('override_materials'))
            sm.set_editor_property('static_materials',slots)
        _,ok=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,
            u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True),
            u.GeometryScriptMeshWriteLOD(),False)
    else:
        options=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
        sm,ok=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,dest,options)
    assert sm and ok==u.GeometryScriptOutcomePins.SUCCESS
    sm.set_editor_property('static_materials',slots)
    if n=='Flight':
        # The landing and the approach form a single convex prism. Build the
        # exact hull, including the break in grade, from those same points.
        opts=u.GeometryScriptCollisionFromMeshOptions(
            method=u.GeometryScriptCollisionGenerationMethod.CONVEX_HULLS,
            auto_detect_boxes=False,auto_detect_spheres=False,auto_detect_capsules=False,
            simplify_hulls=False,max_convex_hulls_per_mesh=1)
        # The render mesh has split normals. Join seams for collision generation
        # so the solver sees one solid instead of seven disconnected faces.
        u.GeometryScript_MeshRepair.weld_mesh_edges(mesh,u.GeometryScriptWeldEdgesOptions())
        u.GeometryScript_Collision.set_static_mesh_collision_from_mesh(mesh,sm,opts)
        assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_convex_collision_count(sm)==1
    elif n not in ('Rim','Drain'):
        sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
            u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert db.save_loaded_asset(sm,False)
    return [n,sm.get_num_triangles(0)]

gold=(1,.46,.18)
pale=(1,.82,.63)
cool=(.49,.77,1)
# Centre, pitch, yaw, colour, candela, attenuation, emitting area (cm).
lights={
 'Header': [((8000,-3047,278),-72,0,pale,56,720,150,35),
            ((8500,-3030,278),-63,50,gold,65,810,155,37)],
 'Lift': [((8000,-2010,279),-38,90,cool,53,690,208,27)],
 'Race': [((8500,-2470,279),-72,90,pale,58,810,155,25),
          ((8500,-1680,274),-73,90,gold,75,990,140,25),
          ((8440,-1323,-385),-4,-84,gold,24,630,100,23)],
 'Outlet': [((8896,-1360,157),-75,0,cool,29,810,142,22),
            ((9020,-1320,-87),-57,180,gold,21,540,110,22),
            ((9075,-2790,272),-59,-90,cool,55,960,208,28),
            ((9075,2840,272),-59,90,cool,55,960,208,28)]}
labels={
 'Header':[('CORE   >',(8683,-2925,44),180,57)],
 'Lift':[('P 05    /    LIFT PUMP',(8000,-1516,276),-90,19)],
 'Race':[('<  CORE',(8473,-1211,-309),-90,40),('RETURN   >',(8318,-1360,-315),0,27)],
 'Outlet':[('SUMP   /   05',(8814,-1355,-122),0,26),('OUTFALL',(8686,-1355,-122),180,26)]}
for cy in (-1400,1450):
    for dy,txt in ((-458,'<   RAMP' if cy<0 else '<   BORE'),(0,'Z1   CORE'),   # one goal-room name (wayfinding standard)
                   (458,'BORE   >' if cy<0 else 'RAMP   >')):
        labels['Outlet'].append((txt,(9282,cy+dy,-325),180,29))
for y,yaw in ((-3179,90),(3279,-90)):
    for x in (9018,9400):
        labels['Outlet'].append(('INTAKE   /   '+('S' if y<0 else 'N'),(x,y,-238),yaw,20))
def apply(n):
    d=actors()
    assert ue.get_editor_world().get_outermost().get_name() not in (trial,access)
    if d['Blue_Stairs_Flight1'].static_mesh_component.static_mesh.get_name()=='SM_Access_Flight':
        # Keep the new grade, matching finishes, route kit and light overrides together.
        return runpy.run_path(str(here/'access.py'))['apply'](n)
    assert n in geo['centres']
    sm=u.load_asset(path(n))
    assert sm
    group='Induction/Sump/'+n
    for a in list(d.values()):
        if str(a.get_folder_path())==group and a.get_actor_label().startswith('Z5_'+n):
            assert ed.destroy_actor(a)
    def spawn(cls,p,ending='',pitch=0,yaw=0):
        a=ed.spawn_actor_from_class(cls,u.Vector(*p),u.Rotator(pitch=pitch,yaw=yaw))
        a.set_actor_label('Z5_'+n+ending)
        a.set_folder_path(group)
        return a
    a=spawn(u.StaticMeshActor,geo['centres'][n])
    c=a.static_mesh_component
    assert c.set_static_mesh(sm)
    # Never give the sub-2 cm inlays a second physical surface. Original
    # smooth ramps, landings and fitted ring carry the player and ball.
    solid=n not in ('Rim','Drain')
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    a.set_actor_enable_collision(solid)
    if n=='Header':
        old=d['Blue_Light_Stairs']
        old.modify()
        old.light_component.modify()
        old.light_component.set_visibility(False,False)
        old.light_component.set_hidden_in_game(True,False)
    for i,(p,pitch,yaw,col,cd,r,w,h) in enumerate(lights.get(n,[])):
        b=spawn(u.RectLight,p,'_Light'+str(i),pitch,yaw)
        c=b.light_component
        c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
        c.set_intensity(cd)
        c.set_light_color(u.LinearColor(*col,1))
        c.set_editor_property('attenuation_radius',float(r))
        c.set_editor_property('source_width',float(w))
        c.set_editor_property('source_height',float(h))
        c.set_cast_shadows(True)
    ref=d['Induction_UpperGateMark'].text_render
    for i,(msg,p,yaw,size) in enumerate(labels.get(n,[])):
        t=spawn(u.TextRenderActor,p,'_Sign'+str(i),0,yaw).text_render
        t.set_text(msg)
        t.set_font(ref.font)
        t.set_text_material(ref.text_material)
        t.set_world_size(size)
        t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
        t.set_collision_profile_name('NoCollision')
    return n
