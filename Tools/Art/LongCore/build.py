"""Apply once to the corrected BlueFidelity snapshot or its fresh LongCore copy.
Run one phase at a time. Never invokes a legacy placement pass or modifies a source asset.

The supplied meshes are sufficient to replay the layout. Begin with a fresh
copy of Milestone_PreLongCore at the lab path. Never build in the milestone.
In the editor load this file with runpy.run_path, then call apply(phase) for
move, surfaces, contact and services in order, saving the level between calls.
Only replay on the same unexpanded BlueFidelity revision after checking the lab.
The old InductionCore placement and roof passes use the short-room frame.
Do not replay those on an expanded map.

For a clean asset build in the lab only, before placement, call bake(name) for
structure, rim, paving, transfer, heat, decks and basin. Use prepare(first,last)
in small slices through all source meshes. Both operations leave shared kit
and prior collision assets untouched.
"""
from pathlib import Path
import runpy
import unreal as u

here=Path(__file__).resolve().parent
s=runpy.run_path(str(here/'shapes.py'))
fit=runpy.run_path(str(here.parent/'CollisionFit/stage.py'))
ops=fit['ops']
lab='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_LongCore'
live=ops['LIVE']
dest='/Game/BombingRun/Induction/LongCore/'
E=u.get_editor_subsystem
le,ed,db,sms=[E(t) for t in (u.LevelEditorSubsystem,u.EditorActorSubsystem,u.EditorAssetSubsystem,u.StaticMeshEditorSubsystem)]
w=E(u.UnrealEditorSubsystem).get_editor_world()
level=le.get_current_level()
world=w.get_outermost().get_name() if w else ''
delta=u.Vector(2000,0,0)

def actors(baking=False):
    assert not le.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    assert level.get_outer()==w and (world==lab or (not baking and world==live))
    return {a.get_actor_label():a for a in ed.get_all_level_actors() if a.get_level()==level}

def path(n):return dest+'SM_Long_'+n

def rim():
    a=s['A']('Edges',(8500,0,2000))
    boxes=[]
    for x,X,y,Y,z,Z in fit['edge_boxes']():
        b=(x+(2000 if x>12500 else 0),X+(2000 if X>12500 else 0),y,Y,z,Z)
        boxes.append(b)
        a.box('FSteel',*b)
    return a,boxes

def material_map(d):
    m={}
    for name in ('Z1_Decks','Kiln_Crown','Z1_Manifolds','Kiln_Basin','Roof_Deck','Roof_DeckEdges'):
        c=d[name].static_mesh_component
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            m.setdefault(str(slot.material_slot_name),c.get_material(i))
    for key,id in [('Foundation',1),('Tread',121),('Concrete',147)]:
        m[key]=d['Block_'+str(id)].static_mesh_component.get_material(0)
    return m

def physical(sm,boxes=None,origin=None):
    if boxes:
        fit['simple'](sm,origin,boxes)
    else:
        sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert db.save_loaded_asset(sm,False)

def thermal(sm):
    # The pit is lethal. Exclude its dense grate and heat shoes from the
    # navigation export without removing physical or projectile contact.
    sm.set_editor_property('has_navigation_data',False)
    slots=list(sm.get_editor_property('static_materials'))
    for i in range(sm.get_num_sections(0)):
        enabled=str(slots[sms.get_lod_material_slot(sm,0,i)].material_slot_name)!='Melt'
        if sms.is_section_collision_enabled(sm,0,i)!=enabled:sms.enable_section_collision(sm,enabled,0,i)
    physical(sm)

def bake(n):
    d=actors(True)
    assert not db.does_asset_exist(path(n)),n
    boxes=None
    if n=='rim':a,boxes=rim()
    else:a=s[n]()
    if n=='structure':boxes=[v[1:] for v in s['shell']]
    m=material_map(d)
    slots=[u.StaticMaterial(material_interface=m[k],material_slot_name=k) for k in a.parts]
    mesh=fit['buffers'](u,a)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
        enable_recompute_normals=False,enable_recompute_tangents=True)
    sm,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path(n),opts)
    assert sm and status==u.GeometryScriptOutcomePins.SUCCESS
    sm.set_editor_property('static_materials',slots)
    if n in ('basin','heat'):thermal(sm)
    elif n=='paving':assert db.save_loaded_asset(sm,False)
    else:physical(sm,boxes,a.origin)
    return [n,sm.get_num_triangles(0),sms.get_simple_collision_count(sm)]

def plant(n):
    if n.startswith('Z1_Plant'):
        return (int(n[-3:])-1)%36+1
    return 0

def moves(n):
    if n.startswith('Kiln_'):return True
    if n.startswith('Z1_'):
        if plant(n):return plant(n) not in (1,2,3,22,23,24)
        return n not in ('Z1_Decks','Z1_Observation','Z1_West','Z1_Window','Z1_Crawl') and not n.startswith(('Z1_Pass','Z1_Under','Z1_Feed','Z1_Ramp'))
    return n in ('Block_19','Block_21','Block_31','Block_103','Block_106','Block_107','Block_109',
        'Block_128','Block_281','Block_283','Block_290','Block_298','Blue_GoalWalkway',
        'Blue_Goal','Blue_Start_6','Blue_Start_7','Blue_Route_RoofHole','Blue_Banner_GoalRoom',
        'Roof_Exchangers','ART_Front_B_Sky_4')

