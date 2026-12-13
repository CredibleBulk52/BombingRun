"""Z1 containment cell. Run in UE via runpy with MODE=bake (study) then place.
No gameplay classes or source assets are edited. Coordinates are in centimetres.
"""
from pathlib import Path
from collections import defaultdict
import math, runpy
import unreal as u

art=Path(__file__).resolve().parents[1]
F=runpy.run_path(str(art/'TransformerHall/fidelity.py'))
Base=runpy.run_path(str(art/'induction_geometry.py'))['ProfileAssembly']
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
les=u.get_editor_subsystem(u.LevelEditorSubsystem)
assets=u.get_editor_subsystem(u.EditorAssetSubsystem)
path='/Game/BombingRun/Induction/CoreZ1'
study='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Z1Core'
main='/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
level=les.get_current_level()
current=level.get_outermost().get_name()
F['_material'].__globals__['MAT_DIR']=path
def own():
    return {a.get_actor_label():a for a in ed.get_all_level_actors() if a.get_level()==level}

def load(p):
    obj=u.load_asset(p)
    if not obj:raise RuntimeError(p)
    return obj
class A(Base):
    def xprism(self,m,x,X1,pts):
        self.prism(m,'x',x,X1,pts)
    def box(self,m,x,X,y,Y,z,Z,c=0):
        assert x<X and y<Y and z<Z,(m,x,X,y,Y,z,Z)
        self.panel(m,'z',z,Z,x,X,y,Y,c)

lathe,tube,ring,bolt,disk,screen,ins,obox,quad,polar,add,mul=[F[n] for n in
 ('lathe','tube','ring','bolt_ring','disk','screen','insulator','obox','quad','polar','add','mul')]
original=F['tri']
def cap(a,mat,pts,nrm,uvs=None,want=None):
    if uvs and uvs[0][1]==uvs[1][1]==uvs[2][1]:
        _,right,up=F['basis'](nrm[0])
        uvs=[(F['dot'](p,right)/200,F['dot'](p,up)/200) for p in pts]
    original(a,mat,pts,nrm,uvs,want)
lathe.__globals__['tri']=cap
X=(1,0,0)
NX=(-1,0,0)
Z=(0,0,1)
Y=(0,1,0)
O=(11200,0,800)
D=(11200,0,400)
def band(a,m,c,n,h,H,r,R,b,e,k=96):
    ring(a,m,c,n,h,H,r,R,b,e,n=k)
def beam(a,m,p,q,width,depth):
    v=F['sub'](q,p)
    n,b,c=F['basis'](v)
    obox(a,m,mul(add(p,q),.5),mul(v,.5),mul(b,width*.5),mul(c,depth*.5))
def collar(a,p,n,r):
    ring(a,'Rubber',p,n,-r*.33,r*.33,.9*r,1.21*r,n=24)
    for s in (-1,1):
        ring(a,'Alu',p,n,*sorted((s*.08*r,s*.29*r)),1.05*r,1.32*r,n=24)
    bolt(a,'Light',add(p,mul(n,r*.28)),n,r*1.15,10,r*.083,r*.1)

