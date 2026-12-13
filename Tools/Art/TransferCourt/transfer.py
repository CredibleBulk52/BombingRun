"""Induction transfer court. Run via runpy, then build() in the dedicated study only. Centimetres."""
from pathlib import Path
from math import sin,cos,radians,pi,sqrt
import io,runpy,unreal as u
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
K=SimpleNamespace(**runpy.run_path(str(HERE.parent/'induction_kit.py')))
base='/Game/BombingRun/Induction/'
out=base+'TransferCourt'
maps='/Game/BombingRun/Maps/'
name='Lvl_BRInduction_TransferCourt'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
ed,db,les=K.eas,K.db,K.les
assert not les.is_in_play_in_editor() and world.get_path_name().split('.')[0]==maps+'Induction_Studies/'+name
assert set(l.get_outer().get_name() for l in u.EditorLevelUtils.get_levels(world))=={name,'Lvl_BRInduction_VolcanicDusk_Art'}
assert db.does_asset_exist(maps+'Induction_Milestones/Lvl_BRInduction_Milestone_PreTransferCourt')
P=K.Pass(name,out,'Induction/Transfer','TransferCourt','TC_')
assert les.get_current_level().get_outer()==world
A={a.get_actor_label():a for a in P.actors()}
assert A['Ball'].get_actor_location().length()==330
api=u.MaterialEditingLibrary
def shader(key,src):
    path=out+'/M_'+key
    m=u.load_asset(path) if db.does_asset_exist(path) else db.duplicate_asset(base+src,path)
    n=api.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
    code=(HERE/(key+'.hlsl')).read_text(encoding='utf-8-sig')
    if n.get_editor_property('code')!=code:
        m.modify()
        n.modify()
        n.set_editor_property('code',code)
        api.recompile_material(m)
        assert db.save_loaded_asset(m,False)
    return m
def materials():
    paths={'TeamB':'Surfaces2/MI_S2_Cobalt','TeamR':'Court/MI_PaintRed','Melt':'Collector/M_Kiln_Melt',
           'Oxide':'BasinFX/M_Basin_Oxide','Hot':'BasinFX/MI_Basin_Bright','Black':'BasinFX/MI_Basin_Black'}
    for key in 'SteelDark SteelLight Bone Ink Structural TowerPlate Graphite'.split():paths[key]='Surfaces2/MI_S2_'+key
    for key in ('CourtA','CourtB','CourtC','Cladding','CastLight','Graphite_Authored'):
        paths[key]='Surfaces2/MI_S2_'+key
    for key in 'Copper CopperDark Porcelain Alu Rubber SafetyYellow LampAmber LampGreen PaintLight LampBlue ScreenCyan DialFace'.split():
        paths[key]='TransformerHall/Materials/MI_TH_'+key
    extra={k:u.load_asset(base+v) for k,v in paths.items()}
    assert all(extra.values()),[k for k,v in extra.items() if not v]
    extra.update(Flux=shader('Flux','Collector/M_Kiln_Melt'),Mist=shader('Mist','BasinFX/M_Basin_Air'))
    K.load_mats(extra)
def remove(test):
    for n,a in list(A.items()):
        if test(n):
            assert a.get_level()==les.get_current_level() and ed.destroy_actor(a),n
            del A[n]
def solid(a):
    c=a.static_mesh_component
    sm=c.static_mesh
    if sm.get_path_name().startswith(out+'/'):
        bs=sm.get_editor_property('body_setup')
        bs.modify()
        bs.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        bs.set_editor_property('double_sided_geometry',True)
        assert db.save_loaded_asset(sm,False)
    else:assert sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
    c.modify()
    a.set_actor_enable_collision(True)
    c.set_collision_profile_name('BlockAll')
    return a
def bake(g,block=True):
    a=P.bake(g)
    if block:solid(a)
    else:a.static_mesh_component.set_cast_shadow(False)
    return a
def fit(a,x,y,z,yaw=0,scale=(1,1,1)):
    c=a.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    a.set_actor_location_and_rotation(K.V((x,y,z)),u.Rotator(yaw=yaw),False,True)
    a.set_actor_scale3d(K.V(scale))
    c.set_mobility(u.ComponentMobility.STATIC)
    return a
def clone(key,path):
    dest=out+'/SM_'+key
    if not db.does_asset_exist(dest):
        assert db.duplicate_asset(path,dest)
    return dest
