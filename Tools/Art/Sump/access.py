"""Blue lower access, built in CoreAccess and applied in place on BlueFidelity.
Leave the Sump and Fault study assets intact. No whole-room placement passes.
"""
from pathlib import Path
import runpy
import unreal as u

b=runpy.run_path(str(Path(__file__).with_name('build.py')))
g=b['geo']
A,tube,collar,X,Y=[g[t] for t in ('A','tube','collar','X','Y')]
lab=b['access']
db=b['db']
centre=dict(g['centres'],Flight=(8000,-2100,-250))
groups=('Flight','Drain','Lift','Race','Header')
def dest(n):return b['folder']+'Access/SM_Access_'+n

def actors():
    d=b['actors']()
    assert b['ue'].get_editor_world().get_outermost().get_name() in (lab,b['live'])
    assert all('WF_Sump'+s+'_Panel' in d for s in ('Header','Race'))
    return d

def Flight(a):
    # A single top surface from the 4 m square L0 turn to the -2 m crosswalk.
    a.prism('Walk','x',7800,8200,[(-2700,-500),(-1500,-500),(-1500,0),(-1900,0),(-2700,-200)])

def chevrons(a,x,y,z,down=False):
    # Same three flat 60 cm route marks as the bridge kit.
    for d in (-40,0,40):
        pts=[(v+d,h) for v,h in [(-18,-30),(-18,-20),(12,0),(-18,20),(-18,30),(30,0)]]
        a.prism('Amber','z',z,z+.5,[(x+h,y-v) if down else (x+v,y+h) for v,h in pts])

def Drain(a):
    a.box('Walk',7800,8200,-1900,-1500,.1,1.3)
    a.box('Walk',7800,8700,-3200,-2700,-199.94,-198.8)
    a.box('Walk',8300,8700,-1500,-1200,-499.94,-498.8)
    chevrons(a,8000,-1740,1.5,True)
    chevrons(a,8210,-2925,-198.6)
    for x,y,w,z in [(7824,-3110,847,-198.75),(8333,-1246,336,-498.75)]:
        a.box('Ink',x,x+w,y-19,y+19,z,z+.22)
        a.box('Grill',x,x+w,y-16,y+16,z+.25,z+.61)
        for v in range(x+4,x+w-4,34):a.box('Steel',v,v+3,y-17,y+17,z+.62,z+.8)
    # Continuous, non-emitting channels. Use the existing smooth floor collision.
    for mid,end,slope in [(8000,-1900,.25),(8500,-1500,-.25)]:
        def strip(m,x,X1,y,Y1,z,h):
            z0=-200+slope*(y+2700)+z
            z1=-200+slope*(Y1+2700)+z
            a.prism(m,'x',x,X1,[(y,z0),(Y1,z1),(Y1,z1+h),(y,z0+h)])
        strip('Walk',mid-199,mid+199,-2700,end,.06,1.14)
        for s in (-1,1):
            x=mid+s*152
            strip('Struct',x-24,x+24,-2699,end-1,1.22,.24)
            strip('Grill',x-18,x+18,-2698,end-2,1.48,.24)
            strip('Light',x-s*23-1,x-s*23+1,-2698,end-2,1.48,.22)
            for y in range(-2680,end-9,64):
                strip('Steel',x-20,x+20,y,y+5,1.73,.24)
        for y in range(-2678,end-6,100):
            strip('Steel',mid-127,mid+127,y,y+3,1.23,.19)

def side(a,x,s,lo,hi,z,Z,paint):
    # One retaining face with a painted band and stainless kick rail.
    a.box('Form',*sorted((x-s,x+3*s)),lo,hi,min(z,Z)-4,301)
    for m,d,D,h,H in [('Struct',2,7,-3,31),('Light',7,8,24,27),
                      (paint,2.8,3.65,132,166),('Bone',3.65,3.92,157,160)]:
        a.prism(m,'x',*sorted((x+s*d,x+s*D)),[(lo,z+h),(hi,Z+h),(hi,Z+H),(lo,z+H)])