# GPU-only. Field is evaluated on three surfaces of different depth.
field="""
float2 uv=P.yz/140.;
float r=length(uv);
float a=atan2(uv.y,uv.x+.00001);
float t=T*.88;
float depth=P.x/65.;
float spin=a+4.9*r-1.3*t + .7*depth;
float w=sin(3.*spin+.8*sin(2.*a+t*1.7)+sin(12.*r-t*2.));
float n=sin(6.*spin+.6*w+3.*sin(r*9.-t*1.4))*.5+.5;
float fleck=sin(15.*spin+3.*w+4.*n+4.*sin(r*11.-t))*.5+.5;
float band=exp(-abs(r-.75-.12*w-.025*n)*27.);
float threads=pow(saturate(n),7.)*pow(fleck,2.)*(.36+.64*r);
float edge=exp(-abs(r-.964)*43.);
float plume=exp(-abs(r-.38-.17*w)*13.);
float seed=exp(-r*r*66.);
float3 cold=float3(.008,.092,.87);
float3 hot=float3(.14,.77,1.);
float3 e=cold*(.34+1.4*n+fleck*.75+plume*2.)+hot*(band*3.+threads*4.+edge*5.);
e+=float3(.75,1.,1.)*seed*(6.+1.6*sin(t*5.));
return Gain*e*(1.-smoothstep(.98,1.005,r));
"""
arc="""
float z=P.z/197.;
float y=abs(P.y)-153.*(1.-z*.52);
float fork=abs(y+14.*sin(z*14.+T*5.)+4.*sin(z*55.+T*8.));
float b=sin(z*21.+T*8.)+sin(43.*z-T*11.)*.34;
float r=abs(y+6.*b+8.*sin(z*8.+T*4.));
float f=.62*pow(saturate(1.-r/31.),3.)+1.55*exp(-r*.8)+.43*exp(-fork*1.25);
return float3(.08,.52,1.)*Gain*f*(.9+.22*sin(6.*T+z*9.))*smoothstep(0.,.13,z)*(1.-smoothstep(.85,1.,z));
"""
fire="""
float2 q=P.xy*.009;
float t=T*.54;
float v=sin(q.x*1.4+sin(q.y*2.+t)+t);
float w=cos(q.y*1.6+sin(q.x+t*.49)+v*.84-t);
float h=sin(v*3.+w*2.+sin(q.y*4.+q.x*3.+t)+.35*sin(q.x*9.-q.y*7.+t));
float f=saturate(.43+.25*v+.24*w+.19*h);
return Gain*(float3(.6,.017,.002)+float3(3.4,.34,.014)*f+float3(3.5,1.35,.07)*pow(f,5.));
"""
fog="""
float2 q=P.xy*.023;
float z=P.z*.01-T*.55;
float a=sin(q.x+z+sin(q.y+z)*1.2)+sin(q.y-z*.6+sin(2.*q.x+z));
float h=saturate((P.z+1050.)/390.);
float b=.5+.5*sin(q.x*.5+q.y*.3+T*.4+a);
return float3(1.,.25,.052)*Gain*pow(saturate(1.-h),2.)*(.16+.54*b)*(.65+.32*sin(a*2.+z));
"""
discharge="""
// Narrow pulses in the extractor throat, with upward drifting incandescent flecks.
float z=saturate((P.z+1050.)/475.);
float y=P.y/195.;
float t=T*.84;
float f=sin(P.x*.07+y*.65);
float speed=.76+.32*f;
float jet=pow(saturate(.46+.54*sin(t*1.7+P.x*.04+floor(y+.5)*8.)),3.);
float plume=abs(frac(y+.5+.073*z*sin(t*4.+z*12.)+.16*z)-.5);
float turbulence=.5+.25*sin(y*27.+sin(y*6.-t*5.)+z*13.-t*8.)+.25*sin(z*26.-t*6.+y*10.);
float s=exp(-plume*plume/(.002+.039*z))*jet*(.24+.64*turbulence);
float lane=floor(y*6.);
float seed=frac(sin(lane*17.13+floor(P.x))*2873.32);
float h=frac(seed+t*(.46+.46*seed));
float ember=saturate(1.-abs(z-h)*45.)*saturate(1.-abs(frac(y*6.)-.5-.25*sin(seed*95.+h*7.))*16.);
return Gain*(float3(1.,.33,.084)*s+float3(6.,1.95,.32)*ember)*smoothstep(.0,.12,z)*pow(1.-z,1.65)*saturate((2440.-abs(P.y))*.006);
"""
def effect(key,code,gain,blend=True,local=False):
    m,_=F['_material']('M_Z1_'+key,True)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided',True)
    if blend:m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    c=F['_custom'](m,code,['P','T','Gain'],u.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
    F['_wire'](F['_local_pos'](m,-650,-100) if local else F['_expr'](m,u.MaterialExpressionWorldPosition,-450,-100),c,'P')
    F['_wire'](F['_expr'](m,u.MaterialExpressionTime,-450,30),c,'T')
    F['_wire'](F['_scalar'](m,'Gain',gain,-450,180),c,'Gain')
    assert u.MaterialEditingLibrary.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    return F['_finish'](m)
def materials(rebuild):
    th='/Game/BombingRun/Induction/TransformerHall/Materials/'
    m={k:load(th+'MI_TH_'+k) for k in ['Alu','Copper','CopperDark','Rubber','SafetyYellow','LampAmber','LampBlue','ScreenCyan','ScreenAmber','Porcelain','PaintLight','TankPaint','LampRed']}
    for k,v in dict(Cast='CastLight',Form='FormConcrete_Authored',Graphite='Graphite_Authored',Steel='SteelDark',Light='SteelLight',Struct='Structural',Ink='Ink',Cobalt='Cobalt',Bone='Bone',Plate='TowerPlate').items():
        m[k]=load('/Game/BombingRun/Induction/Surfaces2/MI_S2_'+v)
    m.update(Walk=load('/Game/SciFi_Cliff/Materials/Tiled/MI_floor'),Trim=load('/Game/SF_Brutalist_city/Materials/MI_trim_01'),
        Grill=load('/Game/Metal_Grille_Materials/Materials/M_Metal_Grille_3'),
        Lamp=load('/Game/BombingRun/Induction/Materials/MI_Lamp'),Teal=load('/Game/BombingRun/Induction/CoolantExchange/MI_CX_Deep'))
    for k,code,gain,bl,loc in [('Field',field,.33,True,True),('Arc',arc,3.,True,True),
                                ('Magma',fire,1.1,False,False),('Steam',fog,.27,True,False),
                                ('Discharge',discharge,1.55,True,False)]:
        m[k]=effect(k,code,gain,bl,loc) if rebuild else load(path+'/M_Z1_'+k)
    for k,col,g,r in [('Ice',(.12,.58,1.,1),5.,0.),('Hot',(1.,.13,.007,1),6.,.45),('Pilot',(.039,.21,1.,1),4.0,1.1)]:
        m[k]=F['_mi']('MI_Z1_'+k,load(th+'M_TH_Signal'),dict(Gain=g,Rate=r),dict(Col=col)) if rebuild else load(path+'/MI_Z1_'+k)
    return m

def receiver(a):
    # 20 collision facets remain authoritative. Laminated flux shoes around the open throat.
    for m,h,H,r,R in [('Steel',-18,18,160,202),('Rubber',-21,21,163,167),
        ('Alu',-21,21,158.8,161),('Ice',-15,15,157.6,159),('CopperDark',-12,12,198,210)]:
        ring(a,m,O,X,h,H,r,R,n=120)
    for side in (-1,1):
        def seg(m,h,H,r,R,b,e):band(a,m,O,X,*sorted((h*side,H*side)),r,R,b,e,160)
        seg('Cobalt',17,21,167,196,0,360)
        seg('Pilot',20,22,164,166,0,360)
        for j in range(10):
            d=j*36
            seg('Struct',17,23,169,208,d-14,d+14)
            seg('PaintLight' if j%5 else 'Cobalt',23,29,173,204,d-12,d+12)
            seg('Steel',29,30,177,200,d-9,d+9)
            seg('CopperDark',30,31,179,198,d-8,d+8)
            for k in range(-5,6):
                seg('Copper',31,33,180,197,d+1.43*k-.5,d+1.43*k+.5)
            seg('Alu',23,31,170,176,d-10,d+10)
            seg('Ice',31,32,171,174,d-6,d+6)
            seg('Ink',21,24,168,207,d+14.7,d+21.3)
            seg('Light',24,27,176,200,d+16.1,d+19.9)
            seg('LampAmber',27,28,188,196,d+17,d+19)
            for t in (-10.5,10.5):
                p=polar(O,X,29*side,189,d+t)
                lathe(a,'Rubber',p,(side,0,0),[(0,0),(0,3.2),(1,3.2),(1,0)],12)
                lathe(a,'Alu',p,(side,0,0),[(1,0),(1,2.25),(2.3,2.25),(2.3,0)],6)
            for t in (-6,0,6):
                seg('Alu',21,26,205,209,d+t-1.8,d+t+1.8)
        bolt(a,'Light',(11200+side*21,0,800),(side,0,0),162,60,1.05,1.3)
    for d in range(0,360,18):
        band(a,'Steel',O,X,-17,17,206,211,d-6.5,d+6.5,120)
        band(a,'Pilot',O,X,-3,3,211,212,d-4,d+4,120)
        for h in (-11,11):
            band(a,'Copper',O,X,h-2,h+2,211,212,d-5,d+5,120)
    # Three nested field shells. Orthogonal parallax from the stairs and bridge.
    for s in (-1,1):
        lathe(a,'Field',O,X,[(0,140),(s*12,132),(s*30,102),(s*42,60),(s*48,0)],72)
    disk(a,'Field',O,X,0,140,80)
    # The target radius is picked out in light, leaving the original rim clearance.
    ring(a,'Ice',O,X,-2,2,139.3,140,n=96)

def injector(a):
    # Chamfered bearing bridge above a splayed annular generator.
    for m,z,h,x,y,c in [('Steel',76,169,496,593,67),('Rubber',169,196,492,587,62),
                          ('Struct',196,338,499,599,55),('Alu',337,353,500,600,48),
                          ('Steel',352,399,500,600,28),('Walk',399,401,500,600,15)]:
        a.box(m,11200-x,11200+x,-y,y,z,h,c)
    for s in (-1,1):
        for t in (-1,1):
            a.box('Steel',*sorted((11200+t*480,11200+t*500)),*sorted((s*545,s*600)),349,400)
        for axis,c,width in [('x',11200+500*s,505),('y',600*s,409)]:
            for h,H,v,V,m in [(0,6,208,327,'Cobalt'),(6,9,229,304,'Ink'),(9,11,249,265,'Steel')]:
                base=0 if axis=='x' else 11200
                a.panel(m,axis,*sorted((c+s*h,c+s*H)),base-width,base+width,v,V,22)
            for k in (-1,1):
                for j in range(6):
                    p=base+k*(width-49-j*21)
                    a.panel('LampAmber' if j%3==0 else 'Alu',axis,*sorted((c+9*s,c+13*s)),p-5,p+5,244,288,3)
                p=base+k*(width-200)
                a.panel('Light',axis,*sorted((c+10*s,c+18*s)),p-16,p+16,173,335,8)
        for x in (10850,11550):
            a.prism('Steel','x',x-46,x+46,[(s*y,z) for y,z in [(194,-239),(267,-189),(572,82),(567,172),(430,167),(215,-73)]])
            beam(a,'Copper',(x,s*267,-166),(x,s*541,92),22,22)
        for z in (12,39):
            tube(a,'Struct',(10758,s*492,z),(11642,s*492,z),21,18)
        for x in (10795,11062,11338,11605):
            collar(a,(x,s*492,12),X,21)
    # Top-side bus rings and flush field projectors.
    for m,h,r,R in [('Alu',2,382,396),('Steel',2,303,381),('Cobalt',3,324,348),('Ink',2,202,224),('Copper',3,211,217)]:
        ring(a,m,D,Z,h-.8,h,r,R,n=96)
    for d in range(0,360,30):
        band(a,'Lamp',D,Z,3.1,3.8,333,338,d+3,d+19,96)
        band(a,'Struct',D,Z,2,3,350,379,d+2,d+7)
        for i in range(3):
            band(a,'SafetyYellow',D,Z,2,3,306,320,d+12+3*i,d+14+3*i)
    for s in (-1,1):
        p=(11200,s*148,400)
        for m,h,H,r,R in [('Steel',1,3,0.5,68),('Alu',3,4,43,64),('Copper',4,5,39,46),('Cobalt',4,5,19,38),('Ice',5,6,8,19)]:
            ring(a,m,p,Z,h,H,r,R,n=48)
        bolt(a,'Ink',(11200,s*148,404),Z,53,12,2,1)
        quad(a,'Arc',[(11200,s*y,z) for y,z in [(20,407),(215,407),(215,611),(20,611)]],X)
        for y in (556*s,):
            a.box('Light',10735,11665,y-6,y+6,401,402)
            a.box('Ice',11080,11320,y-2,y+2,402,403)
        for k in (-1,1):
            a.box('Steel',*sorted((11200+s*453,11200+s*484)),*sorted((k*100,k*522)),401,402,8)

def bearing(a):
    c=(11150,50,0)
    lathe(a,'Steel',c,Z,[(-1270,425),(-886,425),(-815,387),(-325,387),(-195,423),(-78,457),(87,457)],48)
    for m,h,H,r,R in [('CopperDark',-889,-780,381,451),('Alu',-788,-761,362,471),('Ink',-758,-671,370,441),
        ('Hot',-668,-644,368,429),('Alu',-635,-602,370,473),('CopperDark',-600,-225,362,408),('Steel',-219,-137,365,488),
        ('Ice',-133,-122,380,449),('Alu',-114,-79,376,497),('Struct',-79,83,402,470)]:
        ring(a,m,c,Z,h,H,r,R,n=64)
    for j in range(12):
        band(a,'Copper',c,Z,-582,-237,408,426,j*30+2,j*30+21)
        band(a,'Graphite',c,Z,-615,-192,413,467,j*30+21,j*30+29)
        band(a,'Bone',c,Z,-605,-241,466,473,j*30+22,j*30+28)
        band(a,'Cobalt',c,Z,-62,70,467,503,j*30+1,j*30+28)
    for z in range(-567,-234,31):
        ring(a,'Ink',c,Z,z,z+7,421,430,n=64)
    for d in range(0,360,45):
        p=polar(c,Z,-840,501,d)
        tube(a,'Steel',p,add(p,(0,0,637)),28,16)
        for h in (120,550):collar(a,add(p,(0,0,h)),Z,28)
        for h in (5,630):
            tube(a,'Steel',add(p,(0,0,h)),polar(c,Z,-840+h,371,d),42,18)
            ring(a,'Light',p,Z,h-22,h+22,24,40,n=18)
    for d in range(0,360,30):
        for z in (-727,-166,-27):
            band(a,'Ink',c,Z,z,z+44,430 if z==-727 else 468,509,d+4,d+25)
            for j in range(6):
                band(a,'Alu',c,Z,z+6,z+37,508,512,d+5+j*3.3,d+6+j*3.3)
            band(a,'LampAmber' if z==-727 else 'Pilot',c,Z,z+13,z+23,505,512,d+26,d+29)

def stator(a):
    # Rear pressure wall. A split annular return yoke frames the charged objective.
    c=(12550,0,1010)
    a.panel('Graphite','x',12554,12560,-3199,3299,-1140,1899)
    disk(a,'Ink',c,X,0,864,80)
    # Recessed iris spindle. No luminous core here, only the receiver is a scoring target.
    lathe(a,'Steel',c,NX,[(1,0),(25,0),(25,58),(34,72),(35,108),(73,108),(73,139),(52,146)],56)
    ring(a,'CopperDark',c,NX,34,45,61,93,n=48)
    ring(a,'Light',c,NX,74,78,128,134,n=48)
    bolt(a,'Alu',(12477,0,1010),NX,119,20,4,5)
    for m,r,R,x in [('Steel',120,584,12538),('Trim',581,705,12524),('Ink',705,944,12511)]:
        ring(a,m,(x,0,1010),X,0,20,r,R,n=80)
    for j in range(24):
        d=j*15
        for m,x,t,r,R,gap in [('Graphite',12491,41,100,558,0.3),('Steel',12469,35,531,614,.6),('CopperDark',12412,88,620,771,.8),
                             ('Alu',12380,90,772,802,.8),('Steel',12355,140,802,854,1)]:
            band(a,m,c,X,x-12550,x+t-12550,r,R,d+gap,d+15-gap)
        for k in range(6):
            b=d+1.5+k*2.1
            band(a,'Copper',c,X,-166,-135,631,757,b,b+1.3,144)
        band(a,'Struct',c,X,-185,-119,593,788,d-1.3,d+1.3)
        band(a,'Cobalt',c,X,-204,-184,641,775,d-.9,d+.9)
        if j%3==1:
            band(a,'LampAmber',c,X,-199,-194,807,815,d+3,d+12)
    for r in (582,790):
        bolt(a,'Light',(12378 if r==790 else 12468,0,1010),NX,r,64,5,7)
    for s in (-1,1):
        def plate(m,x,t,pts):
            a.xprism(m,x,x+t,[(s*y,z) for y,z in pts])
        plate('Form',12476,84,[(650,418),(2050,418),(2590,1850),(939,1850),(946,880)])
        plate('Steel',12380,112,[(801,408),(1130,408),(1950,1891),(1560,1891)])
        plate('Cast',12312,120,[(870,434),(1094,434),(1838,1884),(1590,1884)])
        plate('Cobalt',12306,11,[(937,496),(1060,496),(1671,1686),(1558,1686)])
        plate('Steel',12304,14,[(1070,522),(1093,522),(1750,1810),(1716,1810)])
        plate('Cast',12342,184,[(1870,430),(3100,430),(3240,650),(3240,1810),(2890,1900),(2130,1900),(1900,1300)])
        plate('Ink',12332,18,[(1970,486),(3040,486),(3130,604),(3130,995),(2090,995),(1970,865)])
        plate('Cobalt',12330,21,[(1990,1190),(3090,1190),(3090,1290),(2030,1290)])
        for y in (1480,1660,1840):
            z=525+(y-1480)*.45
            p=(12399,s*y,z)
            a.box('Steel',12314,12574,s*y-70,s*y+70,z-64,z+8,19)
            a.box('CopperDark',12311,12315,s*y-46,s*y+46,z-48,z-11,7)
            a.box('Light',12310,12316,s*y-31,s*y+31,z-34,z-26)
            ring(a,'Copper',p,Z,8,27,34,63,n=32)
            tube(a,'Steel',p,(12399,s*y,1830),34,20)
            ins(a,'Porcelain',p,Z,466,25,17,69,54)
            for h in (38,456):
                collar(a,add(p,(0,0,h)),Z,39)
            for k in (-1,1):
                tube(a,'Copper',(12397,s*y+18*k,z+474),(12397,s*y+18*k,1800),14,12)
        for z in (1120,1590):
            plate('Steel',12340,120,[(1350,z),(1980,z),(1980,z+56),(1350,z+56)])
        for y in (2090,2880,3140):
            a.panel('Steel','x',12310,12354,s*y-15,s*y+15,1067,1790,8)
            a.panel('Lamp','x',12306,12312,s*y-4,s*y+4,1340,1718,2)
    # Quench return directly under the galleries.
    for y in range(-2900,3100,600):
        a.panel('Steel','x',12328,12555,y-281,y+281,-916,289,44)
        a.panel('Trim','x',12320,12330,y-227,y+227,-734,153,27)
        for z in range(-680,148,89):
            a.prism('Light','y',y-211,y+211,[(12323,z),(12323,z+36),(12299,z+11),(12299,z-15)])
        a.panel('Hot','x',12312,12321,y-133,y+133,-800,-789)

def west(a):
    # Outer and inner faces of the west observation gallery. Keep three through-openings.
    for s in (-1,1):
        for k in range(3):
            cy=s*(1232+666*k)
            a.panel('Graphite','x',9560,9603,cy-327,cy+327,404,1796,45)
            a.panel('Steel','x',9602,9613,cy-264,cy+264,541,1609,36)
            for y in (cy-299,cy+299):
                a.panel('Cast','x',9593,9650,y-21,y+21,415,1744,14)
                a.panel('Lamp','x',9651,9654,y-5,y+5,576,1228)
            for y in (cy-110,cy,cy+110):
                p=(9655,y,1110)
                ins(a,'CopperDark',p,Z,404,19,19,47,40,14)
                tube(a,'Alu',(9655,y,1495),(9655,y,1750),18,12)
            a.panel('Cobalt','x',9613,9695,cy-254,cy+254,1009,1112,22)
            a.panel('Ink','x',9695,9706,cy-158,cy+158,1031,1092,12)
            a.panel('LampAmber','x',9706,9709,cy-95,cy+95,1057,1066)
        for y in (s*972,s*2845):
            a.prism('Cast','y',y-58,y+58,[(9595,407),(9670,407),(9670,1066),(9874,1483),(10191,1710),(10191,1860),(9595,1860)])
            a.prism('Steel','y',y-52,y+52,[(9670,1044),(9904,1477),(10193,1690),(10193,1714),(9870,1484),(9670,1067)])
        for x in (9400,9600):
            a.panel('Steel','x',x-10,x+10,s*926-24,s*926+24,401,1132,8)
            a.panel('Ice','x',x-12,x+12,s*925-4,s*925+4,488,1005)
        a.panel('Form','x',9600,9621,*sorted((0,s*950)),1102,1865)
        a.xprism('Steel',9620,9662,[(s*y,z) for y,z in [(0,1121),(920,1121),(920,1192),(570,1530),(0,1530)]])
        a.xprism('Cobalt',9662,9671,[(s*y,z) for y,z in [(0,1170),(864,1170),(561,1460),(0,1460)]])
        for k in range(3):
            a.panel('Light','x',9671,9678,s*(442+k*63)-8,s*(442+k*63)+8,1220,1365,6)
    a.box('Steel',9391,9668,-917,917,1100,1135)
    for y in (-715,715):a.box('Lamp',9490,9510,y-106,y+106,1096,1101)
    # Recessed lower portal reveal and the through-view opposite the bore.
    for y in (-722,822):
        a.panel('Steel','x',9311,9404,y-19,y+19,-499,102,10)
        a.panel('LampAmber','x',9403,9408,y-3,y+3,-394,46)
    for y in (-1000,-404,192,788,1384,1980,2576):
        a.panel('Graphite','x',8799,8804,y-198,y+389,-485,285,36)
        a.panel('Form','x',8804,8808,y-144,y+345,-433,215,35)
        a.panel('Cobalt','x',8808,8810,y-158,y+359,-266,-213,7)
        a.panel('Steel','x',8801,8812,y-198,y-170,-473,298)
        a.panel('Lamp','x',8812,8814,y-188,y-182,-367,84)
    # Lower return wall and inset overhead services.
    for y0,y1 in ((-2100,-700),(800,2100)):
        a.panel('Steel','x',9399,9408,y0,y1,-500,300)
        for y in range(y0+100,y1,280):
            a.panel('Form','x',9407,9441,y-77,y+77,-462,204,18)
            a.panel('LampAmber','x',9441,9445,y-6,y+6,-314,91)
    a.panel('Steel','x',9400,9411,-705,801,102,400)
    for y in (-2520,-1840,-1020,0,1040,1850,2550,3160):
        a.box('Steel',8810,9397,y-25,y+25,1240,1302)
        for x,s in ((8800,1),(9400,-1)):
            a.prism('Cast','y',y-24,y+24,[(x,934),(x+s*6,934),(x+s*142,1240),(x,1276)])
        a.box('Lamp',8975,9225,y-6,y+6,1236,1240)
    for x in (8858,8897,9308):
        tube(a,'Copper' if x==8897 else 'Steel',(x,-3180,1198),(x,3292,1198),15,16)
    for y0,y1 in ((-3198,-2500),(-1500,3300)):
        for y in range(y0+60,y1,550):
            a.panel('Steel','x',8800,8811,y-20,y+20,405,1250)
            a.panel('Lamp','x',8811,8813,y-3,y+3,501,926)
        a.panel('Graphite','x',8800,8806,y0,y1,400,511)
        a.panel('Cobalt','x',8800,8806,y0,y1,765,815)
    for s in (-1,1):
        for i in range(4):
            y=s*(1140+i*482)
            a.panel('Steel','x',9390,9402,y-219,y+219,436,1207,24)
            a.panel('Form','x',9384,9394,y-199,y+199,493,1150,28)
            a.panel('Trim','x',9379,9386,y-147,y+147,517,619,10)
            a.panel('Steel','x',9378,9385,y-108,y+108,769,939,13)
            if i%2==0:
                screen(a,'ScreenCyan',(9377,y,854),(0,-1,0),Z,189,129,NX)
            else:
                a.panel('Cobalt','x',9376,9379,y-100,y+100,782,930,8)

def ends(a):
    # Offset transfer manifolds and deep splayed jambs at opposite ends.
    for s in (-1,1):
        yy=-3200 if s<0 else 3300
        def side(m,h,H,x0,x1,z0,z1,k=0):
            a.panel(m,'y',*sorted((yy-s*h,yy-s*H)),x0,x1,z0,z1,k)
        side('Graphite',-1.5,6,9600,12300,-1210,1900)
        side('Cobalt',6,10,9680,12181,1128,1275,37)
        for x in (9720,10430,11520,12154):
            a.prism('Cast','x',x-76,x+76,[(yy-s*d,z) for d,z in [(-2,408),(18,408),(18,1190),(244,1610),(412,1796),(412,1900),(-2,1900)]])
            side('Steel',14,22,x-51,x+51,420,1183,26)
            side('Lamp',22,25,x-6,x+6,513,974)
        for x in (9950,10110,10270,11695,11829,11963):
            side('Steel',6,21,x-61,x+61,519,1090,22)
            for z in range(595,1035,48):
                side('Light',20,29,x-47,x+47,z,z+11,4)
        # Insulated couplings stand above the clear jump zone.
        for x in (10610,10960,11310):
            p=(x,yy-s*141,1279)
            tube(a,'Steel',p,add(p,(0,0,608)),75,24)
            for h in (50,268,554):collar(a,add(p,(0,0,h)),Z,75)
        side('Steel',6,225,10508,11410,1186,1291,35)
        for x in (10610,11310):
            p=(x,yy-s*253,1259)
            tube(a,'CopperDark',p,add(p,(0,0,26)),32,24)
            ring(a,'Light',p,Z,1,15,28,52,n=24)
            a.box('Steel',x-60,x+60,*sorted((yy-s*310,yy-s*184)),1195,1260,9)
        side('Copper',225,230,10578,11341,1218,1235)
        side('Steel',7,16,10545,11378,460,1060,65)
        side('Form',16,20,10581,11342,491,1022,55)
        side('Ink',20,25,10649,11277,610,856,35)
        for x in range(9770,12300,540):
            side('Steel',8,45,x-138,x+138,-984,267,48)
            side('Trim',45,48,x-104,x+104,-750,210)
            side('Hot',48,51,x-77,x+77,-438,-430)

def crown(a):
    # Full 15 x 20 m vertical opening left clear, including the corners.
    for side in (-1,1):
        def ys(v,w):return sorted((side*v,side*w))
        a.box('Graphite',9600,12300,*ys(1001,3200 if side<0 else 3300),1874,1901)
        a.box('Steel',10130,12134,*ys(1001,1180),1668,1901,32)
        a.box('Alu',10290,12010,*ys(1000,1042),1660,1708)
        a.box('Cobalt',10398,11902,*ys(1000,1022),1732,1870)
        for x in range(10480,11900,210):
            a.box('Light',x-26,x+26,*ys(1000,1060),1699,1896)
            a.box('Lamp',x+34,x+159,*ys(1012,1024),1655,1668)
        for y in (1574,2100):
            collar(a,(10740,y*side,1773),Y,51)
        a.box('Steel',10666,10821,*ys(2060,2209),1706,1877,18)
        for x in (9930,10565,11721,12140):
            a.box('Steel',x-80,x+80,*ys(1140,3188),1725,1888)
            a.box('Cast',x-54,x+54,*ys(1187,3161),1707,1733)
            a.box('Ink',x-27,x+27,*ys(1286,2910),1703,1716)
            for k in (1515,2150,2720):
                a.box('Lamp',x-12,x+12,*ys(k-122,k+122),1697,1704)
        for x in (10880,11030,11180,11330):
            tube(a,'CopperDark' if x==11030 else 'Steel',(x,side*1116,1794),(x,side*3203,1794),56,24)
            for y in (1278,1890,2630,3044):
                collar(a,(x,y*side,1794),Y,56)
        for y in (1400,2270,2870):
            a.box('Steel',10767,11467,side*y-41,side*y+41,1648,1724,9)
            a.box('LampAmber',10992,11268,side*y-12,side*y+12,1643,1648)
    for x,s in ((10400,-1),(11900,1)):
        def xs(v,w):return sorted((x+s*v,x+s*w))
        a.box('Graphite',*xs(1,395 if s==1 else 800),-1000,1000,1874,1900)
        a.box('Steel',*xs(1,197),-1040,1040,1647,1899,26)
        a.box('Cobalt',*xs(1,32),-986,986,1760,1860)
        a.box('Light',*xs(1,230),-973,973,1631,1659)
        for y in range(-840,900,280):
            a.box('Struct',*xs(1,48),y-22,y+22,1646,1900)
            a.box('Lamp',*xs(18,33),y-88,y+88,1627,1634)
        # Suspended three-phase busway behind the crane rail.
        for i in range(3):
            xx=x+s*(243+51*i)
            tube(a,'Copper',(xx,-1130,1725),(xx,1130,1725),18,16)
            for y in (-804,-348,348,804):
                ins(a,'Porcelain',(xx,y,1740),Z,143,9,8,21,16,12)
        for y in (-920,-474,0,474,920):
            a.box('Steel',*xs(201,390),y-18,y+18,1666,1715)
            a.box('LampAmber',*xs(235,365),y-6,y+6,1661,1667)
    for y in (-694,-570,570,694):
        tube(a,'Struct',(9590,y,1688),(10240,y,1688),52,22)
        for x in (9720,10040):collar(a,(x,y,1688),X,52)

def runs(a):
    # Bounding rectangles are the live floor unions. The gap beside the bridge is intentional.
    for x,X1,y,Y1 in [(8800,9400,-3200,3300),(9400,9600,-900,900),
        (9400,11900,-3200,-2900),(9400,11900,2900,3300),(11900,12300,-3200,3300),
        (11200,11700,-2900,-2100),(11200,11700,2100,2900)]:
        a.box('Walk',x,X1,y,Y1,400.1,401.2)
    for x,y0,y1 in ((8890,-3180,3270),(9300,-3130,3210),(11943,-3190,3290),(12220,-3150,3260)):
        a.box('Steel',x-12,x+12,y0,y1,401.2,401.9)
        for y in range(int(y0)+22,int(y1)-110,165):
            a.box('Light',x-3,x+3,y,y+90,402,402.4)
    for x in (9580,11912):
        for y0,y1 in ([(-900,900)] if x==9580 else [(-2898,-65),(65,2898)]):
            a.box('Steel',x-12,x+12,y0,y1,401,402)
            for y in range(y0+6,y1-66,99):
                a.box('LampAmber',x-4,x+4,y,y+55,402,402.5)
    for y,L in [(-2900,-3200),(2900,3300)]:
        s=1 if y>0 else -1
        a.box('Ink',9550,11899,*sorted((y+s*3,y+s*31)),401.3,402)
        a.box('Light',9550,11899,*sorted((y+s*26,y+s*31)),402,402.4)
        for x in range(9685,11900,140):
            a.box('LampAmber',x,x+60,*sorted((y+s*15,y+s*18)),402,402.6)
        # The fascia follows the gallery edge, interrupted at the inclined approach.
        for x0,x1 in ((9600,11200),(11700,11900)):
            a.box('Graphite',x0,x1,*sorted((y,y-s*6)),297,399)
            a.box('Cobalt',x0,x1,*sorted((y-s*6,y-s*9)),328,376)
            a.box('Steel',x0,x1,*sorted((y-s*9,y-s*14)),307,327)
        # Cranked support under the ramp landing. No members on the launch face.
        a.box('Steel',11200,11700,*sorted((s*2093,s*2898)),285,300,12)
        a.panel('Struct','y',*sorted((s*2094,s*2100)),11200,11700,298,397,9)
        for x in (11240,11654):
            a.prism('Steel','x',x-21,x+21,[(s*h,t) for h,t in [(2160,282),(2880,133),(3080,133),(3110,285),(2160,300)]])
            beam(a,'Alu',(x,s*2180,285),(x,s*2880,140),48,16)
        for x in range(11244,11690,80):
            a.panel('Light','y',*sorted((s*2091,s*2095)),x-12,x+12,312,387)
        for x in (11214,11686):
            a.box('Steel',x-11,x+11,*sorted((s*2103,s*2899)),401.3,402.2)
        # Walk surface of original ramps, z=-500 at 9300 to 400 at 11200.
        def ramp(m,ymin,ymax,x0,x1,zoff,t):
            z0=(x0-9300)*9/19-500+zoff
            z1=(x1-9300)*9/19-500+zoff
            a.prism(m,'y',*sorted((s*ymin,s*ymax)),[(x0,z0-t),(x0,z0),(x1,z1),(x1,z1-t)])
        ramp('Walk',2102,2598,9301,11200,1.6,1.4)
        for dy in (2106,2563):
            ramp('Steel',dy,dy+29,9301,11200,2.1,1)
            for x in range(9320,11161,100):
                ramp('LampAmber',dy+10,dy+16,x,x+38,2.6,.5)
        for dy in (2101,2593):
            # Tuck the stringer cap under the existing ramp skin.
            ramp('Graphite',dy-6,dy+11,9362,11207,-1,109)
            ramp('Alu',dy-7,dy+12,9362,11207,-56,15)
        for x in range(9580,11182,310):
            ramp('Steel',2105,2595,x,x+30,-108,21)
            ramp('Trim',2160,2540,x,x+37,2.25,1)
        for x in (11460,10930,10250,9770):
            # Cantilever webs follow the wall, above the basement walk.
            a.prism('Cast','x',x-43,x+43,[(s*h,t) for h,t in [(2904,294),(3174,-129),(3193,-129),(3193,297)]])
        for z in (184,247):
            tube(a,'Steel',(9590,s*3014,z),(12287,s*3014,z),28,18)
            for x in (9780,10430,11252,12040):collar(a,(x,s*3014,z),X,28)
    # Recessed rim of the basement service deck below the blue return panels.
    for x,k in ((9300,1),(11700,-1)):
        a.box('Steel',*sorted((x,x+k*7)),-2600,2600,-604,-501)
        for y in range(-2520,2420,310):
            a.box('Trim',*sorted((x+k*7,x+k*10)),y,y+240,-584,-526)
            a.box('LampAmber',*sorted((x+k*10,x+k*11)),y+20,y+132,-540,-535)
    # Short, narrow gangway with open launch edges and exposed box truss.
    a.box('Steel',11700,11900,-60,60,300,400.5)
    a.box('Grill',11701,11899,-48,48,400.5,401.5)
    for y in (-54,54):
        a.box('SafetyYellow',11700,11900,y-5,y+5,400.8,402)
        for x in range(11712,11890,24):
            a.box('Ink',x,x+10,y-5,y+5,402,402.6)
        for x in range(11700,11899,50):
            beam(a,'Light',(x,y*1.13,311),(x+49,y*1.13,387),8,7)
    for x in range(11706,11899,27):
        a.box('Light',x,x+4,-47,47,401.6,402.2)
    for x,h in ((11900,-1),(9600,1),(9400,1)):
        intervals=[(-2900,-60),(60,2900)] if x==11900 else ([(-2100,2100)] if x==9400 else [(-900,900)])
        for y0,y1 in intervals:
            a.box('Steel',*sorted((x-1.5*h,x+7*h)),y0,y1,298.5,400)
            a.box('Alu',*sorted((x+7*h,x+10*h)),y0,y1,377,390)
            for y in range(y0+85,y1-121,278):
                a.box('Lamp',*sorted((x+7*h,x+10*h)),y,y+113,328,338)
    # Lower return route and thermal lip.
    for x,X1,y,Y1 in [(8800,12300,-3200,-2600),(8800,9300,-2600,3300),
                      (11700,12300,-2600,3300),(9300,11700,2600,3300)]:
        a.box('Walk',x,X1,y,Y1,-499.9,-498.9)
    for x,s in ((9300,-1),(11700,1)):
        for y in range(-2590,2550,85):
            a.box('SafetyYellow',*sorted((x,x+s*24)),y,y+44,-498.8,-498)
        a.box('LampAmber',*sorted((x+s*35,x+s*40)),-2600,2600,-498.8,-498)
    for s in (-1,1):
        for x in range(9320,11660,80):
            a.box('SafetyYellow',x,x+39,*sorted((s*2602,s*2623)),-498.8,-498)

def thermal(a):
    # First hazardous overlap begins at -1000. The bed descends another 295 cm.
    a.box('Magma',8800,12300,-3200,3300,-1298,-1292)
    c=(11150,50,0)
    for m,z,h,r,R in [('Steel',-1270,-1180,422,613),('Hot',-1180,-1173,448,586),
        ('CopperDark',-1173,-1077,448,594),('Steel',-1077,-1041,491,602),
        ('Hot',-1070,-1054,605,636),('Steel',-1202,-1121,641,733)]:
        ring(a,m,c,Z,z,h,r,R,n=72)
    for d in range(0,360,15):
        band(a,'Light',c,Z,-1128,-1038,415,699,d,d+4)
        band(a,'Hot',c,Z,-1099,-1088,440,484,d+4,d+15)
        band(a,'Graphite',c,Z,-1184,-1067,711,782,d,d+13)
    # Hot, finned fluid runs under the grate, valve pits at either end.
    for y in (-2020,-1230,1300,2090):
        for x in (9790,10700,11560):
            p=(x,y,-1205)
            lathe(a,'Graphite',p,Z,[(-82,140),(45,155),(90,220),(90,267),(-82,271)],32)
            for h,r in ((10,143),(50,174),(83,204)):
                ring(a,'Hot',p,Z,h,h+12,r-13,r,n=32)
            bolt(a,'Light',add(p,(0,0,90)),Z,241,16,9,14)
            for k in range(-2,3):
                a.box('Steel',x-256,x+256,y+k*79-9,y+k*79+9,-1116,-1065)
    for x in (9530,9800,10070):
        tube(a,'Hot',(x,-965,-1176),(x,1010,-1176),85,22)
        for y in range(-955,999,90):
            ring(a,'Steel',(x,y,-1176),Y,-12,12,81,126,n=22)
    for x in (9390,10278,11153,11675):
        for y0,y1 in ((-2610,-810),(827,2610)):
            a.box('Steel',x-33,x+33,y0,y1,-1188,-1025)
            a.box('Hot',x-7,x+7,y0,y1,-1025,-1021)
    for s in (-1,1):
        for k in range(7):
            y=s*(904+k*271)
            a.box('Struct',9300,11700,y-12,y+12,-1061,-1014)
            for x in range(9310,11670,80):
                a.box('Steel',x,x+9,*sorted((y,y+s*276)),-1058,-1032)
        for y in (1040,1850,2320):
            for z in (-1100,-814):
                tube(a,'Steel',(8870,y*s,z),(9170,y*s,z),67,16)
    for x in (9440,9930,10304,11375):
        quad(a,'Discharge',[(x,y,z) for y,z in [(-2440,-1050),(2440,-1050),(2440,-575),(-2440,-575)]],X)
    for z in (-1011,-935,-844,-749):
        quad(a,'Steam',[(9300,-2600,z),(11700,-2600,z),(11700,2600,z),(9300,2600,z)],Z)

kit=[
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/PLATFORM/SM_RING_PLATFORM_01",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/PLATFORM/SM_RING_PLATFORM_02",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/CABLE_PIPE/SM_CABLE_MASS_03",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_JACK_BODY",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/BRACKET/SM_CEILING_BRACKET",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/OTHERS/SM_STEEL_01",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/WALL/SM_WALL_07",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/WALL/SM_WALL_09",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/CEILING/SM_CEILING_07",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_MECHA_ARM_02",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/TRACK/SM_TRACK_01",
  "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_POWER_GENERATOR_01",
  "/Game/SciFi_Cliff/Meshes/Circular_module/SM_circular_module_01",
  "/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_01",
  "/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_04",
  "/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_angle",
  "/Game/SciFi_Cliff/Meshes/Details/SM_detail_01",
  "/Game/SciFi_Cliff/Meshes/Circular_module/SM_circular_module_03",
  "/Game/SciFi_Cliff/Meshes/Large_module/SM_large_module_01",
  "/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_06",
  "/Game/SF_Brutalist_city/Meshes/Pipe/SM_pipe_02",
  "/Game/SF_Brutalist_city/Meshes/Lamp/SM_vertical_lamp_03",
  "/Game/SF_Brutalist_city/Meshes/Vent/SM_vent",
  "/Game/SF_Brutalist_city/Meshes/Pilars/SM_ciruclar_decoration"
]
legacy=["Induction_ReactionBulkhead","Induction_FloatingReceiver","Induction_ServiceGalleries","Induction_QuenchBed","Induction_BayMark","Induction_BayCaption","Induction_LeagueMark","Induction_LeagueCaption","Induction_ReceiverID","Induction_ShieldKey","Induction_ShieldFill","Induction_ReturnLight","Induction_GalleryFill","Induction_SplitInductionBrake","Induction_ReceiverDeck","Induction_DaylightMonitor","Induction_ReturnPlenum"]
groups=[('Receiver',O,receiver),('Injection',D,injector),('Dynamo',(11150,50,-460),bearing),
        ('ReturnYoke',(12400,0,650),stator),('Observation',(9500,0,700),west),
        ('Manifolds',(10900,0,700),ends),('Collector',(11150,0,1800),crown),
        ('Decks',(10550,0,0),runs),('Bore',(10550,0,-1120),thermal)]
targets={name:path+'/SM_Z1_'+name for name,_,_ in groups}
def bake():
    assert current==study
    mats=materials(globals().get('SHADERS',True))
    counts={}
    for name,pos,func in groups:
        if name not in globals().get('ONLY',targets):continue
        a=A(name,pos)
        func(a)
        mesh=u.DynamicMesh()
        slots=[]
        for i,(key,(verts,norms,uvs,tris)) in enumerate(a.parts.items()):
            mesh.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(vertices=verts,normals=norms,
                uv0=uvs,triangles=tris),i)
            slots.append(u.StaticMaterial(material_interface=mats[key],material_slot_name=key))
        dest=targets[name]
        if assets.does_asset_exist(dest):
            sm=load(dest)
            options=u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,
                replace_materials=True,new_materials=[s.material_interface for s in slots])
            _,status=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,options,u.GeometryScriptMeshWriteLOD(),False)
        else:
            options=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
                enable_recompute_normals=False,enable_recompute_tangents=True)
            sm,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,dest,options)
        assert sm and status==u.GeometryScriptOutcomePins.SUCCESS,(name,status)
        sm.set_editor_property('static_materials',slots)
        assert assets.save_loaded_asset(sm)
        counts[name]=mesh.get_triangle_count()
    return counts