def needs_fit(n):
    if n in ('Z1_Injection','Z1_Dynamo','Z1_ReturnYoke','Z1_Manifolds','Kiln_Crown','Z1_BackLiner'):return True
    if n.startswith('Kiln_Plant'):return True
    return 4<=plant(n)<=34

def fitted(a,create=False):
    c=a.static_mesh_component
    src=c.static_mesh
    name=src.get_name()
    if name.startswith('SM_Long_'):return src
    p=path(name)
    if db.does_asset_exist(p):return u.load_asset(p)
    assert create,p
    sm=db.duplicate_asset(src.get_path_name().split('.')[0],p)
    assert sm
    if sms.get_simple_collision_count(sm):sms.remove_collisions(sm)
    # Do not give solid surfaces to the electrical discharge or animated field.
    slots=list(sm.get_editor_property('static_materials'))
    for i in range(sm.get_num_sections(0)):
        slot=str(slots[sms.get_lod_material_slot(sm,0,i)].material_slot_name)
        flag=slot not in ('Arc','Field','Pilot')
        if sms.is_section_collision_enabled(sm,0,i)!=flag:sms.enable_section_collision(sm,flag,0,i)
    physical(sm)
    return sm

def prepare(first,last):
    d=actors(True)
    sources={a.static_mesh_component.static_mesh.get_name():a for n,a in d.items() if needs_fit(n)}
    return [fitted(a,True).get_name() for a in list(sources.values())[first:last]]

def locate(a,p):
    a.modify()
    a.root_component.modify()
    a.set_actor_location(p,False,True)
    assert (a.get_actor_location()-p).length()<.05,a.get_actor_label()

def add(d,name,p,solid=True,folder='Structure'):
    assert 'LC_'+name not in d
    mesh=u.load_asset(path(name))
    assert mesh
    a=ed.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p))
    a.set_actor_label('LC_'+name)
    a.set_folder_path('Induction/LongCore/'+folder)
    c=a.static_mesh_component
    assert c.set_static_mesh(mesh)
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    a.set_actor_enable_collision(solid)

def clone(a,off,name,folder):
    b=ed.duplicate_actor(a,w,u.Vector(*off))
    assert b
    b.set_actor_label('LC_'+name)
    b.set_folder_path('Induction/LongCore/'+folder)
    locate(b,a.get_actor_location()+u.Vector(*off))
    return b

def rotors(d):
    # The pre-expansion snapshot had empty fan components. Reuse the original
    # collector kit inside the colliding crown, clear of the drop corridor.
    mesh=u.load_asset('/Game/BombingRun/Induction/PumpHall/SM_PH_FanRotorZ')
    mat=u.load_asset('/Game/BombingRun/Induction/Collector/M_Kiln_Impeller')
    assert mesh and mat
    for i in (1,2,3,14,15,16):
        a=d['Kiln_Rotor%02d'%i]
        c=a.static_mesh_component
        a.modify()
        c.modify()
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_cast_shadow(False)
        assert not a.get_actor_enable_collision()

def apply(group):
    d=actors()
    assert sum(n.startswith('COL_Slot_') and a.static_mesh_component.is_visible() for n,a in d.items())==49
    if group=='move':
        assert d['Blue_Goal'].get_actor_location().to_tuple()==(11200,0,800)
        assert 'LC_structure' not in d and d['Z1_Decks'].static_mesh_component.static_mesh.get_name()=='SM_Fit_Z1_Decks'
        chosen=[a for n,a in d.items() if moves(n)]
        assert all(not a.get_attach_parent_actor() for a in chosen)
        for a in chosen:locate(a,a.get_actor_location()+delta)
        for n,old in [('Blue_GoalRoomPit',3500),('Blue_Route_Roof',7300)]:
            a=d[n]
            size=a.get_editor_property('size')
            assert size.x==old
            locate(a,a.get_actor_location()+delta*.5)
            a.set_editor_property('size',size+delta)
        add(d,'structure',(12000,0,0))
        return len(chosen)
    assert d['Blue_Goal'].get_actor_location().x==13200
    if group=='surfaces':
        for name,new in [('Roof_Deck','paving'),('Roof_DeckEdges','rim'),('Z1_Decks','decks'),('Kiln_Basin','basin')]:
            ops['swap'](d[name],u.load_asset(path(new)),new!='paving')
        add(d,'transfer',(10600,0,1200))
        add(d,'heat',(9800,0,-1120),True,'Thermal')
    elif group=='contact':
        for n,a in d.items():
            if needs_fit(n):ops['swap'](a,fitted(a),True)
        # Detailed meshes now support the generator, injection and cut-away
        # rear wall. Retire only the superseded coarse primitives.
        for i in (19,21,103,106,107,109):
            a=d['Block_'+str(i)]
            a.modify()
            a.set_actor_enable_collision(False)
            fit['hide_visual'](a)
    elif group=='services':
        assert 'LC_Cassette8A' not in d
        rotors(d)
        for i in (8,10,44,46):
            for key,dx in [('A',-2110),('B',-1220)]:
                clone(d['Z1_Plant%03d'%i],(dx,0,0),'Cassette'+str(i)+key,'Overhead')
        for side in ('-1','1'):
            for name,dx in [('Ramp',2000),('Well',-2000)]:
                src=d['Z1_'+name+side]
                a=clone(src,(dx,0,0),name+side,'Lighting')
                c=a.light_component
                c.set_editor_property('attenuation_radius',float(1590 if name=='Ramp' else 1140))
                c.set_intensity(328 if name=='Ramp' else 370)
                c.set_cast_shadows(True)
    else:raise ValueError(group)
    return group