def lamp(n,x,y,z,power,radius,rgb):
    a=ed.spawn_actor_from_class(u.PointLight,K.V((x,y,z)))
    P.tag_actor(a,n)
    c=a.root_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    for k,v in dict(intensity_units=u.LightUnits.UNITLESS,use_inverse_squared_falloff=False,intensity=power,
            light_falloff_exponent=2.5,source_radius=42.,attenuation_radius=float(radius),cast_shadows=False,
            volumetric_scattering_intensity=.18,light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255)).items():
        c.set_editor_property(k,v)
    a.set_actor_enable_collision(False)
def xy(x,y,r,a):
    return x+r*cos(radians(a)),y+r*sin(radians(a))
def local(x,y,a,dx,dy):
    c,s=cos(radians(a)),sin(radians(a))
    return x+dx*c-dy*s,y+dy*c+dx*s
def radial(g,m,a,r0,r1,w,z0,z1,x=0,y=0,shift=0):
    g.prism(m,[local(x,y,a,i,j+shift) for i,j in [(r0,-w),(r1,-w),(r1,w),(r0,w)]],z0,z1)
def pipe(g,m,p,q,r,N=12):
    p,q=K.V(p),K.V(q)
    d=(q-p).normal()
    h=d.cross(u.Vector(0,0,1) if abs(d.z)<.9 else u.Vector(0,1,0)).normal()
    v=d.cross(h)
    circle=[h*(r*cos(i*2*pi/N))+v*(r*sin(i*2*pi/N)) for i in range(N)]
    g.solid(m,[[(o+t).to_tuple() for t in circle] for o in (p,q)])
def central():
    remove(lambda n:n in ('Court_WellHead','CentrePlatform','Induction_LaunchTable','Induction_LaunchFill') or n.startswith('TC_Heart'))
    a=K.Asm('Heart',(0,0,0))
    # Three continuous bearing surfaces with recessed induction cells.
    a.lathe('SteelDark',0,0,[(0,869),(9,874),(30,874),(39,865),(46,821),(191,821),(199,865),(214,874),(231,874),(245,863)],96)
    a.ring('CopperDark',0,0,862,875,21,27,96,0)
    a.ring('Flux',0,0,863,876,202,208,96,0)
    a.ring('Alu',0,0,864,875,220,225,96,0)
    for i in range(16):
        t=i*22.5
        for j in range(8):
            z=50+j*18
            for k in range(4):
                a.ring_seg('Copper' if j%3 else 'CopperDark',0,0,819,852,t-9+k*4.5,t-4.5+k*4.5,z,z+13)
        radial(a,'Structural',t+11.25,796,871,36,32,200)
        radial(a,'Alu' if i%4 else 'SafetyYellow',t+11.25,868,874,24,49,184)
        radial(a,'Rubber',t+11.25,873,875,8,78,161)
        radial(a,'LampAmber',t+11.25,874,876,4,91,149)
        for off in [-67,67]:
            x,y=local(0,0,t,845,off)
            a.lathe('SteelDark',x,y,[(40,14),(199,14)],12)
            for j in range(7):
                z=52+j*20
                a.lathe('Porcelain',x,y,[(z,15),(z+4,21),(z+9,21),(z+14,15)],12)
        # Interleaved pole shoes over a recessed copper secondary.
        for k in range(4):
            u0=t-11.25+5.625*k
            for r,h,mat in [(175,220,'SteelDark'),(220,237,'Copper'),(237,253,'Ink'),(253,273,'Flux'),
                (273,322,'SteelLight'),(322,350,'Structural'),(350,492,'Ink'),(492,520,'Alu'),
                (520,555,'SteelDark'),(555,589,'CopperDark'),(589,603,'Flux'),(603,614,'SteelLight'),
                (614,697,'Structural'),(697,722,'Ink'),(722,823,'Walk'),(823,843,'SteelDark'),(843,862,'Alu')]:
                a.ring_seg(mat,0,0,r+.6,h-.6,u0,u0+5.625,244,246 if r==350 else 250,.65)
            for r in (362,395,428,461):
                a.ring_seg('Copper',0,0,r,r+18,u0,u0+5.625,245,248.4,.22)
        for j in range(5):
            angle=t+(j-2)*4.5
            radial(a,'SteelLight' if j!=2 else 'Porcelain',angle,344,498,9,246.5,250.9)
        radial(a,'SteelDark',t,313,549,28,248.8,251.6)
        radial(a,'CopperDark',t,336,510,20,251,252.3)
        radial(a,'Flux',t,369,477,6,252,252.9)
        for r in (328,530):
            px,py=xy(0,0,r,t)
            a.lathe('Alu',px,py,[(251,10),(253,10)],8)
            a.lathe('Ink',px,py,[(252,5),(253.5,5)],6)
        for j in range(9):
            radial(a,'Bone' if j%4 else 'Copper',t+(j-4)*2.25,561,587 if j%4==0 else 576,2.8,249,250.9)
        for j in range(7):
            radial(a,'Rubber',t+(j-3)*2.5,624,683,8,249,250.5)
        for offset in [-8,8]:
            for r in [295,848]:
                x,y=xy(0,0,r,t+offset)
                a.lathe('Ink',x,y,[(249,6),(250.6,6)],8)
                a.lathe('Alu',x,y,[(250.3,3.7),(251,3.7)],6)
        for j in (-1,1):
            a.prism('SafetyYellow' if i%4 else 'Porcelain',
                    [local(0,0,t,x,y*j) for x,y in ((742,3),(785,67),(811,67),(768,3))],249,250.9)
    a.lathe('Flux',0,0,[(244,173),(250,173)],64)
    for i in range(12):
        t=i*30
        a.ring_seg('Copper',0,0,124,162,t+1,t+22,249,251.4)
        a.ring_seg('SteelLight',0,0,135,151,t+3,t+20,251,252.4)
        radial(a,'Ink',t+11,132,211,11,249,253)
        radial(a,'Flux',t+11,153,196,4,252,253.7)
        radial(a,'Porcelain',t+26,127,169,5,249,250.9)
    bake(a)
    lamp('HeartPole',0,0,374,2.8,530,(121,217,255))
    for i in range(8):
        x,y=xy(0,0,1010,i*45)
        lamp('HeartWash'+str(i),x,y,145,2.4,505,(255,167,102) if i%2 else (176,216,255))

