"""L0 coolant exchange. Run from Unreal with runpy, setting MODE to bake or place.
The gameplay blocks stay as collision. New split shells only supply the visible faces.
"""
import math
import runpy
from pathlib import Path
import unreal as ue

art = Path(__file__).resolve().parents[1]
hall = runpy.run_path(str(art / 'TransformerHall/transformer_hall.py'))
fd = hall['FD']
Asm, subtract = hall['Asm'], hall['subtract']
tube, lathe, ring, bolt_ring, screen = (fd[k] for k in ('tube','lathe','ring','bolt_ring','screen'))
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
editor = ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
package = '/Game/BombingRun/Induction/CoolantExchange'
folder = 'Induction/CoolantExchange'
materials = '/Game/BombingRun/Induction/TransformerHall/Materials/'
kit = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
prefix = 'CX_'
center = (6450,0,400)
# x0,x1, y0,y1, z0,z1. Leave the slab above the stair and the T2 floor intact.
windows = {
    66: [(5900,6800,-840,-600,58,345),(7100,7300,-2220,-1220,38,259)],
    41: [(7800,8040,-290,290,28,273),(7800,7980,1040,2020,40,258)],
    122: [(7390,7710,y-145,y+145,300,361) for y in (-2450,-1720,-900,0,800,1530,2220)]
}
for number in (228,231,232,234):
    windows[number] = [(5700,7110,-485,485,900,1080)]

def load(path):
    asset=ue.load_asset(path)
    if not asset:
        raise RuntimeError(path)
    return asset

