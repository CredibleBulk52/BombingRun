"""The Fault. Independent mesh variants, current BlueFidelity duplicate only."""
from pathlib import Path
from math import sin, cos, floor
import random, runpy
import unreal as u

b=runpy.run_path(str(Path(__file__).with_name('build.py')))
g=b['geo']
k=g['k']
F=k['F']
A,tube,ring,lathe,collar,X,Y,Z,NY=[g[t] for t in
    'A tube ring lathe collar X Y Z NY'.split()]
lab=b['trial']
scan='/Game/Fab/Megascans/Surfaces/Icelandic_Lava_Rock_tfyhfgzl/Medium/tfyhfgzl_tier_2/Materials/MI_tfyhfgzl'
def dest(n):return b['folder']+'Fault/SM_Fault_'+n

def sat(v):return min(1.,max(0.,v))
def ramp(a,b,v):
    t=sat((v-a)/(b-a))
    return t*t*(3-2*t)

# The upper end face folds inward along this fault. All sections are continuous
# height fields over their supporting concrete, including the incandescent vein.
def fissure(z):
    return (8482-.54*z+21*sin(.037*z)+9*sin(.084*z)+3*sin(.31*z),
            (7+5*sin(.046*z)+3*cos(.13*z))*ramp(-214,-131,z)*ramp(299,239,z))

def strata(x,z):
    # Sheared, weathered column joints. Vary the height of each slab as
    # well as its bedding angle so there is no repeating course of blocks.
    a=(x-.18*z+5*sin(z*.052+x*.037)+1.8*sin(.18*x+.24*z))/63
    h=(z+.24*x+8*cos(.033*x-.02*z)+2*sin(.15*x-.06*z))/117
    best=second=100.
    for i in range(floor(a)-1,floor(a)+2):
        for j in range(floor(h)-1,floor(h)+2):
            v=sin(i*127.1+j*311.7)*43758.5453
            r=v-floor(v)
            w=sin(i*231.7-j*152.4)*9381.679
            s=w-floor(w)
            dx=a-i-.12-.76*r
            dy=h-j-.12-.76*s
            d=max(abs(dx),abs(dy),.68*abs(dx-dy),.78*abs(dx+dy))
            if d<best:
                best,second=d,best
                slab=.33+.43*r+.29*s+.34*dx-.27*dy
            else:second=min(second,d)
    return sat(slab*(.31+.69*ramp(.005,.17,second-best))+.07*cos(2*a+8*h))

def stone(a,end=False):
    rng=random.Random(537 if end else 315)
    # Nonuniform sampling along the lips keeps the deep angled seam continuous.
    # Anchor a denser strip around the vein rather than tessellating the whole wall.
    rows=[]
    for j in range(101):
        z=-502+j*8.04
        if end:
            c,r=fissure(z)
            c=min(8630,max(8355,c))
            r=max(.35,r)
            xs=[8299+(c-r-8299)*i/32 for i in range(33)]
            xs.extend(c+r+(8701-c-r)*i/32 for i in range(33))
        else:xs=[-2700+1500*i/160 for i in range(161)]
        row=[]
        for i,x in enumerate(xs):
            zz=z
            if not end and i not in (0,len(xs)-1):
                x+=rng.uniform(-2.,2.)
                zz+=rng.uniform(-1.65,1.65)
            f=strata(x,zz)
            if end:
                depth=3+3*f+ramp(-208,-112,zz)*(10+46*f)
                if x>8600 and -298<zz<-207:
                    depth*=1-.8*ramp(8600,8626,x)
                depth*=.15+.85*ramp(0,32,min(x-8299,8701-x))
                depth=1.5+(depth-1.5)*ramp(0,20,abs(x-c)-r)
                p=(x,-1200-depth,zz)
            else:
                rise=zz+200+.25*min(x+2700,1200)
                cap=ramp(243,393,rise)*ramp(0,132,min(x+2700,-1200-x))
                depth=4+8*f+cap*(6+24*f)
                depth*=.13+.87*ramp(0,36,x+2700)
                p=(8300+depth,x,zz)
            row.append((p,(x/200+.027*sin(zz*.015),-zz/200+.033*cos(x*.013))))
        rows.append(row)
    surface(a,rows,NY if end else X,rng,end)