def outdoor_bank():
    # Reuse the hall's machine, without the overlapping wall recess. The hall
    # builder writes a stage log even for an empty run. Keep that log in memory.
    hall=runpy.run_path(str(HERE.parent/'TransformerHall'/'transformer_hall.py'),
                        init_globals={'STAGES':[], 'open':lambda *a:io.StringIO()})
    x0,x1,yb=hall['T2']
    xc=(x0+x1)/2
    g=hall['Asm']('WeatherBank',(xc,700,700))
    hall['transformer'](g,x0,x1,yb,True)
    # Butt-jointed shell. Each exterior plane belongs to just one panel.
    # Leave the tank, floor, high voltage bus and walkable roof in their original positions.
    g.box('Graphite',x0+6,x1-6,yb,yb+3,400,1196)
    for j in (-1,1):
        def wall(m,a,b,y0,y1,z0,z1):
            g.box(m,*sorted((xc+j*a,xc+j*b)),y0,y1,z0,z1)
        wall('Graphite',319,325,yb,900,400,1196)
        wall('Steel',298,319,875,900,400,1146)
        wall('Glow',316,320,830,836,470,1130)
        wall('Light',323,329,876,895,419,1170)
    g.box('Steel',x0+6,x1-6,870,900,1146,1196)
    g.box('Light',x0+15,x1-15,895,903,1149,1156)
    g.box('Ink',x0+33,x1-33,840,873,1147,1153)
    g.box('Lamp',x0+40,x1-40,849,864,1144,1149)
    g.box('Ink',x0,x1,yb,900,1196,1198)
    # Recessed joints between the roof service panels. The player surface stays at 4.88 m.
    for i in range(3):
        left=x0+16+208*i
        g.box('Steel',left,left+202,464,886,1198,1200)
    for y in (451,888):
        g.box('Cobalt',x0+1,x1-1,y,y+11,1198,1200)
    for j in (-1,1):
        wall('Light',312,324,464,886,1198,1200)
    source=A['TH_T2'].static_mesh_component.static_mesh
    mats={str(t.material_slot_name):t.material_interface for t in source.get_editor_property('static_materials')}
    mesh=u.DynamicMesh()
    names=list(g.parts)
    for i,(v,n,uv,t) in enumerate(g.parts.values()):
        mesh.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(vertices=v,normals=n,uv0=uv,triangles=t),i)
    dest=out+'/SM_WeatherBank'
    P.save_mesh(mesh,dest,[mats[n] for n in names],names)
    return dest,names.index('Glow'),names.index('Cobalt')