def tag(a,name,sub):
    a.set_actor_label('Z1_'+name)
    a.set_folder_path('Induction/CoreZ1/'+sub)
    a.set_actor_enable_collision(False)
    return a

def spawn(m,name,pos,sub='Structure',yaw=0,scale=(1,1,1),pitch=0):
    a=tag(ed.spawn_actor_from_object(m,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch)),name,sub)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(u.Vector(*scale))
    return a

def equipment(mats):
    i=0
    def fit(k,pos,sc,yaw=0,pitch=0):
        nonlocal i
        i+=1
        obj=spawn(load(kit[k]),'Plant%03d'%i,pos,'Plant',yaw,(sc,sc,sc),pitch)
        obj.set_actor_location(obj.get_actor_location()+u.Vector(*pos)-obj.get_actor_bounds(False)[0],False,False)
        c=obj.static_mesh_component
        if k in (5,6,7,10):
            for j,m in enumerate(c.get_materials()):
                if m and m.get_name() in ('MI_Metal_04','MI_Metal_02','MI_Metal_08'):
                    c.set_material(j,mats['Struct' if j%2 else 'Steel'])
    for s in (-1,1):
        for i0 in range(3):
            y=s*(1232+666*i0)
            fit(6 if i0!=1 else 7,(9616,y,743),1.26,-90)
        for y in (2268,2676):
            fit(7 if y==2268 else 6,(12355,y*s,758),1.06,90)
        for x in (9910,11770):
            fit(5,(x,s*1610,1778),1.25,90)
        for y in (1558,2464):
            for x in (10255,11467):
                fit(8,(x,s*y,1861),.64)
        for y in (1280,2150,2850):
            fit(16,(12066,s*y,1751),.56,90)
        fit(5,(12124,s*1520,249),2.35,90)
        for y in (1350,2110,2790):
            fit(13,(12160,s*y,179),1.10)
            fit(20,(12334,s*y,-169),1.21)
        for y in (1050,1780,2460):
            fit(17,(9115,y*s,-882),.40,90)
        for y in (-419,419):
            fit(14,(11150+s*237,y+50,-304),.63,0,90)
        for y in (378,-378):
            fit(3,(11150+s*349,50+y,-55),2.05,90 if s<0 else -90)
        for y in (1295,1840):
            fit(13,(10740,s*y,1773),.77)
        fit(19,(10960,(-3200 if s<0 else 3300)-s*253,1335),.56)
        for x in (9890,10440,11000):
            fit(22,(x,s*3192,-56),4.3,180 if s>0 else 0)
        for x in (11035,11366):
            fit(2,(x,s*486,-103),1.65,90)
    return i