def surface(a,rows,outward,rng,end=False):
    # Shared vertex normals soften erosion while retaining hard breaks on steep facets.
    points=[v for row in rows for v in row]
    sums=[(0.,0.,0.) for v in points]
    faces=[]
    n=len(rows[0])
    for j in range(len(rows)-1):
        for i in range(n-1):
            l=j*n+i
            ids=[l,l+1,l+n+1,l+n]
            if rng.random()<.5:ids=ids[1:]+ids[:1]
            mat='Basalt'
            if end and i==32 and fissure(rows[j][0][0][2]+4)[1]>.45:mat='Melt'
            for tri in (ids[:3],[ids[0],ids[2],ids[3]]):
                p,q,r=[points[t][0] for t in tri]
                normal=F['norm'](F['cross'](F['sub'](q,p),F['sub'](r,p)))
                assert F['dot'](normal,outward)>0
                faces.append((tri,normal,mat))
                for t in tri:sums[t]=F['add'](sums[t],normal)
    smooth=[F['norm'](v) for v in sums]
    for tri,normal,mat in faces:
        verts,ns,uv,indices=a.parts[mat]
        start=len(verts)
        for t in tri:
            p,coord=points[t]
            verts.append(F['sub'](p,a.origin))
            ns.append(smooth[t] if F['dot'](smooth[t],normal)>.79 else normal)
            uv.append(coord)
        indices.append((start,start+2,start+1))

def anchor(a,p,n):
    lathe(a,'Struct',p,n,[(-42,0),(-42,14),(-1,14),(1,12),(1,0)],8)
    ring(a,'Alu',p,n,1,2,5,9,n=16)
    lathe(a,'CopperDark',p,n,[(0,0),(0,5),(5,5),(6,4),(6,0)],6)

def Race(a):
    stone(a,True)
    stone(a)
    # Cast wall with a dark toe following grade and one long rising copper main.
    a.box('Form',8697,8701,-2700,-1500,-502,301)
    for m,x,end,h,H in [('Struct',8693,8698,-7,45),('Steel',8690,8694,34,47),
                         ('Amber',8689,8691,39,42),('Teal',8696,8698,155,186),
                         ('Light',8695.8,8697,179,182),('Steel',8300,8314,-6,37),
                         ('Struct',8300,8313,37,44),('CopperDark',8313,8315,27,33)]:
        a.prism(m,'x',x,end,[(-2700,h-200),(-1500,h-500),(-1500,H-500),(-2700,H-200)])
    a.box('Steel',8300,8314,-1500,-1201,-505,-463)
    a.box('Struct',8300,8313,-1500,-1201,-463,-456)
    a.box('CopperDark',8313,8315,-1500,-1201,-473,-467)
    a.panel('Steel','x',8299,8314,-2700,-2676,-201,301,6)
    a.panel('Light','x',8314,8315,-2696,-2691,-192,290)
    for y in (-2520,-2080,-1640):
        z=-200-(2700+y)/4
        a.panel('Steel','x',8688,8697,y-50,y+50,z+8,z+30,4)
        a.panel('LampAmber','x',8687,8688,y-37,y+37,z+15,z+21,2)
    axis=F['norm']((0,1,-.25))
    for z0,r,m in ((216,16,'Copper'),(262,7,'CopperDark')):
        def pipe(y):return (8678,y,z0-(y+2700)/4)
        tube(a,m,pipe(-2684),pipe(-1516),r,28)
        for y in (-2676,-2350,-1940,-1524):
            x,_,z=pipe(y)
            a.panel('Steel','x',8677,8699,y-11,y+11,z-r-6,z+r+6,5)
            collar(a,(x,y,z),axis,r)
    for y in (-2684,-1516):
        z=216-(y+2700)/4
        a.panel('Struct','x',8658,8698,y-11,y+11,z-25,z+60,6)
    for y in (-2450,-1880):
        z=-200-(y+2700)/4
        # Recessed steel rock straps and compression plates.
        a.panel('Struct','x',8301,8312,y-8,y+8,z+41,z+310,4)
        anchor(a,(8313,y,z+91),X)
        anchor(a,(8313,y,z+234),X)
        anchor(a,(8341,y,z+414),X)
    # Keep the wayfinding kit at its authored coordinates. The plate is solid
    # and meets the back of the cosmetic sign without covering its arrow.
    a.panel('Steel','y',-1207.95,-1199,8368,8578,-348,-270,8)
    for x in (8384,8562):
        for z in (-342,-276):
            lathe(a,'Alu',(x,-1207,z),NY,[(0,0),(0,2.8),(2,2.8),(2,0)],6)
    # Frame the existing cyan route glow without entering the slot at x >= 8700.
    a.panel('Struct','y',-1204,-1199,8622,8699,-280,-219,6)
    for z in (-274,-226):
        a.box('Steel',8629,8698,-1207,-1203,z-3,z+3)
    for y in (-2470,-1680):
        a.box('Steel',8395,8605,y-22,y+22,293,301,8)
        a.box('Lamp',8422,8578,y-10,y+10,291,293,4)