def equipment():
    path,glow,paint=outdoor_bank()
    remove(lambda n:n.startswith(('TC_Station','Court_ChestPanel_','Court_ValveChest_','Study_ValveChest')))
    gen=clone('Generator',K.MB+'PROP/MACHINE/SM_POWER_GENERATOR_01')
    for s,side in [(1,'B'),(-1,'R')]:
        # Lift the actual transformer hall's secondary bank onto an insulated diagonal mounting.
        lab='Station'+side
        x,y,ang=1530*s,730*s,62+(180 if s<0 else 0)
        g=K.Asm(lab+'Shoe',(0,0,0),team=side)
        g.chamfer_block('SteelDark',-340,340,-248,206,0,24,49,4)
        g.chamfer_block('Team',-324,324,-234,192,24,34,38,3)
        g.chamfer_block('Alu',-317,317,-226,184,34,40,36,2)
        for j in (-1,1):
            for i in range(6):
                g.box('LampAmber',-211+i*75,-179+i*75,(-249 if j<0 else 205),(-247 if j<0 else 207),11,16)
        fit(bake(g),x,y,0,ang)
        bank=P.kit(lab+'Bank',path,(x,y,208),yaw=ang,scale=(.84,.84,.56),mats={glow:'Glow'+side,paint:'Team'+side})
        solid(bank)
        lamp(lab+'Work',*local(x,y,ang,0,347),330,3.85,635,(204,225,255))
        # Broad low flywheel island. The two cowlings leave an unbroken landing.
        x,y,ang=1850*s,-1120*s,-33+(180 if s<0 else 0)
        g=K.Asm(lab+'Stand',(0,0,0),team=side)
        g.chamfer_block('Graphite',-404,404,-184,184,0,18,62,4)
        g.chamfer_post('SteelLight',-395,395,-174,174,18,26,54)
        g.chamfer_block('SteelDark',-381,381,-154,154,26,44,45,6)
        # Cable divider and bearing blocks. Wrap only the ends of the generators.
        g.chamfer_post('Ink',-18,18,-127,127,44,227,9)
        for t in [-1,1]:
            b,e=sorted((t*337,t*378))
            g.chamfer_block('Structural',b,e,-129,129,37,218,12,4)
            b,e=sorted((t*376,t*382))
            for j in range(5):g.box('Alu',b,e,-88,88,70+j*26,77+j*26)
            for j in range(2):
                j0=-90+168*j
                g.box('LampAmber',b,e,j0,j0+12,186,203)
        g.chamfer_block('SteelDark',-390,390,-144,144,218,232,41,3)
        g.chamfer_block('Team',-385,385,-141,141,232,239,37,2)
        for j in range(6):
            g.rect_slab('Walk',-354+j*118,-236+j*118,-128,128,239,244,1,1)
        for t in [-1,1]:
            b,e=sorted((t*112,t*119))
            g.box('SafetyYellow',-326,326,b,e,243,244.4)
            # Paired coolant loops tied into the cast bearing blocks at both ends.
            for z,m in [(64,'Copper'),(88,'SteelLight')]:
                pipe(g,m,(-350,t*127,z),(350,t*127,z),7,12)
                for xx in (-325,-183,-12,12,183,325):
                    pipe(g,'Structural',(xx-6,t*127,z),(xx+6,t*127,z),10,12)
            b,e=sorted((t*122,t*140))
            for j in (-1,1):
                g.chamfer_block('Structural',j*325-14,j*325+14,b,e,39,221,5,1)
                g.box('SteelLight',j*325-9,j*325+9,*sorted((t*138,t*143)),116,201)
                g.box('LampAmber',j*325-4,j*325+4,*sorted((t*141,t*145)),147,193)
                pipe(g,'Structural',(j*271,t*129,45),(j*325,t*129,132),10,8)
            g.box('Team',-14,14,b,e,48,218)
            g.box('Ink',-8,8,*sorted((t*138,t*144)),63,200)
            for j in range(4):
                g.box('LampGreen' if j==3 else 'SteelLight',-5,5,*sorted((t*143,t*146)),86+24*j,98+24*j)
            for xx in (-178,178):
                g.box('Ink',xx-82,xx+82,*sorted((t*97,t*29)),243,244.6)
                for j in range(10):
                    p=xx-75+16*j
                    g.box('SteelLight',p,p+6,*sorted((t*91,t*35)),244.25,245.25)
        fit(bake(g),x,y,0,ang)
        for j in (-1,1):
            px,py=local(x,y,ang,178*j,0)
            solid(P.kit(lab+'Flywheel'+str(j),gen,(px,py,43),yaw=ang+(180 if j<0 else 0),scale=(.816,.895,.76)))
        lamp(lab+'Cool',*local(x,y,ang,0,283),215,3.2,493,(180,220,255))
        lamp(lab+'Hot',*local(x,y,ang,0,-285),144,2.3,438,(255,161,94))