def surfaces():
    m={k:load(p) for k,p in hall['MATS'].items()}
    for key in ['Copper','Alu','PaintLight','SafetyYellow','TankPaint','Rubber','LampGreen','LampAmber',
                'ScreenCyan','ScreenAmber','DialFace']:
        m[key]=load(materials+'MI_TH_'+key)
    m['Amber']=load('/Game/BombingRun/Induction/TransformerHall/MI_TH_Amber')
    m['Glass']=load('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Glass')
    # Scope the material factory to this runpy module. Existing Hall assets are read only.
    fd['_material'].__globals__['MAT_DIR']=package
    m['Teal']=fd['_surface']('MI_CX_Enamel','MI_S2_Structural',(.035,.255,.245,1),RoughMul=.4,RoughAdd=.19)
    m['Sea']=fd['_surface']('MI_CX_Deep','MI_S2_Structural',(.015,.085,.11,1),RoughMul=.5,RoughAdd=.18)
    m['Pilot']=fd['_mi']('MI_CX_Pilot',load(materials+'M_TH_Signal'),{'Gain':3.5,'Rate':0.},{'Col':(.11,.92,.78,1)})
    fluid,new=fd['_material']('M_CX_SightGlass',True)
    if new:
        fluid.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
        code="""float2 p = float2(P.x+P.y, P.z);
        float waves=sin(p.x*.12+sin(p.y*.06-t*1.5)*1.2)+cos(p.x*.2-p.y*.08+t*1.8);
        float ripple=pow(saturate(.5+.25*waves),4);
        float phase=frac((p.y+waves*2-t*34)/105);
        float trail=smoothstep(.78,.99,phase);
        return float3(.019,.32,.34)+float3(.04,.48,.41)*ripple+float3(.18,1.5,1.18)*trail;"""
        node=fd['_custom'](fluid,code,['P','t'],ue.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
        for pos,expr,pin in [(0,ue.MaterialExpressionWorldPosition,'P'),(180,ue.MaterialExpressionTime,'t')]:
            fd['_wire'](fd['_expr'](fluid,expr,-380,pos),node,pin)
        ue.MaterialEditingLibrary.connect_material_property(node,'',ue.MaterialProperty.MP_EMISSIVE_COLOR)
        fd['_finish'](fluid)
    m['Flow']=fluid
    return m

def pipe(a,mat,start,end,radius,steps=22):
    tube(a,mat,start,end,radius,steps)

def flange(a,origin,axis,r):
    lathe(a,'Steel',origin,axis,[(-.34*r,r*.96),(-.22*r,r*1.14),(-.21*r,r*1.32),
          (.21*r,r*1.32),(.22*r,r*1.14),(.34*r,r*.96)],24)
    for h in (-.18,.1):
        ring(a,'Alu',origin,axis,h*r,(h+.08)*r,1.29*r,1.35*r,n=24)
    ring(a,'Copper',origin,axis,-.04*r,.04*r,1.3*r,1.335*r,n=24)
    tip=fd['add'](origin,fd['mul'](axis,r*.22))
    bolt_ring(a,'Light',tip,axis,r*1.21,12,r*.067,r*.10)

def gauge(a,center,normal,r):
    lathe(a,'Steel',center,normal,[(0,0),(0,r),(7,r),(8,r*.86),(8,0)],28)
    ring(a,'Alu',center,normal,7,9,r*.82,r*.94,n=32)
    right=(-normal[1],normal[0],0)
    # Short engraved divisions and a contrasting needle on each ceramic dial.
    face=fd['add'](center,fd['mul'](normal,8.35))
    fd['disk'](a,'DialFace',face,normal,0,r*.80,32)
    def point(angle,dist,depth):
        run=fd['mul'](right,r*dist*math.cos(angle))
        up=(0,0,r*dist*math.sin(angle))
        return fd['add'](fd['add'](face,fd['mul'](normal,depth)),fd['add'](run,up))
    for k in range(25):
        angle=math.radians(220-k*11)
        pipe(a,'Ink' if k<20 else 'Copper',point(angle,.49 if k%4==0 else .61,.16),
             point(angle,.73,.16),.039*r if k%4==0 else .019*r,6)
    angle=math.radians(62+center[1]%57)
    pipe(a,'Ink',point(angle,-.14,.7),point(angle,.58,.7),.052*r,8)
    fd['disk'](a,'Copper',face,normal,1.5,.125*r,16)

def pier(a):
    # Deep octagonal plinth, four load paths around a pair of risers.
    for z,t,depth,width,mat in [(0,18,149,99,'Ink'),(18,55,145,97,'Struct'),(55,61,147,98,'Alu'),
                                 (61,73,137,92,'Steel'),(618,650,142,98,'Steel'),(650,665,148,99,'Teal')]:
        a.box(mat,6450-depth,6450+depth,-width,width,z,t,cut=24)
    a.box('Ink',6386,6514,-89,89,60,950,cut=16)
    for side in (-1,1):
        # Cast fork legs flare into the overhead headers.
        for x in (6301,6541):
            profile=[(70,57),(99,57),(99,528),(160,650),(325,841),(462,873),(466,935),
                     (264,930),(69,678)]
            a.xprism('Cast',x,x+58,[(side*y,z) for y,z in profile])
            edge=[(95,515),(106,533),(173,645),(335,829),(462,858),(462,873),(325,841),(160,650),(95,535)]
            a.xprism('Struct',x+3,x+55,[(side*y,z) for y,z in edge])
            a.xprism('Pilot',x+14,x+44,[(side*y,z) for y,z in [(99,523),(101,521),(166,643),(163,644)]])
        y=side*95
        a.panel('Sea','y',y-4,y+4,6360,6540,82,573,20)
        a.panel('Struct','y',y-5,y+5,6371,6529,105,345,12)
        for z in range(126,331,19):
            a.panel('Steel','y',y-6,y+6,6384,6516,z,z+10,4)
        for x in (6372,6528):
            pipe(a,'Copper',(x,side*91,349),(x,side*91,620),9)
            for z in (386,555):
                flange(a,(x,side*91,z),(0,0,1),9)
        a.panel('Ink','y',y-6,y+6,6401,6499,398,497,9)
        # Bent pressure lines run behind the concrete forks.
        for x in (6398,6502):
            pts=[(x,side*42,573),(x,side*42,680),(x,side*95,790),(x,side*266,971),(x,side*504,971)]
            fd['polyline_tube'](a,'Teal',pts,31,24)
            flange(a,(x,side*348,971),(0,side,0),31)
            flange(a,(x,side*185,885),(0,side*.687,.727),31)
        # Gauges and sight strips face both approaches.
        x=6450+side*99
        for y in (-39,39):
            lathe(a,'Alu',(x,y,0),'z',[(60,25),(88,35),(550,35),(574,29),(654,29)],32)
            for z in (114,262,358,536):
                flange(a,(x,y,z),(0,0,1),35)
            for z,h in [(139,238),(377,516)]:
                a.panel('Ink','x',x+side*33-4,x+side*33+4,y-17,y+17,z-5,h+5,8)
                a.panel('Flow','x',x+side*37-1,x+side*37+1,y-11,y+11,z,h,6)
                for k in range(z+10,h-4,12):
                    a.panel('Alu','x',x+side*39-1,x+side*39+1,y-13,y-5,k,k+2)
            gauge(a,(x+side*33,y,192),(side,0,0),17)
        x=6450+side*144
        # 2026-12-13 (Claude): the sign backing stands 1 cm proud of the fork legs' outer faces (x 6301 / 6599),
        # which it used to share and flicker against at its ends, and the teal plate 1 cm proud of the backing.
        a.panel('Ink','x',x-6,x+6,-85,85,281,340,11)
        a.panel('Teal','x',x-7,x+7,-74,74,287,334,7)
        for y in (-82,82):
            a.panel('Steel','x',x-6.5,x+6.5,y-6,y+6,93,240,4)
            a.panel('Lamp','x',x-7,x+7,y-2,y+2,104,228,2)

def canopy(a):
    # High pressure gallery with a spine of exposed mains above two clerestory slots.
    a.box('Ink',5699,7111,-486,486,1058,1081)
    for y in (-170,0,170):
        pipe(a,'Struct',(5690,y,1000),(7120,y,1000),45)
        for x in (5780,6110,6730,7020):
            flange(a,(x,y,1000),(1,0,0),45)
    for side in (-1,1):
        def rib(mat,x0,x1,shape):
            a.xprism(mat,x0,x1,[(side*y,z) for y,z in shape])
        rib('Form',5600,7200,[(596,588),(596,900),(461,901),(465,842)])
        rib('Ink',5600,7200,[(595,587),(586,582),(456,837),(465,842)])
        rib('Cast',5600,7200,[(460,832),(465,905),(348,947),(348,898)])
        rib('Steel',5600,7200,[(348,898),(348,947),(299,947),(299,912)])
        rib('Lamp',5650,7150,[(319,901),(319,914),(335,908),(335,896)])
        for x in (5650,5820,6090,6800,7030,7140):
            rib('Cast',x-24,x+24,[(598,388),(598,748),(468,911),(216,998),(201,954),(406,817)])
            rib('Steel',x-25,x+25,[(598,388),(406,817),(201,954),(210,928),(385,801),(593,380)])
    for x in (5720,6070,6830,7080):
        a.box('Steel',x-18,x+18,-325,325,905,944,cut=8)
    for x in (5630,7160):
        # 2 cm under the rib soffit it used to share (2026-12-13, Claude)
        a.box('Graphite',x-33,x+33,-490,490,865,899)
    for x in (5740,6920):
        for y in (-170,170):
            pipe(a,'Light',(x,y,780),(x,y,829),6)
        a.box('Steel',x-43,x+43,-273,273,827,902,cut=22)
        a.box('Ink',x-35,x+35,-264,264,824,828,cut=16)
        for y in (-180,0,180):
            a.box('Lamp',x-14,x+14,y-68,y+68,820,824,cut=7)

def walls(a, recovery=False):
    for s in (-1,1):
        y=598*s
        if s>0 and recovery:
            for lo,hi in ((5600,5850),(6900,7200)):
                a.box('Form',lo,hi,594,600,0,887)
            a.box('Form',5850,6900,594,600,0,64)
            a.box('Form',5850,6900,594,600,388,887)
        elif s>0:
            a.box('Form',5600,7200,594,600,0,887)
            a.panel('Sea','y',584,594,5840,6970,116,471,55)
            a.panel('Ink','y',580,585,5872,6941,139,438,44)
            for x in (6050,6400,6750):
                a.panel('Teal','y',575,582,x-154,x+154,165,413,25)
                for dx in (-119,-107,107,119):
                    a.panel('Steel','y',572,576,x+dx-3,x+dx+3,185,395)
                a.panel('Graphite','y',569,576,x-78,x+78,175,406,18)
                for z in range(193,399,16):
                    a.panel('Struct','y',565,570,x-67,x+67,z,z+8,3)
                for dx in (-93,93):
                    a.panel('Pilot','y',573,576,x+dx-2,x+dx+2,201,376)
        else:
            a.box('Form',5600,7200,-600,-593,345,891)
            a.box('Graphite',5600,7200,-600,-593,0,58)
            for x0,x1 in [(5600,5900),(6800,7200)]:
                a.box('Form',x0,x1,-600,-593,58,345)
        for x in (5680,5810,6880,7100):
            a.xprism('Cast',x-27,x+27,[(s*b,h) for b,h in [(589,9),(599,9),(599,745),(503,716),(573,436),(573,82)]])
            a.panel('Steel','y',s*571-4,s*571+4,x-11,x+11,100,448,9)
            a.panel('Lamp','y',s*566-2,s*566+2,x-4,x+4,127,413,3)
        a.panel('Steel','y',y-13,y+13,5602,7198,2,47)
        a.panel('Struct','y',y-16,y+16,5602,7198,504,529)
        for z,r in ((549,10),(579,13)):
            pipe(a,'Teal',(5600,s*571,z),(7200,s*571,z),r)
            for x in (5750,6000,6280,6560,6840,7050):
                flange(a,(x,s*571,z),(1,0,0),r)
        # The tall and low apertures retain the exact collision openings.
        for x,width,head,direction in [(5600,300,700,1),(7200,200,300,-1)]:
            def face(mat,depth,u0,u1,z0,z1,cut=0):
                a.panel(mat,'x',min(x,x+depth*direction),max(x,x+depth*direction),
                        *sorted((s*u0,s*u1)),z0,z1,cut)
            face('Form',5,width,600,0,893)
            face('Graphite',22,width+1,width+104,0,head+105,14)
            face('Cast',32,width+13,width+80,9,head+84,12)
            face('Steel',33,width+29,width+63,34,head-16,10)
            face('Glow',34,width+42,width+50,65,head-37,3)
            face('Struct',12,width+108,581,0,69)
            if direction==-1:
                face('Cast',17,313,561,85,727,31)
                face('Sea',20,340,529,145,668,28)
                face('Ink',22,369,499,197,625,18)
                for z in range(221,614,26):
                    face('Struct',27,382,486,z,z+12,4)
            if s==1:
                lo,hi=sorted((x+direction*3,x+direction*9))
                a.panel('Form','x',lo,hi,-width,width,head,893)
                a.panel('Ink','x',lo-14,hi+14,-width-7,width+7,head+2,head+111,19)
                a.panel('Cast','x',lo-21,hi+21,-width-50,width+50,head+27,head+99,16)
                a.panel('Sea','x',lo-24,hi+24,-width+9,width-9,head+38,head+88,12)
                a.panel('Lamp','x',lo-16,hi+16,-width+44,width-44,head+10,head+16,3)
    # Recessed centre of the east gable.
    a.panel('Graphite','x',7184,7196,-286,286,418,862,54)
    for y in (-150,0,150):
        pipe(a,'Teal',(7142,y,475 if recovery else 453),(7142,y,865),35)
        for z in (501,778):
            flange(a,(7142,y,z),(0,0,1),35)
        if not recovery:
            a.panel('Steel','x',7101,7185,y-48,y+48,425,475,11)
    a.panel('Steel','x',7082,7167,-236,236,559,616,19)
    a.panel('Ink','x',7076,7083,-212,212,570,605,10)
    for y in (-165,-55,55,165):
        a.panel('Amber','x',7074,7077,y-20,y+20,581,594,4)
    for x,y,h in [(5300,-300,700),(5300,300,700)]:
        a.box('Graphite',5360,5600,y-4,y+4,1,h)
    a.box('Steel',5360,5600,-300,300,693,700)

def treatment(a):
    # starts on top of the steel kerb instead of sharing its ends and base (2026-12-13, Claude)
    a.box('Sea',5900,6800,-840,-834,66,345)
    a.box('Steel',5900,6800,-840,-600,58,66)
    for z in (87,310):
        pipe(a,'Copper',(5898,-800,z),(6802,-800,z),13)
    for i,x in enumerate((6000,6180,6360,6540,6720)):
        c=(x,-724,0)
        lathe(a,'TankPaint' if i%2 else 'Teal',c,'z',[(63,41),(93,41),(106,56),(116,59),
              (251,59),(267,53),(281,32),(285,19),(323,19),(324,0)],32)
        for h in (119,230,252):
            ring(a,'Alu',c,'z',h,h+6,58,62,n=32)
        flange(a,(x,-724,301),(0,0,1),19)
        gauge(a,(x,-668,208),(0,1,0),17)
        a.panel('Steel','y',-676,-661,x-21,x+21,135,179,6)
        a.panel('Flow','y',-662,-659,x-12,x+12,141,172,3)
        pipe(a,'Light',(x+62,-672,66),(x+62,-672,340),7)
        for z in (112,276):
            flange(a,(x+62,-672,z),(0,0,1),7)
    pipe(a,'Struct',(5898,-724,331),(6802,-724,331),20)
    a.panel('Ink','y',-606,-576,5865,6835,342,409,18)
    a.panel('Teal','y',-580,-573,5920,6780,357,395,8)
    a.panel('Struct','y',-620,-571,5850,6850,40,74,15)
    for x in (5900,6090,6270,6450,6630,6800):
        a.panel('Steel','y',-624,-580,x-8,x+8,66,348,6)
        a.panel('Alu','y',-581,-578,x-2,x+2,82,333)
    for z in (96,102):
        a.box('Bone',5900,6800,-602,-601,z,z+2)
    screen(a,'Glass',(6350,-603,205),(1,0,0),(0,0,1),900,276,(0,1,0))
    a.box('Lamp',5910,6790,-642,-631,330,338)

def floor(a):
    a.box('Walk',5400,7200,-300,300,.25,1.25)
    for s in (-1,1):
        a.box('Walk',5600,7200,*sorted((300*s,600*s)),.25,1.25)
        # Separate tracks make the split legible on both approaches.
        points=[(5400,98),(5630,98),(6010,277),(6780,277),(7080,126),(7200,126)]
        for mat,width,h in [('Steel',14,1.7),('Cobalt',8,2.15),('Glow',1.5,2.6)]:
            path=[(x,(y-width)*s) for x,y in points]+[(x,(y+width)*s) for x,y in reversed(points)]
            a.zprism(mat,h-.35,h,path)
        a.box('Ink',5630,7180,*sorted((s*482,s*530)),1.26,1.85)
        for x in range(5640,7160,16):
            a.box('Struct',x,x+8,*sorted((s*485,s*527)),1.86,2.4)
        # top 1 mm under the steel track (1.7) that crosses it at x 6780 (2026-12-13, Claude)
        a.box('Teal',6030,6830,*sorted((s*145,s*165)),1.3,1.6)
    a.box('Steel',6200,6700,-173,173,1.26,2,cut=73)
    a.box('Ink',6220,6680,-155,155,2,2.4,cut=65)
    a.box('Struct',6250,6650,-135,135,2.4,3,cut=50)
    for s in (-1,1):
        for x in range(6310,6591,31):
            a.zprism('SafetyYellow',3,3.4,[(x,s*110),(x+15,s*110),(x+28,s*127),(x+13,s*127)])

def spine(a):
    # Shallow coffer centres stop below the +4 m floor in both corridors.
    a.box('Walk',7300,7800,-3000,2498,.1,1.3)
    a.box('Walk',7200,7300,-200,200,.1,1.3)
    for x in (7380,7710):
        a.box('Steel',x-9,x+9,-2990,2470,1.4,1.9)
        a.box('Bone',x-2,x+2,-2980,2460,2,2.4)
    for y in range(-2970,2451,45):
        a.box('Struct',7600,7622,y,y+25,1.4,1.9)
    for sign in (1,-1):
        for y in range(160,2440 if sign>0 else 2830,160):
            a.box('Pilot' if sign>0 else 'Amber',7405,7410,sign*y-43,sign*y+43,1.5,2)
    for x,side in ((7300,1),(7800,-1)):
        # Only line the solid intervals. Leave the stair, tee and south drop open.
        spans=[(-3000,-2220),(-1220,-200),(200,2500)] if side==1 else [(-1500,-290),(290,1040),(2020,2500)]
        for y0,y1 in spans:
            a.box('Form' if side==1 else 'Graphite',*sorted((x,x+side*3)),y0,y1,0,300)
            a.box('Steel',x-6,x+6,y0,y1,0,38)
            a.box('Teal',x-5,x+5,y0,y1,59,68)
            a.prism('Struct','y',y0,y1,[(x,221),(x+side*5,221),(x+side*62,294),(x+side*62,300),(x,300)])
            # ends 1 cm inside the end plates, whose faces its caps used to share (2026-12-13, Claude)
            pipe(a,'Teal',(x+side*12,y0+1,196),(x+side*12,y1-1,196),9)
            for end in (y0+12,y1-12):
                a.panel('Steel','y',end-12,end+12,x-26,x+26,159,235,9)
                a.panel('Light','y',end-5,end+5,x-28,x+28,170,221,7)
            for y in range(y0+50,y1,290):
                flange(a,(x+side*12,y,196),(0,1,0),9)
        for y in (-2790,-2370,-1130,-504,465,956,2110,2400):
            if side==-1 and y<-1500:
                continue
            a.prism('Steel','y',y-13,y+13,[(x,0),(x+side*13,0),(x+side*13,207),
                    (x+side*93,297),(x+side*93,300),(x,300)])
            a.box('Light',x-15,x+15,y-8,y+8,32,190)
            a.box('Lamp',x-16,x+16,y-3,y+3,60,159)
    for _,_,y0,y1,_,_ in windows[122]:
        a.box('Ink',7390,7710,y0,y1,355,361)
        for x in (7430,7550,7670):
            pipe(a,'Steel',(x,y0,338),(x,y1,338),17)
            flange(a,(x,y0+81,338),(0,1,0),17)
        for y in (y0+24,y1-24):
            a.box('Struct',7390,7710,y-15,y+15,301,314)
            a.box('Lamp',7430,7670,y-6,y+6,300,302)
    # Intake manifold seen across the T. Low, horizontally split branch pipes.
    a.box('Sea',8025,8040,-290,290,28,273)
    for y in (-184,0,184):
        pipe(a,'Teal',(7930,y,29),(7930,y,271),47)
        for z in (74,210):
            flange(a,(7930,y,z),(0,0,1),47)
        lathe(a,'Struct',(7930,y,147),(-1,0,0),[(0,54),(85,54),(92,46),(92,0)],32)
        flange(a,(7858,y,147),(-1,0,0),54)
        gauge(a,(7837,y,147),(-1,0,0),33)
        for dy in (-74,74):
            pipe(a,'Copper',(7905,y+dy,35),(7905,y+dy,259),7)
    for z in (30,262):
        a.box('Steel',7793,7820,-301,301,z-13,z+12)
        a.box('Pilot',7791,7794,-248,248,z-3,z+3)
    for x,ys,dirn in ((7300,-1720,-1),(7800,1530,1)):
        for z in (41,254):
            a.box('Steel',x-6,x+6,ys-500,ys+500,z-12,z+12)
        for dy in (-475,-240,0,240,475):
            a.box('Struct',x-5,x+5,ys+dy-5,ys+dy+5,46,248)
        for z in (76,175):
            pipe(a,'Teal' if dirn>0 else 'Copper',(x+dirn*84,ys-485,z),(x+dirn*84,ys+485,z),29)
            for y in range(ys-360,ys+361,240):
                flange(a,(x+dirn*84,y,z),(0,1,0),29)
    # Visible sockets and access guards at the three instrument wells.
    for x,cy,radius in [(7300,-1720,500),(7800,1530,490),(7800,0,290)]:
        for side in (-1,1):
            y=cy+side*radius
            a.panel('Struct','y',y-9,y+9,x-17,x+17,14,282,9)
            a.box('SafetyYellow',x-18,x+18,y-6,y+6,82,103)
    for sign in (-1,1):
        for x in (7350,7750):
            a.box('Struct',x-16,x+16,sign*327-17,sign*327+17,268,299,cut=8)
    a.panel('Sea','y',-3000,-2993,7304,7798,30,287,30)
    for z in (65,231):
        a.box('Amber',7350,7750,-2993,-2989,z,z+5)
    for k in range(9):
        y=-2985+k*25
        a.box('SafetyYellow',7765,7798,y,y+12,1.4,2.1)

groups = [(pier,center),(canopy,center),(walls,center),(floor,center),(treatment,(6350,-720,200)),(spine,(7550,0,160))]

def mesh_path(fn):
    return package+'/SM_CX_'+fn.__name__.title()

# A circular end cap has constant axial UV in the hall lathe helper.
# Project each flat cap in its own plane to preserve a valid tangent frame.
original_tri=fd['tri']
def project_cap(a,mat,pts,nrm,uvs=None,want=None):
    if uvs and uvs[0][1]==uvs[1][1]==uvs[2][1]:
        _,right,up=fd['basis'](nrm[0])
        uvs=[(fd['dot'](p,right)/200,fd['dot'](p,up)/200) for p in pts]
    original_tri(a,mat,pts,nrm,uvs,want)

fd['lathe'].__globals__['tri']=project_cap

def bake(only=None):
    mats=surfaces()
    counts={}
    for fn,origin in groups:
        if only and fn.__name__ not in only:
            continue
        shape=Asm(fn.__name__,origin)
        fn(shape)
        path=mesh_path(fn)
        mesh=ue.DynamicMesh()
        slots=[]
        for index,(name,(verts,norms,uvs,tris)) in enumerate(shape.parts.items()):
            mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(
                vertices=verts,normals=norms,uv0=uvs,triangles=tris),index)
            slots.append(ue.StaticMaterial(material_interface=mats[name],material_slot_name=name))
        if assets.does_asset_exist(path):
            sm=load(path)
            opts=ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,
                    replace_materials=True,new_materials=[mats[key] for key in shape.parts])
            _,result=ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,opts,ue.GeometryScriptMeshWriteLOD(),False)
            assert result==ue.GeometryScriptOutcomePins.SUCCESS,str(result)
        else:
            opts=ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
                     enable_recompute_normals=False,enable_recompute_tangents=True)
            sm,result=ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
            assert sm,str(result)
        sm.set_editor_property('static_materials',slots)
        assert assets.save_loaded_asset(sm)
        counts[fn.__name__]=sum(len(data[3]) for data in shape.parts.values())
    return counts

