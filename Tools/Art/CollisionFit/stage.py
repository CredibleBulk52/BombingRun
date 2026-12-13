"""Build private meshes in CollisionFit. Replay individual groups in the duplicate or BlueFidelity."""
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
LAB='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CollisionFit'
OUTPUT='/Game/BombingRun/Induction/CollisionFit'
REAR=('Block_290','Block_298')

def must(ok,detail):
    if not ok:
        raise RuntimeError('CollisionFit: '+str(detail))

def box(a):
    o,e=a.get_actor_bounds(False)
    return [round(x) for v in (o-e,o+e) for x in v.to_tuple()]

def guard(u):
    les=u.get_editor_subsystem(u.LevelEditorSubsystem)
    must(not les.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid,
         'Stop PIE and Multi-User first')
    w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    level=les.get_current_level()
    must(w.get_path_name().split('.')[0]==LAB and level.get_outermost().get_name()==LAB,
         'Requires the CollisionFit duplicate as world and current level')
    return w,level

def probe(u,w):
    for y in (-2098.7,2101.3):
        for z,solid in ((2027,True),(2081,False),(2201,True),(2308,False),(2353,True),(2397,False)):
            hit=u.SystemLibrary.line_trace_single_by_profile(w,u.Vector(12075,y,z),
                u.Vector(12299,y,z),'Pawn',False,[],u.DrawDebugTrace.NONE,True)
            label=hit.to_tuple()[9].get_actor_label() if hit and hit.to_tuple()[0] else None
            must(label==('Roof_Exchangers' if solid else None),('exchanger trace',y,z,label))

def buffers(u,shape):
    mesh=u.DynamicMesh()
    for i,(v,n,t,faces) in enumerate(shape.parts.values()):
        mesh.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(
            vertices=[p if isinstance(p,u.Vector) else u.Vector(*p) for p in v],
            normals=[p if isinstance(p,u.Vector) else u.Vector(*p) for p in n],
            uv0=[p if isinstance(p,u.Vector2D) else u.Vector2D(*p) for p in t],
            triangles=[p if isinstance(p,u.IntVector) else u.IntVector(*p) for p in faces]),i)
    return mesh

def bake(u,shape,art,path):
    slots=list(art.static_mesh_component.static_mesh.get_editor_property('static_materials'))
    must(len(slots)==len(shape.parts),art.get_actor_label()+' material count')
    mesh=buffers(u,shape)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
        enable_recompute_normals=False,enable_recompute_tangents=True)
    result,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
    must(result and status==u.GeometryScriptOutcomePins.SUCCESS,path)
    result.set_editor_property('static_materials',slots)
    return result

def path(n):
    return OUTPUT+'/SM_Fit_'+n

def simple(sm,origin,boxes):
    import unreal as u
    body=sm.get_editor_property('body_setup')
    agg=body.get_editor_property('agg_geom')
    elems=[]
    for bounds in boxes:
        pairs=list(zip(bounds[::2],bounds[1::2]))
        e=u.KBoxElem()
        e.set_editor_property('center',u.Vector(*[(lo+hi)/2-o for (lo,hi),o in zip(pairs,origin)]))
        for axis,(lo,hi) in zip('xyz',pairs):e.set_editor_property(axis,hi-lo)
        elems.append(e)
    agg.set_editor_property('box_elems',elems)
    body.set_editor_property('agg_geom',agg)
    body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_DEFAULT)
    must(u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_simple_collision_count(sm)==len(boxes),sm)

# Original roof outline, short of each corner. The switchgear and Kiln trim
# already finish their own edges. No duplicate steel under either assembly.
def edge_boxes():
    return [(x+.65,X-.65,y+.65,Y-.65,2000.25,2003.5) for x,X,y,Y in [
        (6792,6800,-3100,-2100),(7800,7808,-3100,-2100),
        (6800,7800,-3108,-3100),(6800,7800,-2100,-2092),
        (12592,12600,-5500,5500),(5300,5308,-1000,1000),
        (8800,8808,-5500,-3500),(5600,12592,5492,5500),
        (5600,8800,-3500,-3492),(8808,12592,-5500,-5492)]]