def fitted(n):
    a=A[n]
    c=a.static_mesh_component
    if not c.static_mesh.get_path_name().startswith(out+'/'):
        dest=clone(n,c.static_mesh.get_path_name().split('.')[0])
        a.modify()
        c.modify()
        c.set_mobility(u.ComponentMobility.MOVABLE)
        assert c.set_static_mesh(u.load_asset(dest))
        c.set_mobility(u.ComponentMobility.STATIC)
    solid(a)
def gantries():
    remove(lambda n:n.startswith(('TC_Relay','Mid_PierVent_','Mid_RelayPier_','Study_RelayRamp')) or
           n in ('Court_CourtRelaysKept','Block_211','Block_212','Block_221','Block_222','Blue_FloatingPlatformColumn','Red_FloatingPlatformColumn'))
    for s,side in [(1,'B'),(-1,'R')]:
        # The walkable faces, including the former slot, now provide their own collision.
        for part in ('RelayDeck','RelayRamp','PipeHangers'):
            fitted('Mid_'+part+'_'+side)
        for part,num in [('Diaphragm',5),('ServicePipe',2),('DeckLamp',2)]:
            for i in range(num):fitted('Mid_'+part+'_'+side+'_'+str(i))
        pref='Relay'+side
        g=K.Asm(pref+'Column',(1300,-2500,0),s<0)
        x,y=1300,-2500
        g.lathe('Graphite',x,y,[(0,270),(23,270),(42,247),(76,239),(87,211)],32)
        g.lathe('Structural',x,y,[(85,206),(129,203),(155,179),(545,179),(583,210),(646,210)],32)
        g.lathe('SteelLight',x,y,[(646,218),(668,246),(689,246),(711,219)],32)
        for z,r,mat in [(66,244,'SafetyYellow'),(107,205,'Alu'),(569,204,'Alu'),(626,214,'LampAmber')]:
            g.ring(mat,x,y,r-16,r,z,z+7,32,0)
        for i in range(12):
            t=i*30
            radial(g,'SteelDark',t,171,217,33,74,656,x,y)
            radial(g,'Team' if i%3 else 'PaintLight',t,216,221,28,136,533,x,y)
            radial(g,'Rubber',t,219,223,13,398,509,x,y)
            for j in range(4):radial(g,'LampAmber' if j==0 else 'Alu',t,222,224,8,415+j*23,422+j*23,x,y)
            for j in [-1,1]:
                px,py=xy(x,y,191,t+15+j*4)
                pipe(g,'CopperDark' if j<0 else 'Copper',(px,py,117),(px,py,573),12)
        # Forked struts terminate in the longitudinal girders.
        for j in (-1,1):
            for t in (-1,1):
                p=(x+145*j,y+111*t,470)
                q=(x+494*j,y+198*t,756)
                pipe(g,'SteelLight',p,q,30,8)
                pipe(g,'SteelDark',(p[0],p[1],p[2]-63),(q[0]-30*j,q[1],q[2]-30),16,8)
                g.chamfer_block('Structural',q[0]-56,q[0]+56,q[1]-43,q[1]+43,733,805,9,2)
        bake(g)
        a=K.Asm(pref+'Bus',(1550,-2500,800),s<0)
        for j in [-1,1]:
            y=-2500+j*400
            for i in range(7):
                x=500+300*i
                # Porcelain end protectors and the exposed cable run between splice boxes.
                b,e=sorted((y-j*4,y+j*14))
                a.chamfer_block('Team',x+2,x+298,b,e,852,883,4,1)
                b,e=sorted((y+j*10,y+j*16))
                a.box('PaintLight',x+7,x+67,b,e,858,877)
                b,e=sorted((y+j*13,y+j*18))
                a.box('Glow',x+87,x+260,b,e,864,869)
                for z in (773,804):
                    pipe(a,'Copper' if z==804 else 'SteelLight',(x,y-j*15,z),(x+300,y-j*15,z),10)
                b,e=sorted((y-j*55,y+j*12))
                a.chamfer_block('Structural',x+3,x+39,b,e,747,855,6,2)
                # Diagonal outer web
                pipe(a,'Alu',(x+32,y+j*1,755 if i%2 else 845),(x+298,y+j*1,845 if i%2 else 755),10,8)
                b,e=sorted((y-j*97,y-j*58))
                a.box('Team',x+4,x+296,b,e,899,901.1)
                for k in range(3):
                    xx=x+17+18*k
                    a.prism('PaintLight',[(xx,b),(xx+7,b),(xx+25,e),(xx+18,e)],901,901.55)
            # Twin ramp power feeds and mounting shoes.
            def h(x):return (x+1420)*900/1920
            y=-2500+j*297
            for z,mat in [(25,'Copper'),(58,'SteelLight')]:
                pipe(a,mat,(-1220,y,h(-1220)-z),(500,y,h(500)-z),9,12)
            for i in range(9):
                x=-1230+195*i
                b,e=sorted((y-j*22,y+j*17))
                a.xsection('Structural',[x,x+26],b,e,lambda v:h(v)-84,lambda v:h(v)+4)
                b,e=sorted((y+j*16,y+j*18))
                a.xsection('LampAmber',[x+3,x+23],b,e,lambda v:h(v)-33,lambda v:h(v)-9)
                b,e=sorted((-2500+j*234,-2500+j*210))
                a.xsection('SafetyYellow',[x+6,x+83],b,e,lambda v:h(v),lambda v:h(v)+1.85)
            for x in [-1090,-820]:
                b,e=sorted((y-j*74,y-j*19))
                a.chamfer_post('SteelDark',x-33,x+33,b,e,0,h(x)-65,6)
                a.chamfer_post('Alu',x-47,x+47,b-6,e+6,0,15,9)
        bake(a)
        for j in (-1,1):
            lamp(pref+'Flood'+str(j),s*1290,s*(-2500+525*j),638,3.45,845,(148,191,255) if s>0 else (255,156,123))
        lamp(pref+'Slope',s*-565,s*-2500,697,3.75,1020,(198,220,255))
        lamp(pref+'Top',s*1460,s*-2500,1230,4.6,1220,(198,220,255))