def ceiling(a,x,y):
    a.box('Steel',x-111,x+111,y-25,y+25,294,301,9)
    a.box('Ink',x-102,x+102,y-19,y+19,292,294,6)
    a.box('Lamp',x-89,x+89,y-10,y+10,291,292,4)

def Lift(a):
    # The landing wraps into the spine with no end pump or threshold.
    side(a,8200,-1,-2700,-1900,-200,0,'Teal')
    side(a,8200,-1,-1900,-1500,0,0,'Teal')
    a.box('Form',7800,8200,-1503,-1499,-3,301)
    for m,h,H,d in [('Struct',-2,31,7),('Light',24,27,8),('Teal',132,166,3.65),('Bone',157,160,3.92)]:
        a.box(m,7800,8197,-1500-d,-1502,h,H)
    for y in (-1700,-2420):ceiling(a,8000,y)

def Header(a):
    a.box('Graphite',7800,8700,-3201,-3196,-201,301)
    g['header_lines'](a)
    g['header_finish'](a,True)
    side(a,8700,-1,-3195,-2700,-200,-200,'Cobalt')
    # Match the separate route kit's fixed mounting coordinates.
    a.panel('Steel','x',8685,8698,-3035,-2815,3,85,9)
    a.panel('Graphite','x',7799,7802,-3197,-2700,-201,-1)
    a.prism('Steel','x',7799,7802,[(-2700,-200),(-1900,0),(-2700,0)])

def Race(a):
    side(a,8300,1,-2700,-1500,-200,-500,'Cobalt')
    side(a,8300,1,-1500,-1200,-500,-500,'Cobalt')
    side(a,8700,-1,-2700,-1500,-200,-500,'Cobalt')
    a.box('Form',8300,8699,-1203,-1199,-502,301)
    a.box('Cobalt',8303,8699,-1203.65,-1202,-368,-334)
    a.box('Bone',8303,8699,-1203.92,-1203.65,-343,-340)
    a.box('Struct',8303,8699,-1207,-1202,-501,-469)
    a.panel('Steel','y',-1207,-1202,8363,8583,-350,-268,9)
    # Frame the existing route glow on the wall without touching the aperture.
    a.panel('Struct','y',-1204.4,-1202,8627,8699,-279,-221,5)
    for z in (-274,-226):
        a.box('Light',8634,8698,-1206,-1204,z-2,z+2)
    # Dry copper services stay high and return into the slab, clear of the opening.
    for x,z,r,m in [(8320,253,11,'CopperDark'),(8320,211,14,'Copper')]:
        tube(a,m,(x,-2685,z),(x,-1210,z),r,24)
        for y in (-2675,-2230,-1710,-1220):
            a.panel('Struct','x',8302,8319,y-11,y+11,z-r-5,z+r+5,4)
            collar(a,(x,y,z),Y,r)
    for y in (-2686,-1213):
        a.panel('Steel','y',y-9,y+9,8301,8340,188,272,6)
    for y in (-2470,-1680,-1320):ceiling(a,8500,y)

def bake(n,update=False):
    d=actors()
    assert b['ue'].get_editor_world().get_outermost().get_name()==lab and n in groups
    assert db.does_asset_exist(b['wet'])
    m=b['materials'](d)
    a=A(n,centre[n])
    globals()[n](a)
    assert all(m[k] for k in a.parts) and 'LampAmber' not in a.parts
    return b['write_mesh'](n,a,m,dest(n),update)


# Local overrides survive save/reload without changing the shared signal material
# or the fitted collision on production core meshes.
finish={
    'Z5_Outlet':'Light','Z5_Rim':'Steel','Z1_Decks':'Light',
    'Z1_Observation':'Alu','Z1_Collector':'Alu','Kiln_Crown':'Steel',
    'Z1_Injection':'Copper','Z1_Dynamo':'Copper','Z1_ReturnYoke':'Copper',
    'Z1_Receiver':'Alu'}