def tag(a,name,sub=''):
    a.set_actor_label(prefix+name)
    a.set_folder_path(folder+sub)
    return a

def place_mesh(mesh,name,loc,sub='',yaw=0,scale=(1,1,1)):
    actor=editor.spawn_actor_from_object(mesh,ue.Vector(*loc),ue.Rotator(yaw=yaw,roll=0,pitch=0))
    tag(actor,name,sub)
    actor.set_actor_scale3d(ue.Vector(*scale))
    actor.set_actor_enable_collision(False)
    actor.static_mesh_component.set_collision_profile_name('NoCollision')
    return actor

def equipment():
    # Use actual mesh bounds to place off-centre kit pivots.
    def fit(path,name,xyz,yaw,scale,paint=True):
        m=load(path)
        a=place_mesh(m,name,xyz,'/Kit',yaw,(scale,)*3)
        c,_=a.get_actor_bounds(False)
        a.set_actor_location(ue.Vector(*xyz)*2-c,False,False)
        if name.startswith('Control'):
            a.set_actor_rotation(ue.Rotator(roll=90,yaw=180),False)
            a.set_actor_location(a.get_actor_location()+ue.Vector(*xyz)-a.get_actor_bounds(False)[0],False,False)
        if paint:
            hall['repaint'](a,load(materials+'MI_TH_ScreenCyan'))
        return a
    for i,x in enumerate((6090,6630)):
        fit(kit+'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE','Control'+str(i),(x,-634,171),180,.56)
    fit(kit+'PROP/COMPUTER/SM_COMPUTER_01','Monitor',(6322,-646,130),-90,.67)
    for i,x in enumerate((5740,6920)):
        fit(kit+'PROP/OTHERS/SM_STEEL_01','Truss'+str(i),(x,0,783),90,.80)
    for i,y in enumerate((-1720,1530)):
        x=7154 if i==0 else 7933
        for j in (-1,1):
            fit('/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_02','ServiceFeed%d_%d'%(i,j),(x,y+j*241,128),0,.99,False)
    for i,x in enumerate((5739,6998)):
        fit('/Game/SF_Brutalist_city/Meshes/Vent/SM_vent','Vent'+str(i),(x,574,454),180,1.70,False)

