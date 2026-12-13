"""Read-only Z5 collision and lighting regression checks in the loaded map."""
from pathlib import Path
import runpy
import unreal as u

g=runpy.run_path(str(Path(__file__).with_name('build.py')))
d=g['actors']()
w=g['ue'].get_editor_world()
access=d['Blue_Stairs_Flight1'].static_mesh_component.static_mesh.get_name()=='SM_Access_Flight'
for group,specs in g['lights'].items():
    for i,spec in enumerate(specs):
        light=d[f'Z5_{group}_Light{i}'].light_component
        expected=845 if access and (group,i)==('Race',2) else spec[5]
        assert light.get_editor_property('attenuation_radius')==expected,(group,i)

def surface(p,q):
    h=u.SystemLibrary.line_trace_single_by_profile(w,u.Vector(*p),u.Vector(*q),'Pawn',
            False,[],u.DrawDebugTrace.NONE,True)
    assert h and h.to_tuple()[0],(p,q)
    return h.to_tuple()[5].to_tuple()

def clear(p,q):
    h=u.SystemLibrary.capsule_trace_single_by_profile(w,u.Vector(*p),u.Vector(*q),
        34.,96.,'Pawn',False,[],u.DrawDebugTrace.NONE,True)
    if h and h.to_tuple()[0]:
        raise AssertionError((p,q,h.to_tuple()[9].get_actor_label()))

# Sample both edges and the centre of each incline. The Access variant
# meets a flat 4 m landing, while the original and Fault keep the 1:6 run.
for x,slope in ((8000,.25 if access else 1/6),(8500,-.25)):
    def height(y):return min(0.,-200+(y+2700)*slope)
    for offset in (-135,0,135):
        for y in range(-2690,-1550,20):
            z=surface((x+offset,y,0),(x+offset,y,-620))[2]
            assert abs(z-height(y))<.05,(x,y,z)
    for i in (-132,0,132):
        stops=[-2670,-1900,-1590] if access and x==8000 else [-2670,-1590]
        for lo,hi in zip(stops,stops[1:]):
            clear((x+i,lo,height(lo)+105),(x+i,hi,height(hi)+105))

if access:
    for y in (-1840,-1710,-1560):
        for x in (7740,7799,7801,7910,8100):
            assert abs(surface((x,y,80),(x,y,-250))[2])<.05,(x,y)
        clear((7470,y,103),(8140,y,103))
    for a in d.values():
        if a.get_actor_label().startswith(('Z1_','Kiln_','Z5_')) and isinstance(a,u.StaticMeshActor):
            assert not any(m and m.get_name()=='MI_TH_LampAmber'
                           for m in a.static_mesh_component.get_materials()),a.get_actor_label()

for target,axis,expected in [((8760,-1800,-354),1,-1500),((8760,-1000,-354),1,-1200),
                             ((8760,-1350,60),2,-200),((8760,-1350,-705),2,-500)]:
    assert abs(surface((8760,-1350,-354),target)[axis]-expected)<.05,target
for y in (-1455,-1350,-1255):
    clear((8450,y,-395),(9170,y,-395))
for y in (-3030,-2920,-2780,2790,2920,3100):
    clear((9020,y,-395),(14050,y,-395))
for x in (8900,9050,9190,13800,14000,14100):
    clear((x,-2930,-395),(x,2980,-395))