captions={
    'CX_JunctionSign':'<   CORE      /      PUMP HALL   >',
    'CX_SouthSign':'<    CORE','CX_DropSign':'CORE    >',
    'Z5_Outlet_Sign0':'LOWER ACCESS','Z5_Outlet_Sign1':'Z1   CORE'}
lights={
    'Header':[(b['pale'],50),((.76,.86,1),51)],
    'Race':[((.75,.87,1),55),((.8,.9,1),68),((.85,.92,1),44)],
    'Lift':[((.8,.91,1),58)]}

def floor(d):
    a=d['Blue_Stairs_Flight1']
    c=a.static_mesh_component
    sm=u.load_asset(dest('Flight'))
    assert sm and c.static_mesh.get_name() in ('Cube',sm.get_name())
    assert c.get_collision_profile_name()=='BlockAll' and a.get_actor_enable_collision()
    a.modify()
    c.modify()
    c.set_editor_property('override_materials',[])
    assert a.set_actor_transform(u.Transform(u.Vector(*centre['Flight'])),False,True)
    if c.static_mesh!=sm:assert c.set_static_mesh(sm)

def fit(d,n):
    a=d['Z5_'+n]
    c=a.static_mesh_component
    sm=u.load_asset(dest(n))
    assert sm and c.static_mesh.get_path_name().split('.')[0] in (b['path'](n),dest(n))
    assert not any(c.get_editor_property('override_materials'))
    assert a.get_actor_location().to_tuple()==centre[n]
    a.modify()
    c.modify()
    if c.static_mesh!=sm:assert c.set_static_mesh(sm)
    for i,(col,cd) in enumerate(lights.get(n,[])):
        lamp=d[f'Z5_{n}_Light{i}']
        l=lamp.light_component
        lamp.modify()
        l.modify()
        if n=='Race' and i==2:
            lamp.set_actor_location_and_rotation(u.Vector(8500,-1320,276),u.Rotator(pitch=-82,yaw=-90),False,True)
        if n=='Lift':
            lamp.set_actor_location_and_rotation(u.Vector(8000,-2050,279),u.Rotator(pitch=-80,yaw=90),False,True)
        l.set_editor_property('specular_scale',.32)
        l.set_light_color(u.LinearColor(*col,1))
        l.set_intensity(cd)
        l.set_editor_property('attenuation_radius',845. if (n,i)==('Race',2) else float(b['lights'][n][i][5]))

def trim(d):
    m=b['materials'](d)
    out=[]
    for name,key in finish.items():
        a=d[name]
        c=a.static_mesh_component
        slots=c.static_mesh.get_editor_property('static_materials')
        ids=[i for i,v in enumerate(slots) if v.material_interface.get_name()=='MI_TH_LampAmber']
        assert len(ids)==1,(name,ids)
        i=ids[0]
        if c.get_material(i)==m[key]:continue
        assert c.get_material(i)==slots[i].material_interface,name
        a.modify()
        c.modify()
        c.set_material(i,m[key])
        out.append(name)
    return out

def signs(d):
    for name,caption in captions.items():
        a=d[name]
        a.modify()
        a.text_render.modify()
        a.text_render.set_text(caption)
    a=d['Z5_Lift_Sign0']
    a.modify()
    a.text_render.modify()
    a.text_render.set_text('')
    a.set_actor_hidden_in_game(True)

def apply(stage):
    d=actors()
    assert stage in (*groups,'Outlet','Rim','Finish')
    if stage in ('Flight','Drain'):
        # Change the support and the walking finish together, never leave
        # a tread spanning the old slope on disk.
        assert all(db.does_asset_exist(dest(n)) for n in ('Flight','Drain','Lift','Header'))
        floor(d)
        for n in ('Drain','Lift','Header'):fit(d,n)
        signs(d)
    elif stage in ('Lift','Header','Race'):
        fit(d,stage)
    else:
        trim(d)
        signs(d)
    assert b['le'].save_current_level()
    return stage