lights={'Header':b['lights']['Header'],
        'Lift':[((8000,-2010,279),-31,90,(1,.76,.55),76,690,208,27)],
        'Race':[
    ((8500,-2470,279),-72,90,(.64,.79,1),64,810,155,25),
    ((8500,-1680,274),-73,90,(1,.84,.67),72,990,140,25),
    ((8500,-1370,-46),8,94,(1,.105,.018),29,630,42,235)]}

def actors():
    d=b['actors']()
    assert b['ue'].get_editor_world().get_outermost().get_name()==lab
    assert 'WF_SumpRace_Panel' in d and 'WF_SumpHeader_Panel' in d
    return d

def bake(n='Race',update=False):
    d=actors()
    assert n in lights
    assert b['db'].does_asset_exist(b['wet']) and b['db'].does_asset_exist(scan)
    if not update:assert not b['db'].does_asset_exist(dest(n))
    m=b['materials'](d)
    m['Basalt']=u.load_asset(scan)
    if n=='Race':
        F['_mi'].__globals__['MAT_DIR']=b['folder']+'Fault'
        m['Melt']=F['_mi']('MI_Fault_Seam',u.load_asset('/Game/BombingRun/Induction/CoreZ1/M_Z1_Magma'),{'Gain':4.5})
    a=A(n,g['centres'][n])
    globals()[n](a)
    assert all(m[key] for key in a.parts)
    return b['write_mesh'](n,a,m,dest(n),update)

def apply(n='Race',restore=False):
    d=actors()
    assert n in lights
    a=d['Z5_'+n]
    c=a.static_mesh_component
    assert c.static_mesh.get_path_name().split('.')[0] in (b['path'](n),dest(n))
    sm=u.load_asset(b['path'](n) if restore else dest(n))
    assert sm and c.get_collision_profile_name()=='BlockAll'
    specs=(b['lights'] if restore else lights)[n]
    assert len(specs)==len(b['lights'][n])
    a.modify()
    c.modify()
    if sm!=c.static_mesh:assert c.set_static_mesh(sm)
    for i,(p,pitch,yaw,col,cd,r,w,h) in enumerate(specs):
        lamp=d[f'Z5_{n}_Light{i}']
        l=lamp.light_component
        lamp.modify()
        l.modify()
        lamp.set_actor_location_and_rotation(u.Vector(*p),u.Rotator(pitch=pitch,yaw=yaw),False,True)
        l.set_light_color(u.LinearColor(*col,1))
        l.set_intensity(cd)
        for key,value in [('attenuation_radius',r),('source_width',w),('source_height',h)]:
            l.set_editor_property(key,float(value))
    if n=='Lift':
        sign=d['Z5_Lift_Sign0']
        sign.modify()
        sign.text_render.modify()
        sign.set_actor_location(u.Vector(8000,-1516 if restore else -1544,276),False,True)
        sign.text_render.set_text(b['labels']['Lift'][0][0] if restore else 'G 05    /    WELLHEAD')
    assert b['le'].save_current_level()
    return sm.get_path_name()

def verify():
    d=actors()
    checks=runpy.run_path(str(Path(__file__).with_name('verify.py')))
    for n,specs in lights.items():
        a=d['Z5_'+n]
        c=a.static_mesh_component
        sm=c.static_mesh
        assert sm.get_path_name().split('.')[0]==dest(n)
        assert a.get_actor_enable_collision() and c.get_collision_profile_name()=='BlockAll'
        body=sm.get_editor_property('body_setup')
        assert body.get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        assert all(c.get_material(i) for i in range(c.get_num_materials()))
        for i,(p,_,_,_,_,r,_,_) in enumerate(specs):
            lamp=d[f'Z5_{n}_Light{i}']
            assert lamp.get_actor_location().to_tuple()==p
            assert lamp.light_component.get_editor_property('attenuation_radius')==r
    for x in (8356,8644):
        checks['clear']((x,-2650,-107.5),(x,-1550,-382.5))
    for p,q,axis,lo,hi in [((8500,-2100,-187),(8200,-2100,-187),0,8300,8320),
                           ((8000,-1840,106),(8000,-1490,106),1,-1542,-1520),
                           ((8460,-1440,-338),(8460,-1190,-338),1,-1212,-1206)]:
        v=checks['surface'](p,q)[axis]
        assert lo<=v<=hi,(p,v)
    return 'Fault verified'

