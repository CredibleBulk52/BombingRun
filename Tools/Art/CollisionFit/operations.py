"""Blue Operations build entry. Use place() for a rebuild and finish() for a migration.
The legacy ControlWing/operations.py is an input only. No changes to the shell or door logic.
"""
from pathlib import Path
import runpy
import unreal as u

HERE=Path(__file__).resolve().parent
LIVE='/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
LAB='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CollisionFit'
ROOT='/Game/BombingRun/Induction/'
E=u.get_editor_subsystem
ed=E(u.EditorActorSubsystem)
le=E(u.LevelEditorSubsystem)
db=E(u.EditorAssetSubsystem)
sms=E(u.StaticMeshEditorSubsystem)
counts={'Z3_'+s:0 for s in ('Network','Coffers','Switchback','Transfer')}
for count,ids in [(32,[1,6,18,19,20]),(18,[21,25,29,33]),(8,[37,40,43]),
                  (7,[75,77]),(9,[81,82]),(5,[83,84])]:
    counts.update({'Z3_Hardware%03d'%i:count for i in ids})

def actors():
    w=E(u.UnrealEditorSubsystem).get_editor_world()
    assert not le.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    assert w.get_path_name().split('.')[0] in (LAB,LIVE) and le.get_current_level().get_outer()==w
    out={}
    for a in ed.get_all_level_actors():
        n=a.get_actor_label()
        if n.startswith(('Z3_','COL_Z3_')):assert n not in out,n
        out[n]=a
    return out

def swap(a,sm,solid=False):
    c=a.static_mesh_component
    a.modify()
    c.modify()
    before=list(c.get_materials())
    assert len(before)==len(sm.get_editor_property('static_materials')),a.get_actor_label()
    if c.static_mesh!=sm:
        assert c.set_static_mesh(sm)
        for i,m in enumerate(before):
            if c.get_material(i)!=m:c.set_material(i,m)
    assert list(c.get_materials())==before
    if solid:
        a.set_actor_enable_collision(True)
        c.set_collision_profile_name('BlockAll')
        assert str(c.get_collision_profile_name())=='BlockAll'

def lights(prefix=''):
    table={'Z3_Board':882,'Z3_Cabinet':550,'Z3_Stairs':754,'Z3_Entry':779,
        'Z3_Threshold':1025,'Z3_Shaft':1620,'Z3_Projector':678,'Z3_Guide':1042,
        'CX_DialWash':514,'CX_WestWall':485,'CX_Glass':455,'CX_Port':410,'CX_Instrument':308,
        'CX_Sump':390,'CX_HX_Wash':374,'CX_HX_Service':358,'CX_HX_Backlight':243,
        'Z1_RingKey':803,'Z1_RingBack':816,'Z1_Flux':725,'Z1_Return':1145,'Z1_BoreLift':1290,
        'Z1_Window':1220,'Z1_Rear':1490,'Z1_Crawl':911}
    for x in ('6100','7550'):
        table['Z3_Vault'+x]=1290
        table['Z3_Console'+x]=655
    for x in ('-1900','-1200'):table['Z3_Run'+x]=584
    for i in range(7):table['CX_Spine'+str(i)]=685
    for i,s in enumerate(('-1','1')):
        table['CX_Pier'+str(i)]=1190
        table['CX_Cove'+s]=965
        for k,v in dict(Well=1200,Feed=955,Rack=1216,Ramp=1980,Outer=947,Pass=1235,
                        Under=1140,Pipe=1137,Emitter=957).items():table['Z1_'+k+s]=v
        for j,v in enumerate((845,839,662)):table['Kiln_Pool'+s+'_'+str(j)]=v
    return {k:v for k,v in table.items() if k.startswith(prefix)}

def reach(prefix='',verify=False):
    d=actors()
    targets=lights(prefix)
    for k,v in targets.items():
        c=d[k].light_component
        if not verify and c.get_editor_property('attenuation_radius')!=v:
            d[k].modify()
            c.modify()
            c.set_editor_property('attenuation_radius',float(v))
        assert c.get_editor_property('attenuation_radius')==v,k
    return len(targets)

def finish():
    d=actors()
    proxies=[a for k,a in d.items() if k.startswith('COL_Z3_')]
    assert all(a.get_actor_label()[4:] in counts and str(a.get_folder_path())=='Induction/Collision' for a in proxies)
    meshes={}
    for n,num in counts.items():
        a=d[n]
        sm=u.load_asset(ROOT+'Collision/SMC_'+n)
        assert sm and sms.get_simple_collision_count(sm)==num,n
        if not num:
            assert sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if 'COL_'+n in d:
            p=d['COL_'+n]
            assert p.static_mesh_component.static_mesh==sm and p.get_actor_transform().to_tuple()==a.get_actor_transform().to_tuple()
        old=a.static_mesh_component.static_mesh
        assert old.get_num_sections(0)==sm.get_num_sections(0) and old.get_bounds().box_extent.is_near_equal(sm.get_bounds().box_extent,.05),n
        meshes[n]=sm
    for n,sm in meshes.items():swap(d[n],sm,True)
    for p in proxies:assert ed.destroy_actor(p)
    return len(meshes),len(proxies),reach('Z3_')

def place():
    actors()
    base=runpy.run_path(str(HERE.parent/'ControlWing/operations.py'))
    place_art=base['place']
    # Allow the same placement on the review copy. Keep the original layout guard.
    if le.get_current_level().get_outermost().get_name()==LAB:
        place_art.__globals__['study']=LAB
    result=place_art()
    fitted=finish()
    # A shell rebuild can replace the D4 actor and its cosmetic casing.
    runpy.run_path(str(HERE/'stage.py'))['apply']('frames')
    return result,fitted

if globals().get('MODE')=='place':result=place()