def signs(labels):
    ref=labels['Induction_UpperGateMark'].text_render
    marks=[
        ('Pier','R  /  02',(6298,0,311),180,29),
        ('PierReverse','R  /  02',(6602,0,311),0,29),
        ('Gallery','SECONDARY LOOP    /    FILTRATION',(6350,-571,376),90,23),
        ('Junction','RETURN    /    L0',(7169,0,363),180,29),
        ('Exit','D1    /    COURT',(5635,0,763),0,33),
        ('North','PUMP HALL    >',(7774,373,143),180,16),
        ('South','<    CORE',(7774,-385,143),180,19),
        ('Drop','CORE    >',(7540,-2987,148),90,42),
        ('Riser','COOLANT    EXCHANGE',(6440,575,82),-90,28)]
    for name,text,pos,yaw,size in marks:
        a=editor.spawn_actor_from_class(ue.TextRenderActor,ue.Vector(*pos),ue.Rotator(yaw=yaw))
        tag(a,name+'Sign','/Wayfinding')
        t=a.text_render
        t.set_text(text)
        t.set_world_size(size)
        t.set_text_material(ref.text_material)
        t.set_font(ref.font)
        t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
        t.set_collision_profile_name('NoCollision')

def lights():
    def light(name,pos,pitch,yaw,color,cd,radius,width,height,shadow=False):
        a=editor.spawn_actor_from_class(ue.RectLight,ue.Vector(*pos),ue.Rotator(pitch=pitch,yaw=yaw))
        tag(a,name,'/Fixtures')
        comp=a.light_component
        comp.set_editor_property('intensity_units',ue.LightUnits.CANDELAS)
        comp.set_intensity(cd)
        comp.set_light_color(ue.LinearColor(*color,1))
        comp.set_editor_property('attenuation_radius',radius)
        comp.set_cast_shadows(shadow)
        comp.set_editor_property('source_width',width)
        comp.set_editor_property('source_height',height)
    cool=(.61,.86,1.)
    white=(1.,.91,.76)
    cyan=(.35,1.,.88)
    gold=(1.,.53,.21)
    for i,x in enumerate((5740,6920)):
        light('Pier'+str(i),(x,0,744),-54,i*180,white,180,1190,435,47,True)
    for sign in (-1,1):
        light('Cove'+str(sign),(6410,sign*340,864),-76,sign*90,cool,92,965,1250,24,True)
    light('DialWash',(6005,0,414),-26,0,cyan,23,514,92,114,True)
    light('WestWall',(6860,0,694),-18,0,white,40,485,318,85,True)
    light('Glass',(6350,-635,317),-57,-90,cyan,42,455,794,18,True)
    light('Port',(7130,0,332),-50,180,cool,14,410,270,20)
    light('Instrument',(7815,0,255),-51,0,cyan,9,308,413,19,True)
    for i,(_,_,y0,y1,_,_) in enumerate(windows[122]):
        y=(y0+y1)/2
        light('Spine'+str(i),(7550,y,290),-90,90,cool if y>=0 else gold,26,685,248,95,True)
    light('Sump',(7570,-2910,269),-63,0,gold,15,390,96,22,True)

