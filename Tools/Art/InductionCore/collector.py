"""Finishing study for Induction. Run field once, bake in study, place in study or working level.
The original maps' Z1 materials and shared door class are never edited.
"""
from pathlib import Path
import unreal as u, math, runpy, random
core=runpy.run_path(str(Path(__file__).with_name('core.py')))
for k in 'F A ed les assets main level current load lathe tube ring bolt disk ins obox quad polar add mul X NX Y Z band beam collar'.split():
    globals()[k]=core[k]
path='/Game/BombingRun/Induction/Collector'
study='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Collector'
F['_material'].__globals__['MAT_DIR']=path

def door():
    d=core['own']()['CW_D4Door']
    assert abs(d.get_actor_scale3d().y-1.71)<.0001
    d.modify()
    for c in d.get_components_by_class(u.StaticMeshComponent):
        if c.get_name() in ('LeafA','LeafB'):
            assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
            # The 90 degree leaf rotation exchanges width and thickness, unlike the casing.
            c.modify()
            c.set_relative_scale3d(u.Vector(.96*1.71,1.25/1.71,1.09))

def field():
    """Periodic data for the flow shader. R,G warp noise, B distance to a fracture, A finer noise."""
    import numpy as np
    from PIL import Image
    folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'CorePolish'
    folder.mkdir(exist_ok=True)
    p=folder/'T_Kiln_Flow.tga'
    if assets.does_asset_exist(path+'/T_Kiln_Flow'):return 'present'
    N=2048
    rng=np.random.default_rng(407)
    def noise(k):
        # Tileable smooth value noise sampled using separable cubic easing.
        g=rng.uniform(-1,1,(k,k)).astype(np.float32)
        f=np.arange(N,dtype=np.float32)*k/N
        i=f.astype('i')
        f-=i
        f=f*f*(3-2*f)
        g=g[:,i]*(1-f)+g[:,(i+1)%k]*f
        return g[i,:]*(1-f[:,None])+g[(i+1)%k,:]*f[:,None]
    def fractal(k,f):
        return sum(noise(k*2**i)*f**i for i in range(7))
    R=fractal(6,.54)
    G=fractal(7,.56)
    A=fractal(23,.68)
    # Difference of two nearest periodic nucleation points with multi-scale shear.
    k=14
    q=np.arange(N,dtype=np.float32)*k/N
    x=q[None,:]+.373*R+.058*A
    y=q[:,None]+.413*G+.062*noise(137)
    ix=np.floor(x).astype('i')
    iy=np.floor(y).astype('i')
    x-=ix
    y-=iy
    sx,sy=rng.uniform(.07,.93,(2,k,k)).astype(np.float32)
    d=np.full_like(x,99)
    e=d.copy()
    for i in (-1,0,1):
        for j in (-1,0,1):
            ij=((ix+i)%k,(iy+j)%k)
            v=(x-i-sx[ij])**2+(y-j-sy[ij])**2
            e=np.minimum(e,np.maximum(v,d))
            d=np.minimum(d,v)
    packed=np.stack((.5+R*.29,.5+G*.29,np.sqrt(np.maximum(0,np.sqrt(e)-np.sqrt(d))),.5+A*.237),-1)
    Image.fromarray((np.clip(packed,0,1)*255).astype('uint8')).save(str(p))
    task=u.AssetImportTask()
    for key,val in dict(filename=str(p),destination_path=path,automated=True,save=False).items():task.set_editor_property(key,val)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    t=load(path+'/T_Kiln_Flow')
    t.set_editor_property('srgb',False)
    t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    assert assets.save_loaded_asset(t)
    return t.get_path_name()

