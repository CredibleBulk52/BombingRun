"""Checks in the loaded transfer study. Does not modify the map."""
import unreal as u
from pathlib import Path
import math
def check():
    ed=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_name()=='Lvl_BRInduction_TransferCourt'
    actors=ed.get_all_level_actors()
    owned=[a for a in actors if a.get_actor_label().startswith('TC_')]
    assert len(owned)==len(set(a.get_actor_label() for a in owned))
    A={a.get_actor_label():a for a in actors}
    assert not any(k in A for k in ('Block_211','Block_212','Block_221','Block_222','CentrePlatform','Court_WellHead','Court_Stones_N','Court_Stones_S'))
    assert A['Ball'].get_actor_location().to_tuple()==(0,0,330)
    assert not set(A).intersection({'Court_CourtField','Court_WellApron','Court_Mains_B','Court_Mains_R','TC_GuideB','TC_GuideR'})
    assert A['Block_15'].get_actor_enable_collision() and not A['Block_15'].static_mesh_component.is_visible()
    assert {'TC_GuideGridB','TC_GuideGridR','TC_GuidePavement'} <= set(A)
    for side in 'BR':
        bank=A['TC_Station'+side+'Bank'].static_mesh_component.static_mesh
        assert bank.get_path_name()=='/Game/BombingRun/Induction/TransferCourt/SM_WeatherBank.SM_WeatherBank'
    solids=0
    for a in actors:
        if not isinstance(a,u.StaticMeshActor):continue
        c=a.static_mesh_component
        if not c.static_mesh or '/Induction/TransferCourt/' not in c.static_mesh.get_path_name():continue
        n=a.get_actor_label()
        assert all(c.get_materials()),n
        if n.endswith(('Air','Lava')) or n.startswith('TC_Guide'):
            assert not a.get_actor_enable_collision(),n
            continue
        assert a.get_actor_enable_collision() and str(c.get_collision_profile_name())=='BlockAll',n
        assert c.static_mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,n
        solids+=1
    def drop(x,y,z):
        h=u.SystemLibrary.capsule_trace_single_by_profile(world,u.Vector(x,y,z+255),u.Vector(x,y,z+44),34.,88.,'Pawn',False,[],u.DrawDebugTrace.NONE,True)
        assert h and h.to_tuple()[0],(x,y,z)
        t=h.to_tuple()
        assert abs(t[4].z-88-z)<12,(x,y,t[4],t[9].get_actor_label())
        return t[4].z
    spots=[(x,y,900) for x in range(545,2580,50) for y in range(-2860,-2120,60)]
    spots.extend((x,-4600,400) for x in range(-4460,5130,80))
    spots.extend((x,-4000,0) for x in [-3300,-1600,0,1600,3300])
    spots.extend((x,-2500,(1420+x)*900/1920) for x in range(-1400,496,50))
    spots.extend((2050,y,900) for y in range(-2850,-2120,20))
    # Cross the two service panel joints and sample both roof edges on each bank.
    angle=math.radians(62)
    c,s=math.cos(angle),math.sin(angle)
    spots.extend((1530+c*x-s*y,730+s*x+c*y,488)
                 for x in (-259,-178,-90,0,90,178,259) for y in (-198,-100,0,100,156))
    spots.extend((r*math.cos(i*math.pi/32),r*math.sin(i*math.pi/32),250 if r<875 else 0)
                 for i in range(32) for r in (80,176,296,378,460,571,677,796,955,1120))
    spots.extend((x,0,0) for x in range(1200,3450,60))
    spots.extend((x,1100,0) for x in range(2020,2550,50))
    spots.extend((x,3190,0) for x in range(-2200,2250,75))
    c,s=math.cos(math.radians(-33)),math.sin(math.radians(-33))
    spots.extend((1850+c*x-s*y,-1120+s*x+c*y,244)
                 for x in (-316,-184,-72,0,72,184,316) for y in (-91,0,91))
    dz=max(abs(drop(x,y,z)-drop(-x,-y,z)) for x,y,z in spots)
    assert dz<1.,dz
    return dict(owned=len(owned),blocking_meshes=solids,drops=2*len(spots),max_delta_cm=round(dz,4))