def trenches():
    # Replace the survey's invisible boxes and rail extensions with the actual frame.
    old={'Block_'+str(i) for i in [8,9,13,14,114,115,116,143,144,145]}
    remove(lambda n:n in old or n in ('Red_SideCatwalkRail','Blue_SideCatwalkRail') or
           n.startswith(('Court_Channel_','Court_Stones_','Blue_SteppingStone_','Red_SteppingStone_','Study_Stepping','TC_Brine')))
    for s,side in [(1,'N'),(-1,'S')]:
        fitted('Mid_Catwalk_'+side)
        pref='Brine'+side
        g=K.Asm(pref+'Wells',(0,4000,0),s<0)
        for x in (-3300,-1600,0,1600,3300):
            y=4000
            g.lathe('Oxide',x,y,[(-631,231),(-549,231),(-515,184),(-145,184),(-116,212)],32)
            g.lathe('SteelDark',x,y,[(-116,219),(-91,242),(-46,249),(-9,249),(-2,242)],32)
            for z,r,m in [(-555,232,'Hot'),(-499,194,'Copper'),(-419,193,'SteelLight'),(-310,193,'CopperDark'),(-187,197,'SteelLight'),(-63,248,'LampAmber'),(-27,250,'Alu')]:
                g.ring(m,x,y,r-23,r,z,z+9,32,0)
            for i in range(12):
                t=i*30
                px,py=xy(x,y,195,t)
                pipe(g,'CopperDark' if i%3 else 'Alu',(px,py,-534),(px,py,-111),13)
                radial(g,'SteelDark',t,170,220,22,-165,-101,x,y)
                for j in range(3):
                    g.ring_seg('Tread',x,y,112,218,t+j*10,t+j*10+10,-4,0,1.)
                radial(g,'SafetyYellow',t,195,213,14,-1,.65,x,y)
            g.lathe('SteelLight',x,y,[(-3,110),(0,110)],32)
            g.ring('Alu',x,y,220,241,-3,0,32,0,1.)
            g.ring('Ink',x,y,68,82,-1,.45,32,0)
            g.ring('LampAmber',x,y,83,89,-1,.6,32,0)
            g.lathe('Walk',x,y,[(-1,61),(.45,61)],24)
            for j in range(8):
                px,py=xy(x,y,100,j*45)
                g.lathe('Copper',px,py,[(-1,5),(.85,5)],6)
        bake(g)
        # The inspection line sits below the ledge, away from the landing disks.
        g=K.Asm(pref+'Return',(0,4500,0),s<0)
        g.box('Graphite',-5300,5300,4500,4520,-1400,-555)
        for j in range(13):
            x=-5200+j*800
            for z,r,m in [(125,35,'Structural'),(54,22,'CopperDark'),(-85,45,'Oxide')]:
                pipe(g,m,(x,4440,z),(x+800,4440,z),r,16)
                for i in (20,740):
                    pipe(g,'SteelLight',(x+i,4440,z),(x+i+16,4440,z),r+5,16)
            g.chamfer_block('SteelDark',x+365,x+435,4381,4527,-173,314,12)
            g.box('SafetyYellow',x+372,x+428,4379,4383,109,189)
            g.box('LampAmber',x+380,x+420,4378,4381,133,165)
            # Bracket penetrates the inner flange and captures each pipe saddle.
            g.box('Alu',x+370,x+430,4388,4540,285,307)
        for x in (-5200,5200):
            g.chamfer_post('Graphite',x-58,x+58,4363,4580,-604,300,18)
        # Thermal taps terminate in the two vapor vents just below each elevated walkway.
        for x in (-1640,1640):
            g.lathe('SteelDark',x,4292,[(-630,43),(-287,43),(-270,58),(-244,58)],16)
            g.lathe('Ink',x,4292,[(-246,42),(-241,42)],16)
            g.ring('Hot',x,4292,44,57,-246,-241,16,0)
            pipe(g,'CopperDark',(x,4292,-423),(x,4520,-423),30)
        bake(g)
        g=K.Asm(pref+'Apron',(0,3500,0),s<0)
        for j in range(21):
            x=-5200+500*j
            # The exposed ledge has no landing below it.
            g.box('Structural',x,x+498,3497,3502,-604,-6)
            g.box('Oxide',x+12,x+486,3501,3506,-561,-91)
            g.box('CopperDark',x,x+498,3501,3508,-81,-44)
            for i in range(5):
                g.box('SteelDark',x+33+93*i,x+51+93*i,3505,3510,-555,-115)
            g.box('Hot',x,x+498,3500,3513,-594,-576)
        for j in range(12):
            x=-4440+j*800
            g.box('PaintLight',x-73,x+73,4492,4501,315,382)
            g.box('SteelDark',x-63,x+63,4489,4494,322,376)
            g.box('LampAmber',x-53,x+53,4487,4492,335,361)
            g.box('SafetyYellow',x-31,x+31,4694,4706,502,510)
        bake(g)
        g=K.Asm(pref+'Lava',(0,4000,-600),s<0)
        g.face('Melt',[(-5300,3500,-600),(5300,3500,-600),(5300,4520,-600),(-5300,4520,-600)],(0,4000,-610))
        bake(g,False)
        g=K.Asm(pref+'Air',(0,4000,-250),s<0)
        g.box('Mist',-5250,5250,3505,4495,-600,100)
        bake(g,False)
        for j,x in enumerate([-3500,-1500,0,1500,3500]):
            lamp(pref+'Rail'+str(j),s*x,4550*s,614,2.45,738,(196,221,255))
            lamp(pref+'Heat'+str(j),s*(x+285),4020*s,-232,4.2,900,(255,91,36))