def signs():
    ref=own()['Induction_UpperGateMark'].text_render
    def put(name,txt,pos,yaw,size):
        a=tag(ed.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(yaw=yaw)),name,'Identification')
        t=a.text_render
        t.set_font(ref.font)
        t.set_text_material(ref.text_material)
        t.set_text(txt)
        t.set_world_size(size)
        t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
        t.set_collision_profile_name('NoCollision')
    put('Charge','I N D U C T I O N',(10686,0,288),180,38)
    put('West','Z1   CORE',(9681,0,1320),0,115)   # one goal-room name (wayfinding standard 2026-12-13)
    for s in (-1,1):
        put('Zone'+str(s),'02',(12325,s*2496,1490),180,236)
        put('Unit'+str(s),'INDUCTION    /    BLUE',(12322,s*2524,1243),180,45)
        put('Loop'+str(s),'SUPPLY   01' if s==1 else 'RETURN   02',(10962,3269 if s==1 else -3169,738),-90*s,71)
        put('Edge'+str(s),'THERMAL     /     KEEP CLEAR',(10633,s*377,286),180,9)
        put('Mark'+str(s),'B   /   02',(11200,s*614,291),90*s,35)

def lighting():
    def rect(name,p,yaw,pitch,col,cd,r,w,h,sh=True):
        a=tag(ed.spawn_actor_from_class(u.RectLight,u.Vector(*p),u.Rotator(yaw=yaw,pitch=pitch)),name,'Lighting')
        c=a.light_component
        c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
        c.set_light_color(u.LinearColor(*col,1))
        c.set_intensity(cd)
        c.set_editor_property('attenuation_radius',r)
        c.set_editor_property('source_width',w)
        c.set_editor_property('source_height',h)
        c.set_cast_shadows(sh)
    blue=(.11,.49,1.)
    white=(.64,.82,1.)
    gold=(1.,.66,.37)
    red=(1.,.165,.03)
    rect('RingKey',(10856,-149,1200),25,-47,white,122,803,282,65)
    rect('RingBack',(11549,55,1175),180,-44,gold,97,816,200,40)
    rect('Flux',(11200,0,667),0,-90,blue,163,725,235,90,False)
    rect('Return',(11655,0,1020),0,3,blue,170,1145,512,470)
    for s in (-1,1):
        suf=str(s)
        rect('Well'+suf,(10220,1440*s,-942),0,76,red,580,1200,1062,366,False)
        rect('Feed'+suf,(10100,1500*s,1280),180,-20,white,206,955,734,120)
        rect('Rack'+suf,(11760,1660*s,1350),0,-15,gold,295,1216,692,74)
        rect('Ramp'+suf,(10630,2280*s,1634),90*s,-73,white,462,1980,1145,85)
        rect('Outer'+suf,(11390,2720*s,1210),90*s,-28,white,129,947,820,55)
        rect('Pass'+suf,(9100,s*1750,1223),0,-90,white,131,1235,1410,60)
        rect('Under'+suf,(9065,s*1512,261),180,-77,gold,164,1140,1205,63)
        rect('Pipe'+suf,(12040,s*1360,254),0,-82,gold,138,1137,1205,39)
        rect('Emitter'+suf,(10714,s*648,354),-s*66,-35,blue,79,957,258,55)
    rect('BoreLift',(10147,0,-945),0,62,red,562,1290,864,285,False)
    rect('Window',(9110,0,1217),0,-83,white,117,1220,925,81)
    rect('Rear',(12120,0,1504),180,-80,white,169,1490,1040,82)
    rect('Crawl',(9105,0,254),180,-85,white,136,1090,911,56)