def place():
    lvl=levels.get_current_level()
    assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
    assert lvl.get_outermost().get_name() in (
        '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CoolantExchange',
        '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity')
    labels=hall['own']()
    if 'CX_HX_Socket' in labels:
        raise RuntimeError('This level includes the recovery pass. Use recovery.py to refresh it. '
                           'The original builder is for the pre-recovery study.')
    for n in [*windows,79]:
        assert labels['Block_'+str(n)].get_actor_enable_collision()
    geometry=[(load(mesh_path(fn)),fn.__name__.title(),origin) for fn,origin in groups]
    previous=[a for name,a in labels.items() if name.startswith(prefix)
              and str(a.get_folder_path()).split('/')[:2]==folder.split('/')]
    for a in previous:
        assert editor.destroy_actor(a)
    for name in ['Blue_Light_Foyer','Blue_Light_TJunction','Blue_Route_TJunction','Block_79']+['Block_'+str(n) for n in windows]:
        a=labels[name]
        a.modify()
        a.root_component.modify()
        a.root_component.set_visibility(False,True)
        a.set_actor_hidden_in_game(True)
    for n,cuts in windows.items():
        original=labels['Block_'+str(n)]
        component=original.static_mesh_component
        slabs=[hall['block_box'](original)]
        for cut in cuts:
            slabs=[part for box in slabs for part in subtract(box,cut)]
        for i,s in enumerate(slabs):
            pos=[(s[j]+s[j+1])/2 for j in (0,2,4)]
            scale=[(s[j+1]-s[j])/100 for j in (0,2,4)]
            shell=place_mesh(component.static_mesh,'Liner%d_%d'%(n,i),pos,'/Envelope',scale=scale)
            shell.static_mesh_component.set_material(0,component.get_material(0))
    for mesh,name,pos in geometry:
        place_mesh(mesh,name,pos)
    equipment()
    signs(labels)
    lights()
    return len([n for n in hall['own']() if n.startswith(prefix)])

if globals().get('MODE')=='bake':
    result=bake()
if globals().get('MODE')=='place':
    result=place()