# Depressed channels. Two scales of moving crust with a grazing-angle parallax offset.
melt="""
float2 uv=P.xy/1300.;
float2 swirl=(P.xy-float2(11150,50))*.001;
float2 adv=float2(-swirl.y,swirl.x)/(1.+dot(swirl,swirl));
float2 flow=uv+adv*.065*sin(T*.36)+float2(.005,-.013)*T;
float4 a=Texture2DSample(Fx,FxSampler,uv*.62-T*.004);
float4 b=Texture2DSample(Fx,FxSampler,flow+(a.rg-.5)*.17);
float2 par=ViewDir.xy/(abs(ViewDir.z)+.42)*.014*(.6-b.b);
float4 c=Texture2DSample(Fx,FxSampler,flow+(a.rg-.5)*.17+par);
float4 k=Texture2DSample(Fx,FxSampler,flow*3.4-c.gr*.15+T*.008+par);
float4 grit=Texture2DSample(Fx,FxSampler,uv*11.+float2(.067,-.086)*T);
float d=c.b+.20*(k.r-.5)+.12*(grit.a-.5);
float thick=.24+.34*(a.g-.5)+.2*(b.a-.5);
float hot=1.-smoothstep(thick-.11,thick+.12,d);
float seams=(1.-smoothstep(.08,.245,k.b))*smoothstep(.17,.6,c.a);
float undertow=smoothstep(.52,.79,a.g+.24*(k.a-.5)+.26*(c.r-.5));
float h=saturate(max(hot,undertow)+.67*seams+.16*(grit.r-.5));
float rim=1.-smoothstep(.0,.185,abs(d-thick));
float3 crust=lerp(float3(.008,.005,.007),float3(.115,.035,.018),saturate(.51+(k.a-.5)*1.5+grit.a-.5));
float3 coal=float3(.41,.036,.003)*rim+crust;
float current=.5+.5*cos(14.*c.r+5.*a.g+T*.8+k.g*3.);
float fire=h*(.56+.23*current+.31*grit.g);
float3 col=coal+float3(2.6,.103,.007)*fire+float3(3.4,1.26,.09)*pow(fire,4.);
float pit=smoothstep(.58,.84,b.a+.37*(k.g-.5));
// Sporadic gas release, using the fracture map to break its expanding lip.
float2 cell=P.xy/308.;
float2 key=floor(cell);
float2 uv0=frac(cell)-.5;
float seed=frac(dot(key,float2(.35713,.91457)));
float phase=frac(T*(.127+seed*.105)+seed*27.);
float radial=length(uv0)+.024*(grit.a-.5);
float flare=(1.-smoothstep(.012,.047,abs(radial-phase*.31)))*(1.-phase)*smoothstep(.01,.24,phase)*step(.62,seed);
return Gain*(col+float3(1.,.36,.04)*pit*fire+float3(3.2,.88,.06)*flare*(.3+h));
"""
element="""
float2 q=float2(P.x+P.z*.63,P.y+P.z*.81)*.0027;
float4 a=Texture2DSample(Fx,FxSampler,q);
float4 b=Texture2DSample(Fx,FxSampler,q*3.16+float2(T*.035,-T*.058));
float h=saturate(.48+.25*sin(8.*a.g+T*.52+P.y*.012)+.45*(b.r-.5)+.21*(a.a-.5));
return Gain*(float3(1.32,.068,.004)+float3(4.3,1.39,.16)*h*h);
"""
oxide="""
float2 st=float2(P.x+.61*P.z,P.y-.77*P.z)*.0028;
float4 a=Texture2DSample(Fx,FxSampler,st);
float4 b=Texture2DSample(Fx,FxSampler,st*5.2);
float h=saturate(.48+(.5-a.r)*1.4+(b.a-.5)*.36+(-P.z-1050.)*.0026);
float3 col=lerp(float3(.21,.23,.265),float3(.083,.054,.075),smoothstep(.16,.55,h));
col=lerp(col,float3(.244,.093,.044),smoothstep(.55,.83,h));
return col*(.38+.6*b.g+.6*a.a)*(1.-.62*smoothstep(.76,1.,h));
"""
steam="""
float2 v=UV-.5;
float2 fp=float2(P.x*.58+P.y*.79,P.z)/580.;
float4 a=Texture2DSample(Fx,FxSampler,fp+float2(.015,-.134)*T);
float4 b=Texture2DSample(Fx,FxSampler,fp*1.84+(a.rg-.5)*.32+float2(.021,-.207)*T);
float f=smoothstep(.35,.76,a.r*.64+b.g*.4);
float r=length(v+float2(.135*(a.g-.5),.06*(b.r-.5)));
float fade=1.-smoothstep(.13,.42,r);
float3 c=lerp(float3(1.0,.35,.112),float3(.48,.49,.57),smoothstep(-1100.,-736.,P.z));
return Gain*fade*f*c*(.3+b.a);
"""
sparks="""
float2 q=float2(P.x+P.y*.737,P.z)*float2(.034,.018);
float2 cell=floor(float2(q.x,0.));
float seed=frac(sin(cell.x*72.91)*385.54);
q.y-=T*(1.1+seed*2.1);
float id=frac(sin(dot(floor(q),float2(317.,11.)))*2835.72);
float2 v=frac(q)-.5;
v.x+=.16*sin(P.z*.04+T+id*3.);
float f=1.-smoothstep(.017,.069,length(v*float2(1.,.47)));
float envelope=1.-smoothstep(.28,.495,max(abs(UV.x-.5),abs(UV.y-.5)));
return Gain*float3(1.,.43,.082)*f*step(.64,id)*envelope;
"""
def shader(name,code,gain,blend=False,lit=False):
    m,_=F['_material']('M_Kiln_'+name,True)
    if not lit:m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    if blend:
        m.set_editor_property('two_sided',True)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    pins={'P':u.MaterialExpressionWorldPosition}
    if not lit:pins['T']=u.MaterialExpressionTime
    if blend:pins['UV']=u.MaterialExpressionTextureCoordinate
    if name=='Melt':pins['ViewDir']=u.MaterialExpressionCameraVectorWS
    if 'FxSampler' in code:pins['Fx']=u.MaterialExpressionTextureObject
    c=F['_custom'](m,code,list(pins)+([] if lit else ['Gain']),u.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
    for i,(k,typ) in enumerate(pins.items()):
        e=F['_expr'](m,typ,-500,-340+i*148)
        if k=='Fx':
            e.set_editor_property('texture',load(path+'/T_Kiln_Flow'))
            e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        F['_wire'](e,c,k)
    mp=u.MaterialProperty
    plug=u.MaterialEditingLibrary.connect_material_property
    if lit:
        assert plug(c,'',mp.MP_BASE_COLOR)
        assert plug(F['_scalar'](m,'Metal',.78,-360,215),'',mp.MP_METALLIC)
        assert plug(F['_scalar'](m,'Rough',.43,-360,317),'',mp.MP_ROUGHNESS)
    else:
        F['_wire'](F['_scalar'](m,'Gain',gain,-500,427),c,'Gain')
        assert plug(c,'',mp.MP_EMISSIVE_COLOR)
    return F['_finish'](m)

def materials(rebuild=False):
    m=core['materials'](False)
    for key,code,g,bl in [('Melt',melt,1.45,False),('Element',element,1.15,False),('Oxide',oxide,1,False),('Vapour',steam,.335,True),('Cinders',sparks,5.7,True)]:
        m[key]=shader(key,code,g,bl,key=='Oxide') if rebuild else load(path+'/M_Kiln_'+key)
    return m

def shades():
    return list(materials(True))[-5:]

def impeller():
    # The Pump Hall blades are mounted on their side. Rotate around the actual
    # motor pivot in world Y so the world offset follows their instance scale.
    m,_=F['_material']('M_Kiln_Impeller',True)
    code="""
    float3 d=P-Origin;
    float t=(T+Origin.x)*1.35*sign(Origin.y);
    float c=cos(t),s=sin(t);
    return float3(d.x*c+d.z*s,0.,d.z*c-d.x*s)-float3(d.x,0.,d.z);
    """
    e=F['_custom'](m,code,['P','Origin','T'],u.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
    for i,(k,v) in enumerate([('P',u.MaterialExpressionWorldPosition),('Origin',u.MaterialExpressionActorPositionWS),('T',u.MaterialExpressionTime)]):
        F['_wire'](F['_expr'](m,v,-460,i*150),e,k)
    mp=u.MaterialProperty
    plug=u.MaterialEditingLibrary.connect_material_property
    assert plug(e,'',mp.MP_WORLD_POSITION_OFFSET)
    assert plug(F['_vector'](m,'Alloy',(.27,.32,.36,1),-360,-240),'',mp.MP_BASE_COLOR)
    assert plug(F['_scalar'](m,'Roughness',.32,-360,-90),'',mp.MP_ROUGHNESS)
    assert plug(F['_scalar'](m,'Metal',.76,-360,-160),'',mp.MP_METALLIC)
    m.set_editor_property('two_sided',True)
    return F['_finish'](m).get_path_name()

def polish():
    shader('Vapour',steam,.335,True)
    shader('Cinders',sparks,5.7,True)
    shader('Melt',melt,1.45)
    return 'revised'

def vapour():
    shader("Vapour",steam,.335,True)
    shader("Cinders",sparks,5.7,True)
    return 'updated'

def bore(a):
    # Flow field on a shallow irregular bed. The highest steel stays below the kill plane.
    def bed(i,j):
        return (8800+i*50,-3200+j*50,-1281+7*math.sin(i*.57+j*.17)+4*math.cos(j*.92-i*.39))
    for i in range(70):
        for j in range(130):quad(a,'Melt',[bed(i,j),bed(i+1,j),bed(i+1,j+1),bed(i,j+1)],Z)
    c=(11150,50,0)
    # Quench skirt, refractory liners, detachable heat shoes, journal clamps.
    lathe(a,'Oxide',c,Z,[(-1308,410),(-1308,692),(-1209,692),(-1161,649),(-1130,644),(-1103,606),(-1103,410)],96)
    for m,z,h,r,R in [('Ink',-1140,-1077,420,636),('Element',-1090,-1064,444,626),
        ('Oxide',-1083,-1041,482,563),('Light',-1042,-1036,488,500),('Steel',-1069,-1040,564,592),
        ('CopperDark',-1079,-1042,627,654),('Element',-1185,-1164,644,679),('Steel',-1208,-1192,658,687)]:
        ring(a,m,c,Z,z,h,r,R,n=104)
    # Insulated inner return pipe and machined contacts below the existing sleeve.
    for z,r in [(-986,442),(-928,444)]:
        ring(a,'Oxide',c,Z,z,z+14,416,r,n=88)
        ring(a,'Element',c,Z,z+14,z+20,420,r-6,n=88)
    for i in range(24):
        d=i*15
        band(a,'Steel',c,Z,-1038,-897,423,452,d+4.5,d+10.5,120)
        band(a,'CopperDark',c,Z,-1026,-906,452,460,d+5.5,d+9.5,120)
        band(a,'Oxide',c,Z,-1250,-1088,668,772,d+.45,d+14.55,144)
        band(a,'Steel',c,Z,-1092,-1054,645,736,d+1,d+14,144)
        band(a,'Ink',c,Z,-1056,-1053,659,721,d+2,d+13,144)
        for j in range(5):
            b=d+2.7+j*2
            band(a,'CopperDark' if i%3 else 'Light',c,Z,-1053,-1046,663,716,b,b+1,144)
        band(a,'Struct',c,Z,-1118,-1023,426,705,d-1.8,d+1.8,144)
        band(a,'Alu',c,Z,-1024,-1018,440,552,d-1.53,d+1.53,144)
        band(a,'Oxide',c,Z,-1024,-1019,580,678,d-1.5,d+1.5,144)
        for r in (464,533,649):
            p=polar(c,Z,-1018,r,d)
            ring(a,'Ink',p,Z,-2,1,1,10,n=12)
            ring(a,'Light',p,Z,1,6,.25,6,n=6)
    # Three induction preheaters. Each short exposed sleeve is clamped at both ends.
    for x in (9530,9800,10070):
        p=(x,-971,-1176)
        tube(a,'Element',p,(x,1025,-1176),84,48)
        for j in range(23):
            q=add(p,(0,j*90,0))
            lathe(a,'Oxide',q,Y,[(-24,82),(-24,91),(-19,95),(-12,97),(-10,120),(-6,125),(6,125),(10,120),(12,97),(19,95),(24,91),(24,82)],32)
            if j%4==0:
                ring(a,'Light',q,Y,-5,5,124,127,n=40)
                for dx in (-62,62):
                    a.box('Steel',x+dx-12,x+dx+12,q[1]-19,q[1]+19,-1106,-1047,5)
        for dx in (-62,62):
            tube(a,'CopperDark',(x+dx,-993,-1051),(x+dx,1031,-1051),8,12)
            for y in (-950,-230,489,1003):collar(a,(x+dx,y,-1051),Y,8)
    # Regenerators with recessed concentric elements and tapered bolted flanges.
    for y in (-2070,-1250,1250,2070):
        for x in (9780,10650,11520):
            p=(x,y,-1200)
            lathe(a,'Oxide',p,Z,[(-108,98),(-13,127),(44,174),(98,205),(109,222),(109,261),(94,272),(73,272),(35,231),(-82,212)],48)
            disk(a,'Element',p,Z,-38,131)
            for h,r in ((-16,121),(24,151),(66,182),(95,204)):
                ring(a,'Element',p,Z,h,h+12,r-19,r,n=48)
                ring(a,'Light',p,Z,h+12,h+16,r-14,r+5,n=48)
            bolt(a,'Alu',add(p,(0,0,109)),Z,241,16,7,8)
            for d in range(0,360,30):band(a,'Steel',p,Z,106,120,207,264,d,d+3,60)
    # Replace the heavy square lattice with perimeter channel, steel flats and cross-ties.
    for side in (-1,1):
        for x in (9350,10215,11085,11950):
            y0,y1=sorted((side*859,side*2615))
            a.box('Oxide',x-13,x+13,y0,y1,-1155,-1030)
            a.box('Light',x-25,x+25,y0,y1,-1030,-1017,9)
            a.box('Steel',x-19,x+19,y0+8,y1-8,-1017,-1014,6)
            for v in (1055,1510,1950,2410):
                a.box('CopperDark',x-14,x+14,side*v-141,side*v+141,-1014,-1011,6)
        for j in range(7):
            y=side*(870+j*288)
            a.box('Steel',9320,11980,y-12,y+12,-1081,-1027,6)
            a.box('Light',9320,11980,y-18,y+18,-1033,-1024,6)
            for x in (9350,10215,11085,11950):
                a.box('Oxide',x-43,x+43,y-37,y+37,-1024,-1010,12)
                for dx in (-26,26):
                    ring(a,'Light',(x+dx,y,0),Z,-1010,-1004,1,8,n=6)
            if j==6:continue
            for x in (9350,10215,11085):
                for k in range(1,19):
                    xx=x+k*45
                    a.prism('Oxide' if k%4 else 'Steel','y',*sorted((y+13*side,y+275*side)),
                     [(xx-4,-1059),(xx+4,-1059),(xx+4,-1039),(xx+2,-1036),(xx-2,-1036),(xx-4,-1039)])
                for dy in (99,189):
                    a.box('Light',x+10,x+855,y+side*dy-2.5,y+side*dy+2.5,-1049,-1034)
        for v in (1040,1850,2320):
            for z in (-1100,-814):
                tube(a,'Oxide',(8870,v*side,z),(9170,v*side,z),67,20)
                collar(a,(9134,v*side,z),X,66)

def plume(a):
    # Small, feathered, offset layers at discrete vents, no room-wide fog sheets.
    for i,(x,y) in enumerate([(9700,-1570),(11270,-2085),(11790,-1140),(9920,1690),(11310,2220),(11780,920),(10490,455),(10520,-585)]):
        for j in range(3):
            t=i*2.11+j*1.98
            v=(math.cos(t),math.sin(t),0)
            w=209+28*j
            p=(x,y,-1165+13*j)
            q=(x-57+j*62,y+42,-568+j*18)
            quad(a,'Vapour',[add(p,mul(v,-w*.4)),add(p,mul(v,w*.4)),add(q,mul(v,w)),add(q,mul(v,-w))],uvs=[(0,0),(1,0),(1,1),(0,1)])
        if i!=1:
            quad(a,'Cinders',[(x+dx,y+dy,z) for dx,dy,z in ((-128,-254,-1110),(128,254,-1110),(166,260,-609),(-90,-248,-609))],uvs=[(0,0),(1,0),(1,1),(0,1)])
def crown(a):
    # Full 15 x 20 m vertical opening left clear, including the corners.
    for side in (-1,1):
        def ys(v,w):return sorted((side*v,side*w))
        a.box('Graphite',9600,12300,*ys(1001,3200 if side<0 else 3300),1874,1901)
        tube(a,'Steel',(10740,side*1210,1773),(10740,side*2190,1773),51,20)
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
            a.box('Copper',10992,11268,side*y-12,side*y+12,1643,1648)
    for x,s in ((10400,-1),(11900,1)):
        def xs(v,w):return sorted((x+s*v,x+s*w))
        a.box('Graphite',*xs(1,395 if s==1 else 800),-1000,1000,1874,1900)
        # Suspended three-phase busway behind the crane rail.
        for i in range(3):
            xx=x+s*(243+51*i)
            tube(a,'Copper',(xx,-1130,1725),(xx,1130,1725),18,16)
            for y in (-804,-348,348,804):
                ins(a,'Porcelain',(xx,y,1740),Z,143,9,8,21,16,12)
        for y in (-920,-474,0,474,920):
            a.box('Steel',*xs(201,390),y-18,y+18,1666,1715)
            a.box('Copper',*xs(235,365),y-6,y+6,1661,1667)
    for y in (-694,-570,570,694):
        tube(a,'Struct',(9590,y,1688),(10240,y,1688),52,22)
        for x in (9720,10040):collar(a,(x,y,1688),X,52)


    # Each side is set back into the slab. No inward canopy over the drop.
    for s in (-1,1):
        def yy(v,V):return sorted((s*(1000+v),s*(1000+V)))
        def panel(m,h,H,x,X1,z,Z1,k=0):
            a.panel(m,'y',*yy(h,H),x,X1,z,Z1,k)
        panel('Steel',108,196,10122,12178,1646,1898,24)
        panel('Ink',91,111,10662,11638,1585,1892,39)
        panel('Light',6,122,10312,11988,1864,1899,12)
        panel('Cobalt',3,36,10428,11872,1874,1895,6)
        panel('Struct',12,117,10650,11650,1567,1612,20)
        panel('Light',8,90,10661,11639,1561,1577,7)
        for x in (10848,11150,11452):
            p=(x,s*1100,1737)
            axis=(0,-s,0)
            lathe(a,'Light',p,axis,[(0,97),(0,130),(62,130),(82,118),(86,107),(79,98),(0,97)],64)
            ring(a,'Ink',p,axis,16,68,93,99,n=56)
            ring(a,'Copper',p,axis,68,75,96,101,n=56)
            ring(a,'Ink',p,axis,83,90,112,117,n=64)
            for r in (38,61,86):ring(a,'Steel',p,axis,81,84,r,r+3,n=48)
            bolt(a,'Alu',add(p,mul(axis,90)),axis,115,16,3.6,4)
            for t in range(0,360,60):
                band(a,'Steel',p,axis,82,89,21,106,t-2,t+2,96)
            lathe(a,'Steel',p,axis,[(40,0),(40,26),(89,26),(95,19),(95,0)],28)
            disk(a,'Alu',p,axis,96,15,24)
            disk(a,'Ink',p,axis,97,8,16)
            # Perforated fin banks beneath the fan throat.
            a.box('Ink',x-125,x+125,*yy(30,163),1554,1569,9)
            for j in range(-7,8):
                a.box('Trim',x+16*j-4,x+16*j+4,*yy(42,150),1548,1556,3)
        for x in (10658,10999,11301,11642):
            panel('Steel',9,111,x-20,x+20,1604,1880,12)
            panel('Alu',4,10,x-11,x+11,1614,1855,6)
            for z in (1631,1804):
                panel('Ink',3,5,x-8,x+8,z,z+40,4)
                panel('LampAmber',2,3,x-4,x+4,z+6,z+22)
        for j in (-1,1):
            x=11150+593*j
            panel('Graphite',86,132,x-84,x+84,1609,1890,23)
            for i in range(3):
                q=(x+(i-1)*46,1046*s,1625)
                ins(a,'Porcelain',q,Z,230,9,10,20,17,12)
                ring(a,'Copper',q,Z,212,246,2,14,n=16)
            for z in (1606,1849):
                panel('Alu',15,122,x-88,x+88,z,z+23,9)
            for k in (693,805):
                x=11150+j*k
                a.xprism('Steel',x-46,x+46,[(s*y,z) for y,z in [(1003,1594),(1085,1543),(1151,1543),(1346,1740),(1346,1876),(1003,1876)]])
                a.xprism('Bone',x-32,x+32,[(s*y,z) for y,z in [(1001,1599),(1086,1538),(1154,1538),(1349,1739),(1349,1783),(1150,1568),(1090,1568),(1001,1638)]])
                for z in (1680,1810):
                    disk(a,'Light',(x,s*1003,z),axis,1.5,18,12)
                    disk(a,'Ink',(x,s*1003,z),axis,2,11,6)
        for x in (10455,11845):
            a.box('Steel',x-51,x+51,*yy(98,151),1528,1572,10)
            a.box('Lamp',x-38,x+38,*yy(106,143),1526,1529,5)

    for x,s in ((10400,-1),(11900,1)):
        def xx(l,r):return sorted((x+s*l,x+s*r))
        def face(m,h,H,y,Y1,z,Z1,k=0):
            a.panel(m,'x',*xx(h,H),y,Y1,z,Z1,k)
        face('Steel',127,213,-1075,1075,1698,1889,17)
        face('Ink',94,129,-990,990,1576,1876,27)
        face('Cobalt',3,136,-1000,1000,1853,1894,5)
        # An isolated stack of three busbars with clamps visible from the roof.
        for i in range(3):
            z=1631+i*81
            tube(a,'Copper',(x+s*65,-1082,z),(x+s*65,1082,z),23,24)
            for y in (-957,-628,-336,-91,91,336,628,957):
                collar(a,(x+s*65,y,z),Y,23)
        for i,y in enumerate((-896,-494,0,494,896)):
            w=61 if i!=2 else 130
            face('Struct',15,191,y-w,y+w,1560,1886,28)
            face('Light',7,26,y-w+5,y+w-5,1601,1862,21)
            face('Graphite',4,8,y-w+15,y+w-15,1627,1832,15)
            if i==2:
                face('Cobalt',3,5,-107,107,1641,1817,16)
                for t in range(3):
                    z=1671+t*44
                    a.prism('Bone','x',*xx(1,3),[(v,z+h) for v,h in [(-64,0),(-64,15),(0,43),(64,15),(64,0),(0,28)]])
            else:
                for z in range(1650,1820,25):
                    face('Trim',2,5,y-36,y+36,z,z+12,4)
            a.prism('Graphite','y',y-w,y+w,[(x+s*r,z) for r,z in [(9,1612),(57,1558),(156,1558),(224,1630),(224,1677),(133,1610)]])
            a.box('Lamp',*xx(65,140),y-w+14,y+w-14,1554,1559,6)
        face('Steel',38,137,-993,993,1566,1590,11)
        for y in (-694,-251,251,694):
            a.box('Steel',*xx(32,188),y-119,y+119,1556,1633,18)
            a.box('Ink',*xx(45,175),y-100,y+100,1551,1558,11)
            for k in range(-5,6):
                a.box('Light',*xx(54,166),y+k*17-3,y+k*17+3,1546,1551,2)
        for h in (26,69):
            tube(a,'Alu',(x+s*h,-1000,1832),(x+s*h,1000,1832),8,16)
    # Service covers on top of the concrete apron. Only a few cm of visual relief.
    for j in range(4):
        alongX=j<2
        sign=(-1,1)[j%2]
        origin=(11150,sign*1000) if alongX else ((10400 if sign<0 else 11900),0)
        def xy(u0,v):
            return (origin[0]+u0,origin[1]+sign*v) if alongX else (origin[0]+sign*v,origin[1]+u0)
        def deck(m,l,r,v,V,z,h,k=0):
            p,q=xy(l,v),xy(r,V)
            a.box(m,*sorted((p[0],q[0])),*sorted((p[1],q[1])),z,h,k)
        def rim(m,l,r,v,V,z,h,k=0):
            center=origin[0] if alongX else origin[1]
            base=abs(origin[1]) if alongX else sign*origin[0]
            a.panel(m,'y' if alongX else 'x',*sorted((sign*(base+v),sign*(base+V))),center+l,center+r,z,h,k)
        L=750 if alongX else 1000
        end=L+168 if alongX else L
        deck('Steel',-end,end,1,168,1999,2005)
        deck('Light',-end,end,2,15,2005,2007)
        deck('Ink',-end,end,32,146,2005,2005.7)
        count=6 if alongX else 8
        for i in range(count):
            p=-L+i*250
            deck('Trim',p+3,p+247,39,141,2005.7,2006.3,11)
            deck('Graphite',p+17,p+233,50,125,2006.3,2006.9,8)
            for b in (p+12,p+218):
                deck('Alu',b,b+20,31,151,2006.9,2007.6,5)
                for v in (47,131):
                    disk(a,'Ink',(*xy(b+10,v),2007.6),Z,.3,5,6)
            if i in (count//2-1,count//2):
                for d in range(6):
                    b=p+40+d*28
                    a.prism('SafetyYellow','z',2007,2007.3,[xy(b+du,dv) for du,dv in [(0,59),(13,59),(39,118),(26,118)]])
            else:
                for b in range(45,219,14):
                    deck('Light',p+b,p+b+5,57,118,2006.9,2007.3,2)
            deck('Cobalt',p+5,p+244,19,30,2005.1,2006)
            deck('Lamp',p+75,p+175,21,26,2006,2006.6)
        if alongX:
            for side in (-1,1):
                p=side*833
                deck('Alu',p-73,p+73,20,153,2005.8,2007.1,21)
                q=(*xy(p,87),2007.1)
                disk(a,'Ink',q,Z,.15,54)
                ring(a,'Copper',q,Z,.2,.7,43,49,n=40)
                bolt(a,'Light',add(q,(0,0,.3)),Z,38,8,3,.7)
                disk(a,'Steel',q,Z,.65,29,24)

def hardware(m):
    count=0
    def fit(i,p,yaw,scale):
        nonlocal count
        count+=1
        a=spawn(load(core['kit'][i]),'Plant%02d'%count,p,'Equipment',yaw,(scale,)*3)
        a.set_actor_location(a.get_actor_location()+u.Vector(*p)-a.get_actor_bounds(False)[0],False,False)
        return a
    for s in (-1,1):
        for x in (10848,11150,11452):
            count+=1
            a=spawn(load('/Game/BombingRun/Induction/PumpHall/SM_PH_FanRotorZ'),'Rotor%02d'%count,
                 (x,s*1062,1737),'Equipment',0,(2.52,)*3)
            a.set_actor_rotation(u.Rotator(roll=-90*s),False)
            a.static_mesh_component.set_material(0,load(path+'/M_Kiln_Impeller'))
            a.static_mesh_component.set_cast_shadow(False)
        for x in (10405,11895):
            fit(4,(x,s*1234,1638),90,.82)
        for y in (-708,-260,260,708):
            x=10400 if s<0 else 11900
            fit(14,(x+s*266,y,1770),90,.63)
        for y in (1230,2070):
            fit(14,(9401,s*y,-1170),0,1.07)
        for x in (9430,11786):
            fit(16,(x,s*2596,-1135),0,.59)
        for k,(x,y,z,r,power) in enumerate([(9970,1500,-1068,845,57),(11310,1910,-1060,839,64),(11150,1250,1720,662,40)]):
            roof=k==2
            p=(x,s*(790 if roof else y),z)
            a=tag(ed.spawn_actor_from_class(u.PointLight,u.Vector(*p),u.Rotator()),'Pool%d_%d'%(s,k),'Light')
            c=a.light_component
            c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
            c.set_light_color(u.LinearColor(*((.42,.66,1.,1.) if roof else (1.,.135,.016,1.))))
            c.set_intensity(power)
            c.set_editor_property('source_radius',62. if roof else 54.)
            c.set_editor_property('specular_scale',.16 if roof else .43)
            c.set_editor_property('attenuation_radius',r)
            c.set_cast_shadows(False)
groups=[('Crown',(11150,0,1800),crown),('Basin',(10550,0,-1120),bore),('Vents',(10550,0,-900),plume)]
targets={name:path+'/SM_Kiln_'+name for name,_,_ in groups}
def bake():
    assert current==study
    mats=materials(globals().get('SHADERS',False))
    counts={}
    for name,pos,func in groups:
        if name not in globals().get('ONLY',targets):continue
        a=A(name,pos)
        func(a)
        if name=='Crown':
            # Each triangle must lie wholly beyond a side of the drop prism.
            for mat,(vs,_,_,ts) in a.parts.items():
                for t in ts:
                    pts=[vs[j] for j in t.to_tuple()]
                    assert (min(p.x for p in pts)>=750 or max(p.x for p in pts)<=-750 or
                            min(p.y for p in pts)>=1000 or max(p.y for p in pts)<=-1000),(mat,pts)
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
    a.set_actor_label('Kiln_'+name)
    a.set_folder_path('Induction/Collector/'+sub)
    a.set_actor_enable_collision(False)
    return a

def spawn(m,name,pos,sub='Structure',yaw=0,scale=(1,1,1),pitch=0):
    a=tag(ed.spawn_actor_from_object(m,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch)),name,sub)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(u.Vector(*scale))
    return a


def place():
    assert current in (study,main)
    labels=core['own']()
    new={n:load(s) for n,s in targets.items()}
    m=materials()
    for n in ['Z1_Bore']+(['Z1_Collector'] if 'Crown' in new else []):
        a=labels[n]
        assert not a.get_actor_enable_collision()
        a.modify()
        a.root_component.modify()
        a.root_component.set_visibility(False,True)
        a.set_actor_hidden_in_game(True)
    for a in ed.get_all_level_actors():
        if a.get_actor_label().startswith('Kiln_') and str(a.get_folder_path()).startswith('Induction/Collector/'):
            assert ed.destroy_actor(a)
    # Only low thermal slots. The upper yoke and generator assemblies stay in place.
    for n in ['Z1_Dynamo','Z1_ReturnYoke','Z1_Manifolds']:
        a=labels[n]
        c=a.static_mesh_component
        i,=[i for i,v in enumerate(c.get_materials()) if v and v.get_name() in ['MI_Z1_Hot','M_Kiln_Element']]
        a.modify()
        c.modify()
        c.set_material(i,m['Element'])
    door()
    for n,pos,_ in groups:
        a=spawn(new[n],n,pos)
        if n=='Vents':a.static_mesh_component.set_cast_shadow(False)
    if 'Crown' in new:hardware(m)
    return len([a for a in ed.get_all_level_actors() if a.get_actor_label().startswith('Kiln_')])

if globals().get('MODE'):
    assert not les.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    if MODE!='place':assert current==study
    result=globals()[MODE]()