def markings():
    deck=runpy.run_path(str(HERE/'switchyard.py'),init_globals={
        k:globals()[k] for k in ('A','K','remove','radial','local','xy','bake','radians')})
    deck['field']()

def build():
    materials()
    central()
    equipment()
    gantries()
    trenches()
    markings()
    dress()
    assert les.save_current_level()

def sign(key,words,x,y,z,yaw,h,pitch=0):
    a=ed.spawn_actor_from_class(u.TextRenderActor,K.V((x,y,z)),u.Rotator(yaw=yaw,pitch=pitch))
    P.tag_actor(a,'Plate'+key)
    t=a.text_render
    t.set_text(words)
    t.set_world_size(h)
    t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
    t.set_text_material(u.load_asset(base+'Wayfinding/M_WF_SignText'))
    t.set_text_render_color(u.Color(r=227,g=222,b=201,a=255))
    a.set_actor_enable_collision(False)
def jacket(g,j):
    for yy in (-185,147):
        def section(z,far):
            return [(j*p,q,z) for p,q in [(270,yy-16),(far,yy-16),(far,yy+16),(270,yy+16)]]
        g.solid('Structural',[section(21,334),section(84,334),section(152,308),section(385,308),section(463,285)])
        for m,u0,u1,w,b,h in [('Alu',307,311,11,158,382),('Ink',309,314,6,192,355),
                              ('LampAmber',313,315,3,310,347),('Team',313,336,13,52,75)]:
            g.box(m,*sorted((j*u0,j*u1)),yy-w,yy+w,b,h)
    for y in (-164,124):
        pipe(g,'CopperDark',(294*j,y,36),(294*j,y,352),11,16)
        for z in (59,99,162,276,334):
            pipe(g,'Alu',(294*j,y,z),(294*j,y,z+9),14,16)
    # Paired roof extractors. Shallow guards double as landing plates.
    x=j*128
    g.lathe('Ink',x,-19,[(487,108),(489,108)],32)
    g.ring('Alu',x,-19,98,106,488.5,490.1,32,0)
    g.ring('CopperDark',x,-19,87,93,488.5,489.7,32,0)
    for a in range(0,360,30):
        g.prism('SteelLight',[local(x,-19,a,p,q) for p,q in
                ((18,-6),(76,12),(84,31),(18,3))],488.7,489.8)
    for r in (36,53,70,86):
        g.ring('Structural',x,-19,r-2,r+2,489.65,490.75,32,0)
    for a in range(0,360,60):
        radial(g,'Alu',a,16,99,2.5,489.7,491,x,-19)
    g.lathe('Team',x,-19,[(488.7,23),(491.5,23)],16)
    g.lathe('SteelLight',x,-19,[(491,12),(492,12)],8)