def place():
    assert current in (main,study)
    labels=own()
    baked={k:load(p) for k,p in targets.items()}
    mats=materials(False)
    for key in legacy+['Block_19','Block_21','Blue_Goal','Blue_GoalWalkway']:
        assert key in labels,key
    goal=labels['Blue_Goal']
    assert goal.get_actor_location().to_tuple()==O and goal.root_component.get_scaled_sphere_radius()==140
    for a in ed.get_all_level_actors():
        if a.get_level()==level and a.get_actor_label().startswith('Z1_') and str(a.get_folder_path()).startswith('Induction/CoreZ1/'):
            assert ed.destroy_actor(a)
    for n in legacy+['Block_19','Block_21','Blue_Light_GoalRoom','Blue_Light_GoalCatwalks']:
        a=labels[n]
        a.modify()
        a.root_component.modify()
        a.root_component.set_visibility(False,True)
        a.set_actor_hidden_in_game(True)
    pit=labels['Blue_GoalRoomPit']
    surface,=[c for c in pit.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Surface']
    assert surface.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    pit.modify()
    surface.modify()
    surface.set_visibility(False,False)
    surface.set_hidden_in_game(True,False)
    goal.modify()
    for c in goal.get_components_by_class(u.StaticMeshComponent):
        if c.get_name()=='Hoop' or c.get_name().startswith('Rim_'):
            c.modify()
            c.set_visibility(False,False)
            c.set_hidden_in_game(True,False)
    # Same original cube UVs and upper/exterior surfaces, local Boolean on a visual copy only.
    v=spawn(load(path+'/SM_Z1_BackLiner'),'BackLiner',labels['Block_19'].get_actor_location().to_tuple(),
            scale=labels['Block_19'].get_actor_scale3d().to_tuple())
    for name,pos,_ in groups:
        spawn(baked[name],name,pos)
    count=equipment(mats)
    # The injection platform and gangway skin fully cover the original walkway.
    walk=labels['Blue_GoalWalkway'].static_mesh_component
    walk.modify()
    walk.set_visibility(False,False)
    walk.set_hidden_in_game(True,False)
    signs()
    lighting()
    return [count,len([n for n in own() if n.startswith('Z1_')])]

def lining():
    assert current==study
    a=own()['Block_19']
    assert a.get_actor_location().to_tuple()==(12450,1150,350) and a.get_actor_scale3d().to_tuple()==(3,87,33)
    c=a.static_mesh_component
    dest=path+'/SM_Z1_BackLiner'
    if assets.does_asset_exist(dest):return 'ready'
    mesh,result=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(c.static_mesh,u.DynamicMesh(),
        u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert result==u.GeometryScriptOutcomePins.SUCCESS
    tool=u.DynamicMesh()
    tool.append_box(u.GeometryScriptPrimitiveOptions(),u.Transform(location=(-10.,-1100/87,-1510/33)),100,6500/87,3059/33)
    mesh.apply_mesh_boolean(u.Transform(),tool,u.Transform(),u.GeometryScriptBooleanOperation.SUBTRACT,
                              u.GeometryScriptMeshBooleanOptions(simplify_output=False))
    assert mesh.get_triangle_count()>12
    sm,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,dest,
        u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True))
    assert sm and result==u.GeometryScriptOutcomePins.SUCCESS
    sm.set_editor_property('static_materials',[u.StaticMaterial(material_interface=c.get_material(0),material_slot_name='Shell')])
    assert assets.save_loaded_asset(sm)
    return mesh.get_triangle_count()

if globals().get('MODE'):
    assert not les.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    result=dict(bake=bake,place=place,lining=lining)[MODE]()