def backing(a,west):
    rng=random.Random(856 if west else 430)
    rows=[]
    for j in range(39 if west else 64):
        z=(-2 if west else -202)+8*j
        row=[]
        for i in range(51 if west else 114):
            x=(7800 if west else 8701)+i*(8 if west else -8)
            f=strata(x+512,z)
            if west:
                relief=1+ramp(7800,7845,x)*(3+13*f)
                p=(x,-1500-relief,z)
            else:
                p=(x,-3200+3+11*f,z)
            row.append((p,(x/200,-z/200)))
        rows.append(row)
    surface(a,rows,NY if west else Y,rng)

def Header(a):
    backing(a,False)
    g['header_lines'](a)
    # Keep the drop, the cyan header and the wayfinding kit. Continue the
    # retaining wall and its painted stripe around the landing.
    a.box('Form',8697,8701,-3199,-2700,-201,301)
    for m,x,z,Z1 in [('Struct',8693,-201,-155),('Teal',8696,-45,-14),('Light',8695.8,-21,-18)]:
        a.panel(m,'x',x,8697.5,-3170,-2700,z,Z1)
    a.panel('Steel','x',8685,8698,-3046,-2804,-5,94,11)
    for y in (-3032,-2818):
        a.panel('LampAmber','x',8683,8685,y-3,y+3,11,78,2)
    g['header_finish'](a)

def Lift(a):
    backing(a,True)
    # Mirrored cast face of the divider. Keep the open edge to the spine.
    a.box('Form',8197,8201,-2699,-1500,-202,301)
    for m,x,h,H in [('Struct',8190,-8,37),('Steel',8187,27,34),
                    ('Teal',8196,155,186),('Light',8195.8,179,182)]:
        a.prism(m,'x',x,8198,[(-2699,h-200),(-1500,h),(-1500,H),(-2699,H-200)])
    for x in (7880,8110):
        a.box('Steel',x-16,x+16,-2699,-1501,297,301)
        for y in (-2560,-2110,-1660):a.box('Lamp',x-7,x+7,y-77,y+77,296,297)
    # Part-embedded casing. The old circular pump projected 42 cm.
    # Recess the back of the pipe inside the retaining wall.
    axis=(8000,-1476,0)
    def shell(m,z,h,r):
        lathe(a,m,axis,Z,[(z,20),(z,r-2),(z+2,r),(z+h-2,r),(z+h,r-2),(z+h,20)],64,107,253)
    shell('Struct',-5,307,51)
    for bottom in (49,157):
        for i in range(7):
            shell('Copper',bottom+10*i,9,56)
        for h in (bottom-7,bottom+71):shell('LampAmber',h,6,53)
    for z in (22,139,246):
        shell('Steel',z-15,30,65)
        shell('Alu',z-4,8,66)
        for s in (-1,1):
            x=8000+s*88
            a.panel('Struct','y',-1535,-1500,x-42,x+42,z-16,z+16,8)
            a.panel('Light','y',-1538,-1534,x-26,x+26,z-10,z+10,6)
            for dx in (-15,15):
                lathe(a,'Steel',(x+dx,-1537,z),NY,[(0,0),(0,5),(4,5),(4,0)],6)
    for s in (-1,1):
        x=8000+s*116
        tube(a,'CopperDark',(x,-1518,-6),(x,-1518,302),12,24)
        for z in (80,194):
            collar(a,(x,-1518,z),Z,12)
            a.panel('Steel','y',-1515,-1499,x-15,x+15,z-15,z+15,4)
        for z in (28,136,245):
            anchor(a,(8000+164*s,-1518,z),NY)
    a.panel('Ink','y',-1542,-1521,7877,8123,261,294,7)