def return_header(g):
    # A cast saddle supports the three finned oil columns and both manifolds.
    g.chamfer_block('Structural',-252,252,-261,-198,2,66,18,7)
    g.chamfer_block('Ink',-234,234,-241,-204,63,435,9,3)
    for z in (85,403):
        pipe(g,'Copper',(-237,-235,z),(237,-235,z),20,16)
        for v in (-221,-73,73,221):
            pipe(g,'SteelLight',(v-7,-235,z),(v+7,-235,z),24,16)
    for x in (-146,0,146):
        g.lathe('Structural',x,-233,[(51,32),(116,32),(143,46),(335,46),(365,32),(422,32)],20)
        for z in (113,350):
            g.lathe('Alu',x,-233,[(z,43),(z+5,49),(z+13,49),(z+18,43)],20)
        for i in range(10):
            z=144+i*19
            g.lathe('CopperDark' if i%3==0 else 'Copper',x,-233,[(z,45),(z+3,50),(z+11,50),(z+14,45)],20)
        for v in (-37,37):
            g.box('SteelDark',x+v-5,x+v+5,-280,-249,125,356)
        g.box('Team',x-27,x+27,-267,-240,377,426)
        g.box('LampAmber',x-17,x+17,-269,-265,391,398)
    g.chamfer_block('SteelDark',-252,252,-261,-199,431,462,11,4)
    g.box('Alu',-215,215,-264,-259,440,451)

def dress():
    remove(lambda n:n.startswith(('TC_Plate','TC_Cooling')))
    for s,label in [(1,'B'),(-1,'R')]:
        x,y,ang=1530*s,730*s,62+(180 if s<0 else 0)
        g=K.Asm('Cooling'+label,(0,0,0),team=label)
        # Oil cooling fins on the blank service faces. Return risers meet the jacket at each end.
        for j in (-1,1):
            def wall(mat,u,v,l,r,b,t):
                g.box(mat,*sorted([j*u,j*v]),l,r,b,t)
            jacket(g,j)
            wall('Team',272,277,-176,133,88,446)
            wall('SteelDark',276,282,-151,110,116,334)
            for i in range(16):
                dy=-141+16*i
                wall('SteelLight',281,298,dy,dy+6,122,327)
            for z in [107,341]:
                pipe(g,'Copper',(287*j,-163,z),(287*j,125,z),10)
                for i in [-155,0,117]:
                    wall('Structural',272,302,i-7,i+7,z-14,z+14)
            wall('Ink',276,282,-155,112,372,431)
            wall('SafetyYellow',281,283,-146,-132,378,425)
            sign('Tag'+label+str(j),label+'  /  01',*local(x,y,ang,j*283,-12),402,ang+(180 if j<0 else 0),39)
            lamp('Cooling'+label+str(j),*local(x,y,ang,j*429,-29),303,2.95,456,(165,201,239))
        return_header(g)
        fit(bake(g),x,y,0,ang)
        lamp('CoolingTail'+label,*local(x,y,ang,0,-442),305,4.6,490,(255,158,80))
        sign('Tank'+label,'T  /  '+label,*local(x,y,ang,0,121.5),198,ang+90,24)
        sign('Entry'+label,label+'  /  01',2355*s,1100*s,2.02,180 if s>0 else 0,80,90)
        sign('Relay'+label,'RELAY   '+label,1300*s,-2275*s,282,90 if s>0 else -90,13)
        sign('Flywheel'+label,'TRANSFER',*local(1850*s,-1120*s,-33+(180 if s<0 else 0),0,145),225,57 if s>0 else -123,11)