def make(n):
    import unreal as u
    guard(u)
    d=ops['actors']()
    a=d[n]
    db=ops['db']
    if db.does_asset_exist(path(n)):raise RuntimeError('Existing output '+n)
    art=HERE.parent
    if n=='CW_D4Door':
        src=next(c.static_mesh for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Casing')
        must(src.get_name()=='SM_ServiceSlideFrame',src)
        sm=db.duplicate_asset(src.get_path_name().split('.')[0],path(n))
        mesh,status=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src,u.DynamicMesh(),
            u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
        must(status==u.GeometryScriptOutcomePins.SUCCESS,n)
        # Blueprint construction resets the casing translation. Seat the feet
        # slightly into the floor in local mesh space, leaving the actor fixed.
        u.GeometryScript_MeshTransforms.translate_mesh(mesh,u.Vector(0,0,-.65))
        _,status=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,
            u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
        must(status==u.GeometryScriptOutcomePins.SUCCESS,n)
        must(db.save_loaded_asset(sm,False),n)
        return [n,sm.get_num_triangles(0),ops['sms'].get_simple_collision_count(sm)]
    src=a.static_mesh_component.static_mesh
    if n=='Study_HatchSill':
        shape=geom['kit']()['Asm']('Threshold',(0,0,0))
        shape.box('Cap',-50,50,-50,50,24,50)
        sm=bake(u,shape,a,path(n))
        simple(sm,(0,0,0),[(-50,50,-50,50,-50,50)])
    elif n in ('Roof_Switchgear','Roof_Exchangers','Court_HeatMain_N_10'):
        sm=db.duplicate_asset(src.get_path_name().split('.')[0],path(n))
        must(sm,n)
        ops['sms'].remove_collisions(sm)
        if n=='Roof_Switchgear':
            boxes=[]
            for x in (9300,9600):
                boxes.extend([(x-4,x+104,-904,904,2000,2014),(x,x+100,-900,900,2014,2270),
                              (x-6,x+106,-906,906,2270,2282),(x+10,x+90,-900,900,2282,2300)])
            simple(sm,(9500,0,2000),boxes)
        else:
            sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    elif n=='Roof_DeckEdges':
        shape=geom['kit']()['Asm']('DeckEdges',(8500,0,2000))
        for b in edge_boxes():shape.box('FSteel',*b)
        sm=bake(u,shape,a,path(n))
        simple(sm,shape.origin,edge_boxes())
    elif n.startswith('Z1_'):
        core=runpy.run_path(str(art/'InductionCore/core.py'))
        key,origin,fn=next(g for g in core['groups'] if 'Z1_'+g[0]==n)
        shape=core['A'](key,origin)
        fn(shape)
        slots=[str(s.material_slot_name) for s in src.get_editor_property('static_materials')]
        must(set(slots)==set(shape.parts),(slots,list(shape.parts)))
        shape.parts={k:shape.parts[k] for k in slots}
        sm=bake(u,shape,a,path(n))
    else:
        group=geom['court'] if n.startswith('Court_') else geom['coolant']
        old=next(v for k,v in group(False) if k==n)
        shape=next(v for k,v in group(True) if k==n)
        must(sum(len(t) for v,w,tex,t in old.parts.values())==src.get_num_triangles(0),n)
        must(geom['bounds'](old)==box(a) and set(old.parts)==set(shape.parts),n)
        shape.parts={k:shape.parts[k] for k in old.parts}
        sm=bake(u,shape,a,path(n))
    must(db.save_loaded_asset(sm,False),n)
    return [n,sm.get_num_triangles(0),ops['sms'].get_simple_collision_count(sm)]

def hide_visual(a):
    a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.modify()
    c.set_visibility(False,False)
    c.set_hidden_in_game(True,False)

def apply(group):
    d=ops['actors']()
    def use(n,solid=False,src=None):
        sm=u.load_asset(path(src or n))
        must(sm,n)
        ops['swap'](d[n],sm,solid)
    def move(n,target):
        a=d[n]
        a.modify()
        a.root_component.modify()
        a.set_actor_location(u.Vector(*target),False,False)
        must((a.get_actor_location()-u.Vector(*target)).length()<.02,n)
    if group=='roof':
        for n in ('Roof_Switchgear','Roof_Exchangers','Roof_DeckEdges'):use(n,True)
        for i in (290,293,294,298):
            a=d['Block_'+str(i)]
            assert not a.static_mesh_component.is_visible() or a.get_editor_property('hidden')
            a.modify()
            a.set_actor_enable_collision(False)
        probe(u,ops['E'](u.UnrealEditorSubsystem).get_editor_world())
    elif group=='goal':
        for n in ('Z1_Decks','Z1_Manifolds'):use(n)
        hide_visual(d['Blue_GoalWalkway'])
    elif group=='coolant':
        for n in ('CX_Spine','CX_HX_Recovery','CX_Walls'):use(n)
        move('CX_RiserSign',(6375,geom['SIGN_Y'],68))
    elif group=='court':
        for side,s in [('N',1),('S',-1)]:
            use('Court_Channel_'+side)
            for i in range(11):
                n='Court_HeatMain_%s_%02d'%(side,i)
                p=d[n].get_actor_location()
                assert abs(abs(p.y)-3570)<1 or abs(abs(p.y)-3465)<1,(n,p)
                move(n,(p.x,s*(3570-geom['PIPE_RETREAT']),p.z))
                use(n,True,'Court_HeatMain_N_10')
    elif group=='frames':
        # Only the cosmetic casing changes. The leaf guides, triggers and swept widths stay put.
        for n in ('CW_D4Door','Blue_ServiceHatch'):
            a=d[n]
            c,=[c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Casing']
            a.modify()
            c.modify()
            frame=u.load_asset(path('CW_D4Door'))
            must(frame and (c.static_mesh==frame or c.set_static_mesh(frame)),n)
            c.set_editor_property('relative_scale3d',u.Vector(1.036,1.003,1.009))
        hide_visual(d['Blue_Route_CentralDoor'])
        # The server occupies the underside of the threshold. Keep the cap from
        # the top of its casing to the landing, eliminating the buried lower face.
        use('Study_HatchSill',True)
    else:raise ValueError(group)
    return group

import unreal as u
ops=runpy.run_path(str(HERE/'operations.py'))
geom=runpy.run_path(str(HERE/'geometry.py'))
