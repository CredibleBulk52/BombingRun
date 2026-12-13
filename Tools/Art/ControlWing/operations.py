"""Operations wing art. Study first. No layout, collision, Blueprint or collection edits."""
from pathlib import Path
import runpy, math
import unreal as u
art=Path(__file__).resolve().parents[1]
core=runpy.run_path(str(art/'InductionCore/core.py'))
F,A,ed,les,assets,main,level,current,load,lathe,tube,ring,bolt,disk,screen,ins,obox,quad,polar,add,mul,X,NX,Y,Z,band,beam,collar=[core[k] for k in
 'F A ed les assets main level current load lathe tube ring bolt disk screen ins obox quad polar add mul X NX Y Z band beam collar'.split()]
NY=(0,-1,0)
path='/Game/BombingRun/Induction/Z3Operations'
study='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Z3Operations'
cw='/Game/BombingRun/Induction/ControlWing/'
F['_material'].__globals__['MAT_DIR']=path

# Front elevation of the containment vessel with moving two-phase brine, coil stages,
# and four bus diagrams. The original collection is read directly by the shader.
synoptic="""
float2 q=(UV-.5)*float2(2.06,1.);
float2 p=q*2.;
float2 b=abs(p);
float t=T*.84;
float3 blue=float3(.07,.52,1.);
float3 jade=float3(.025,.98,.74);
float3 gold=float3(1.,.42,.092);
float3 ice=float3(.49,.91,1.);
float3 col=float3(.002,.014,.031)+blue*.041*exp(-2.*length(p));
float2 grid=abs(frac(q*float2(28.,28.)+.5)-.5);
col+=blue*.053*(1.-smoothstep(.005,.045,min(grid.x,grid.y)));
float r=length(float2(p.x,p.y-.093));
float a=atan2(p.y-.093,p.x+.00001);
float tick=step(.46,frac(a*9.5493));
col+=blue*(.29+.3*tick)*exp(-abs(r-.808)*125.);
col+=jade*step(frac(a*.15915+1.25),Cont)*step(.769,r)*step(r,.795);
float2 h=p*float2(.97,1.);
float hh=floor((h.y+.72)*5.);
float z=frac((h.y+.72)*5.)-.5;
float k=abs(h.y-.02);
float rw=.33+.13*step(.41,k)+.054*step(.56,k);
float rr=length(float2(h.x,z*.99));
float v=step(k,.705);
float winding=exp(-abs(rr-rw)*102.)*v;
float side=step(b.x,rw)*step(.22,b.x)*v;
float route=abs(p.y-.03);
float fv=frac((h.y+.2)*1.3-t*.53);
col+=blue*.32*side+ice*winding*.76;
col+=jade*(.15+pow(fv,5.))*exp(-abs(b.x-.227)*94.)*v;
col+=blue*.55*step(b.x,.218)*v*(.3+pow(.5+.5*cos(65.*h.x),3.)*.8);
col+=ice*.83*exp(-abs(b.x-rw)*114.)*v;
col+=gold*step(.49,k)*step(k,.689)*step(b.x,rw)*(.18+.37*step(.6,frac(p.y*53.)));
float cr=length(p*float2(1.,.91));
float ca=atan2(p.y,p.x+.00001);
float scan=frac(ca*.15915-t*.19);
col=lerp(col,blue*(.22+pow(scan,5.)),1.-smoothstep(.207,.218,cr));
col+=ice*(exp(-abs(cr-.21)*145.)+.6*exp(-abs(cr-.272)*120.)*tick);
col+=jade*pow(saturate(1.-cr/.21),2.)*1.5;
float xx=b.x;
float yy=b.y;
float value=p.x<0.?(p.y>0.?Cont:Temp):(p.y>0.?Outp:Pres);
float3 hue=p.x<0.?(p.y>0.?blue:gold):(p.y>0.?ice:jade);
float l=abs(yy-.3-clamp((xx-.67)*.77,0.,.163));
float cable=exp(-l*160.)*step(.45,xx)*step(xx,1.65);
col+=hue*cable*(.42+1.4*pow(frac(2.*xx-t),9.));
float2 u=float2(xx-1.28,yy-.463);
float rad=length(u);
float az=atan2(u.y,u.x+.00001);
float face=step(.75,xx)*step(xx,1.88);
col+=hue*(exp(-abs(rad-.185)*118.)+.45*exp(-abs(rad-.139)*148.)*step(.3,frac(az*4.7746)));
col+=ice*step(rad,.1)*step(.062,rad)*step(frac(az*.15915+.5),value);
float bars=step(abs(xx-1.667),.146)*step(abs(yy-.451),.26)*step(.23,frac(yy*29.));
col+=hue*bars*(.078+.51*step(yy,.19+value*.52));
float trend=.787+.055*sin(18.*xx+t*5.)*sin(xx*8.-t)+.043*cos(40.*xx-t*4.)*value;
col+=hue*face*exp(-abs(yy-trend)*150.);
col+=blue*.28*face*exp(-abs(yy-.107)*240.);
col+=ice*.52*step(.82,frac(xx*25.))*step(.94,yy)*step(yy,.964);
col=lerp(col,col.rbg*float3(1.,.14,.13)+float3(.9,.04,.01)*(col.b+col.g),saturate(Alert));
return Gain*(col+Pulse*ice*exp(-abs(cr-frac(t)*2.)*16.));
"""
sweep="""
float wave=frac(P.z/1560.-T*.47);
float v=pow(1.-wave,7.);
return Gain*(float3(.011,.125,.26)+v*float3(.18,.78,1.));
"""
launch="""
float2 v=(P.xy-float2(7300.,-2600.))/105.;
float r=length(v);
float a=atan2(v.y,v.x+.00001);
float t=T*.88;
float k=frac(t-r*.91);
float rays=pow(saturate(.5+.5*cos(a*12.+r*1.8)),4.);
float band=exp(-abs(r-.84)*55.)+exp(-abs(r-.62)*88.);
float d=abs(v.y-abs(v.x)*.64+.25);
float chevron=(1.-smoothstep(.033,.067,min(d,abs(v.y-abs(v.x)*.64-.02))))*step(abs(v.x),.46);
float3 col=float3(.006,.038,.07)+float3(.016,.29,.66)*(band+.55*pow(k,6.)+rays*.29*step(.64,r));
return Gain*(col+float3(.33,.94,1.)*chevron);
"""
def display(key,code,gain):
    m,_=F['_material']('M_Z3_'+key,True)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    pins=dict(Cont='Containment', Temp='CoreTemp', Pres='CoolantPressure', Outp='Output', Alert='Alert', Pulse='ScorePulse') if key=='Plant' else {}
    uv='UV' if pins else 'P'
    c=F['_custom'](m,code,[uv,'T','Gain']+list(pins),u.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
    F['_wire'](F['_expr'](m,u.MaterialExpressionTextureCoordinate if pins else u.MaterialExpressionWorldPosition,-550,-160),c,uv)
    F['_wire'](F['_expr'](m,u.MaterialExpressionTime,-550,-70),c,'T')
    F['_wire'](F['_scalar'](m,'Gain',gain,-550,8),c,'Gain')
    for i,(pin,pname) in enumerate(pins.items()):
        e=F['_expr'](m,u.MaterialExpressionCollectionParameter,-550,140+90*i)
        e.set_editor_property('collection',load(cw+'MPC_CoreState'))
        e.set_editor_property('parameter_name',pname)
        F['_wire'](e,c,pin)
    assert u.MaterialEditingLibrary.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    return F['_finish'](m)

def materials(rebuild):
    th='/Game/BombingRun/Induction/TransformerHall/Materials/'
    m={k:load(th+'MI_TH_'+k) for k in ['Alu','Copper','CopperDark','Rubber','SafetyYellow','LampAmber','LampBlue','ScreenCyan','ScreenAmber','Porcelain','PaintLight','TankPaint','LampRed']}
    for k,v in dict(Cast='CastLight',Form='FormConcrete_Authored',Graphite='Graphite_Authored',Steel='SteelDark',Light='SteelLight',Struct='Structural',Ink='Ink',Cobalt='Cobalt',Bone='Bone',Plate='TowerPlate').items():
        m[k]=load('/Game/BombingRun/Induction/Surfaces2/MI_S2_'+v)
    m.update(Walk=load('/Game/SciFi_Cliff/Materials/Tiled/MI_floor'),Trim=load('/Game/SF_Brutalist_city/Materials/MI_trim_01'),
        Grill=m['Steel'],
        Lamp=load('/Game/BombingRun/Induction/Materials/MI_Lamp'),Teal=load('/Game/BombingRun/Induction/CoolantExchange/MI_CX_Deep'))

    for key,code,gain in [('Plant',synoptic,1.52),('Sweep',sweep,4.),('Launch',launch,2.6)]:
        m[key]=display(key,code,gain) if rebuild else load(path+'/M_Z3_'+key)
    m['Green']=load(th+'MI_TH_LampGreen')
    m['Pearl']=load(th+'MI_CW_Bone')
    m['Glass']=load('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Glass')
    for key in ('0C','2T','1A','3C','4B','3T','1B','4T'):
        m[key]=load(cw+'MI_CW_Disp'+key)
    m['Silk']=F['_surface']('MI_Z3_Silk','MI_S2_Bone',(.275,.325,.378,1),RoughMul=.22,RoughAdd=.24) if rebuild else load(path+'/MI_Z3_Silk')
    return m

def north(a,mat,x,z,w,h,depth,cut=0):
    a.panel(mat,'y',*depth,x-w/2,x+w/2,z-h/2,z+h/2,cut)

def bezel(a,x,y,z,w,h,mode):
    for i,(m,g) in enumerate([('Steel',10),('Light',6),('Ink',4)]):
        north(a,m,x,z,w+g,h+g,(y+4-2*i,y+9-2*i),5)
    screen(a,mode,(x,y-1,z),NX,Z,w,h,NY)

def consoles(a):
    # R1 & R2 shell. All desks fit behind the original collision faces.
    for c,W in [(6100,550),(7550,600)]:
        a.box('Graphite',c-W,c+W,-729,-719,420,1100)
        for s in (-1,1):
            a.prism('Steel','z',420,1099,[(c+s*xx,y) for xx,y in [(W,-728),(W,-898),(W-26,-898),(W-89,-792),(W-103,-728)]])
            x=c+s*(W-25)
            a.panel('Light','y',-899,-881,x-15,x+15,469,1021,12)
            for z in (492,621,977):
                a.panel('LampAmber' if z==492 else 'Lamp','y',-899.7,-898,x-4,x+4,z,z+40,2)
        for z in (423,1053):
            a.box('Steel',c-W+1,c+W-1,-897,-724,z,z+45,16)
        a.box('Lamp',c-W+106,c+W-106,-875,-861,1049,1054)
        a.box('Rubber',c-W+56,c+W-56,-869,-726,468,516,22)
        a.box('Silk',c-W+52,c+W-52,-885,-728,510,526,19)
        a.box('Alu',c-W+64,c+W-64,-887,-869,523,528,6)
        for i in range(-3,4):
            north(a,'Trim',c+i*133,487,123,40,(-871,-860),6)
        for x in (c-390,c+390) if c==7550 else (c-493,c+493):
            tube(a,'Steel',(x,-762,478),(x,-762,1049),16,20)
            for z in (623,940):collar(a,(x,-762,z),Z,16)
    # Integrated, chamfered backplane behind the one-line diagram.
    for m,w,h,y in [('Steel',991,435,-790),('Cobalt',961,418,-798),('Light',936,409,-804),('Ink',924,404,-816)]:
        north(a,m,7550,841,w,h,(y,-740),min(42,(w-791)/3))
    north(a,'Ink',7550,1074,490,40,(-898,-894),7)
    screen(a,'Plant',(7550,-817,840),NX,Z,799,384,NY)
    for s in (-1,1):
        x=7550+423*s
        for z in range(698,1000,18):
            north(a,'Light',x,z,29,4,(-822,-813))
        for z in (679,1010):
            north(a,'Green',x,z,22,6,(-822,-813))
    for x,k in ((7194,'1A'),(7380,'2T'),(7720,'3C'),(7906,'4T')):
        bezel(a,x,-767,586,139,75,k)
    # R1 protection and load balancing. Two relay columns flank a central instrument stack.
    for x in (5800,6400):
        north(a,'Steel',x,829,315,393,(-761,-721),29)
        bezel(a,x,-774,863,258,172,'3T' if x>6100 else '2T')
        for j in range(5):
            north(a,'Trim',x,669+j*17,231,10,(-811,-752),4)
    for x in (6030,6170):
        north(a,'Light',x,810,11,397,(-816,-731),5)
    for i in range(7):
        z=656+i*52
        north(a,'Ink',6100,z,124,47,(-822,-731),3)
        north(a,'LampAmber' if i==4 else 'Green',6056,z,6,10,(-824,-821))
    # East switchboard recessed behind R3's guard.
    a.panel('Steel','x',8420,8440,-1440,-960,420,1100)
    for y in (-1420,-980):
        a.panel('Light','x',8303,8422,y-14,y+14,420,1099)
    for y in (-1318,-1190,-1062):
        a.panel('Graphite','x',8331,8424,y-59,y+59,458,1020,15)
        for z in (500,731,755,780,978):
            a.panel('Light','x',8315,8336,y-51,y+51,z,z+9,3)
        screen(a,'4B',(8313,y,877),NY,Z,93,108,NX)
        for zz in (810,946):a.panel('Green','x',8312,8335,y-26,y+26,zz,zz+5)
    a.box('Steel',8302,8440,-1438,-964,1032,1099)
    a.box('Lamp',8306,8312,-1362,-1033,1029,1033)

def server(a):
    # A single laminated pane avoids the double refraction of the old box.
    quad(a,'Glass',[(5310,-1601,443),(6054,-1601,443),(6054,-1601,850),(5310,-1601,850)],Y)
    a.box('Ink',5301,6058,-1900,-1892,402,875)
    a.box('Steel',5301,6058,-1895,-1598,402,448)
    a.box('Steel',5301,6058,-1895,-1598,846,875)
    for x in (5307,5459,5751,6047):
        a.panel('Steel','y',-1644,-1597,x-10,x+10,435,863,5)
        a.panel('Alu','y',-1600,-1595,x-4,x+4,454,826,2)
    for x in (5382,5607,5897):
        a.box('Lamp',x-61,x+61,-1682,-1653,840,846)
    for j,x in enumerate((5533,5677,5823,5968)):
        north(a,'Steel',x,617,141,335,(-1897,-1733),9)
        north(a,'Rubber',x,616,128,319,(-1742,-1715),8)
        for q in (-1,1):
            xx=x+q*61
            north(a,'Alu',xx,618,6,331,(-1729,-1701),2)
            for z in range(479,775,33):
                north(a,'Ink',xx,z,3,8,(-1700,-1699),1)
        for i in range(8):
            z=480+32*i
            north(a,'Trim' if i%3 else 'Light',x,z,114,29,(-1721,-1695),4)
            north(a,'Grill',x-12,z,67,20,(-1696,-1693),2)
            for dx in range(-41,19,6):
                north(a,'Ink',x+dx,z,3,15,(-1693,-1692))
            for k in range(3):
                north(a,'Green' if (i+j+k)%6 else 'LampAmber',x+33+k*6,z+5,2,3,(-1693,-1691))
        for h in (505,634,698):
            for dx in (-2,2):
                pts=[(x-38+dx,-1689,h),(x-42+dx,-1662,h-4),(x-58+dx,-1658,h-21),(x-57+dx,-1664,h-52),(x-48+dx,-1707,h-65)]
                for p,q in zip(pts,pts[1:]):
                    tube(a,'Teal' if dx==2 else 'Rubber',p,q,1.65,10)
                    disk(a,'Alu',p,Y,1.3,2.4,10)
        screen(a,'4T' if j%2 else '3C',(x,-1700,754),X,Z,95,33,Y)
        tube(a,'Teal',(x,-1795,777),(x,-1795,839),17,16)
        collar(a,(x,-1795,798),Z,17)
    for y in (-1818,-1759):
        tube(a,'Steel',(5320,y,821),(6058,y,821),23,18)
        for x in (5420,5560,5792,6020):collar(a,(x,y,821),X,23)
    for z in (520,655,760):
        p=(5381,-1699,z)
        ring(a,'Steel',p,Y,-118,15,40,62,n=32)
        ring(a,'Light',p,Y,15,20,46,52,n=32)
        for d in range(0,360,45):band(a,'Graphite',p,Y,6,11,10,45,d,d+29,40)
        disk(a,'Alu',p,Y,15,12,16)
        bolt(a,'Ink',add(p,(0,20,0)),Y,49,8,2,1)
    north(a,'Light',5680,851,739,31,(-1630,-1596),6)
    north(a,'Ink',5680,851,408,28,(-1597,-1595),5)
    a.box('Steel',6053,6060,-1897,-1601,400,852)
    # Cap the slope stringers at the original 25 tread positions.
    for i in range(25):
        x=6070+i*36
        z=900-i*20
        a.box('Steel',x+1,x+35,-1862,-1599,z+.1,z+1.4,2)
        a.box('Light',x+27,x+35,-1853,-1609,z+1.4,z+2.2)
        for y in (-1842,-1647):
            a.box('Lamp' if i%4==0 else 'Alu',x+30,x+34,y,y+24,z+2.2,z+2.5)
    a.prism('Steel','y',-1600,-1586,[(6066,905),(6971,403),(6971,369),(6066,867)])
    a.prism('Cobalt','y',-1586,-1584,[(6067,894),(6968,394),(6968,382),(6067,882)])
    for x in range(6120,6950,126):
        z=900-(x-6070)*5/9
        disk(a,'Alu',(x,-1583,z-18),Y,1,6,8)
    for y in (-1843,-1617):
        a.box('Steel',5405,6068,y-14,y+14,899,901)
        for x in range(5422,6023,102):
            a.box('Light',x,x+63,y-3,y+3,901,902)
    a.box('Grill',5414,6060,-1826,-1634,895,900.5)
    for x in range(5422,6051,11):
        a.box('Light',x,x+3,-1820,-1640,900.5,901.4)
    # Low ceiling and wall reveal at the hatch.
    a.panel('Graphite','y',-1900,-1897,5400,6800,900,1200)
    for x in (5550,5860,6170,6480,6720):
        w=150 if x!=6720 else 76
        north(a,'Silk',x,1032,w*2,227,(-1897,-1893),16)
        north(a,'Steel',x,957,w*2-21,32,(-1893,-1891),8)
    a.box('Ink',5400,6780,-1895,-1850,1154,1199)
    for x in (5480,5880,6280):
        a.box('Lamp',x,x+316,-1869,-1863,1152,1154)
    a.box('Graphite',5400,6780,-1834,-1540,1190,1200)
    for x in (5510,5790,6070,6350,6630):
        a.box('Trim',x-55,x+55,-1828,-1580,1186,1191,10)
    for x in (5705,6325):
        a.panel('Steel','y',-1893,-1888,x-11,x+11,916,1157,6)
        a.panel('Alu','y',-1888,-1886,x-4,x+4,921,1146,2)
    north(a,'Ink',5860,1050,225,89,(-1893,-1889),11)
    north(a,'Teal',5860,1022,206,17,(-1889,-1888),3)

def vaults(a):
    # Faceted ceiling coffers in the raised bays. Clear central jump columns.
    for c in (6100,7550):
        for s in (-1,1):
            def side(l,r):return sorted((c+s*l,c+s*r))
            pts=[(c+x*s,z) for x,z in [(594,1200),(558,1200),(355,1427),(355,1496),(600,1496)]]
            a.prism('Silk','y',-1498,-952,pts)
            for y in (-1451,-1217,-990):
                a.prism('Steel','y',y-22,y+22,[(c+s*x,z) for x,z in [(598,1184),(551,1184),(327,1422),(327,1495),(367,1495),(367,1430),(580,1220),(598,1220)]])
                beam(a,'Alu',(c+s*551,y,1185),(c+s*326,y,1422),16,9)
            for x in [268,320]:
                tube(a,'Steel' if x==268 else 'Teal',(c+s*x,-1499,1438),(c+s*x,-950,1438),20,20)
                for y in (-1438,-1217,-990):collar(a,(c+s*x,y,1438),Y,20)
            a.box('Light',*side(216,240),-1497,-955,1433,1481)
            a.box('Lamp',*side(219,234),-1454,-987,1431,1434)
        for y in (-1484,-970):
            a.box('Steel',c-346,c+346,y-15,y+15,1411,1498,12)
            a.box('Trim',c-217,c+217,y-14,y+14,1408,1412)
        for y in (-1395,-1222,-1051):
            a.box('Grill',c-186,c+186,y-65,y+65,1438,1449,11)
            for i in range(-7,8):
                a.box('Light',c+i*23-3,c+i*23+3,y-52,y+52,1433,1439)
        a.box('Graphite',c-603,c+603,-952,-900,1100,1200)
        a.box('Light',c-590,c+590,-955,-950,1107,1119)
    for x,W in ((5474,74),(6800,148),(8224,74)):
        north(a,'Graphite',x,800,W*2,799,(-906,-900))
        north(a,'Silk',x,807,W*1.77,657,(-914,-905),min(44,W*.37))
        north(a,'Steel',x,554,W*1.44,92,(-917,-913),11)
        north(a,'Teal',x,786,W*.7,298,(-919,-914),16)
        north(a,'Lamp',x,788,5,225,(-920,-919))
        a.xprism('Steel',x-W,x+W,[(-901,972),(-919,972),(-1006,1104),(-1203,1174),(-1203,1199),(-901,1199)])
        for xx in (x-W+18,x+W-18):
            beam(a,'Light',(xx,-922,985),(xx,-1010,1101),14,16)
    # End face above D4 and beneath L9
    for i in range(4):
        y=-1550+177*i
        a.panel('Steel','x',5400,5408,y-88,y+87,803,1185,12)
        a.panel('Silk','x',5408,5410,y-74,y+74,843,1140,20)
    a.panel('Ink','x',5409,5415,-1502,-961,918,1061,18)
    a.panel('Cobalt','x',5415,5418,-1479,-991,923,963,8)
    # Chamfered transfer arch over the core approach
    a.box('Graphite',7800,8700,-2500,-1500,1193,1200)
    for yy,s,x0 in ((-2500,1,7800),(-1500,-1,8300)):
        def jaw(m,d,D,lo,hi,z,h,k=0):
            a.panel(m,'y',*sorted((yy+s*d,yy+s*D)),lo,hi,z,h,k)
        jaw('Steel',0,5,x0,8700,400,1198)
        jaw('Light',5,8,x0+10,8690,440,516,10)
        jaw('Silk',5,9,x0+16,8687,546,983,27)
        jaw('Cobalt',9,10,x0+16,8687,718,760)
        for x in range(x0+49,8660,214):
            jaw('Steel',9,14,x-9,x+9,424,1013)
            jaw('Lamp',14,15,x-3,x+3,581,711)
        for x in (8355,8616):
            a.xprism('Steel',x-34,x+34,[(yy+s*d,z) for d,z in ((0,412),(17,412),(17,931),(188,1101),(275,1118),(275,1200),(0,1200))])
            beam(a,'Alu',(x,yy+s*19,932),(x,yy+s*190,1105),49,8)
            jaw('Teal',17,21,x-26,x+26,566,902,10)
            jaw('LampAmber',21,22,x-16,x+16,869,876)
        for x in (7960,8020,8080):
            if s==1:jaw('Steel',8,13,x-17,x+17,872,946,5)
    for y in (-2120,-2050,-1980,-1910):
        tube(a,'Steel' if y!=-2050 else 'Copper',(7820,y,1152),(8695,y,1152),30,20)
        for x in (7848,8244,8570):collar(a,(x,y,1152),X,30)
    for x in (7850,8100,8355,8616):
        a.box('Steel',x-36,x+36,-2282,-1718,1097,1197,14)
        a.box('Lamp',x-10,x+10,-2150,-1850,1093,1097)
    a.panel('Graphite','x',8570,8650,-2281,-1719,1003,1134,33)
    a.panel('Cobalt','x',8564,8570,-2255,-1745,1015,1124,32)
    a.panel('Ink','x',8561,8565,-2244,-1756,1021,1118,27)
    a.box('Graphite',6820,7799,-2097,-1500,1194,1200)
    for x in (6890,7160,7430,7700):
        a.box('Light',x-31,x+31,-1978,-1510,1164,1195,8)
        a.box('Lamp',x-8,x+8,-1890,-1600,1162,1165)


def deck(a):
    # Open corners preserve all three CX inspection slots.
    patches=[(3800,4200,-2100,-1000),(4200,5200,-2100,-1700),(4200,5300,-1400,-1000),
      (5300,6800,-1900,-900),(6800,7380,-3100,-900),(7720,7800,-3100,-900),
      (7380,7720,-3100,-2610),(7380,7720,-2290,-1880),(7380,7720,-1565,-1210),
      (7800,8300,-2500,-900),(8300,8700,-2500,-1500)]
    for x,X1,y,Y1 in patches:a.box('Walk',x,X1,y,Y1,400.2,403.5)
    for lo,hi in ((-2610,-2290),(-1880,-1565),(-1210,-900)):
        # Slim transverse straps reveal the existing luminous service glass between them.
        for j in (-1,1):
            ym=(lo+hi)/2+j*92
            a.box('Steel',7381,7719,ym-10,ym+10,400.5,403.6)
            for x in (7400,7700):
                a.box('Alu',x-9,x+9,ym-6,ym+6,403.6,403.9)
        for x in (7374,7726):
            a.box('Steel',x-7,x+7,lo,hi,400,403.9)
            for y in (lo+23,hi-23):
                a.box('Alu',x-5,x+5,y-11,y+11,403.9,404.3)
        for y in (lo,hi-4 if hi==-900 else hi):
            a.box('Light',7381,7719,y-4,y+4,401,403.95)
            for x in (7408,7692):
                a.box('Teal',x-19,x+19,y-3,y+3,403.95,404.2)
    def stripe(x,X1,y,col='Light'):
        a.box('Steel',x,X1,y-13,y+13,403.5,403.9)
        a.box(col,x,X1,y-4,y+4,403.9,404.1)
        for i in range(x+33,X1-58,182):
            a.box('Alu',i,i+46,y-6,y+6,404.1,404.3)
    for x,end,y in ((3840,5175,-1062),(3840,5175,-1338),(3840,5150,-1770),(3840,4880,-2030),
                  (5340,7330,-957),(5340,6760,-1508),(7790,8680,-2440),(8340,8680,-1564)):
        stripe(x,end,y,'Teal' if y not in (-1508,-1338,-1770) else 'Light')
    for x in (3860,4135):
        a.box('Steel',x-11,x+11,-2020,-1080,403.5,404)
    for x in (5194,5304,6775,8640):
        y=-2000 if x==8640 else -1200
        w=405 if x==8640 else 193
        a.box('Alu',x-29,x+29,y-w,y+w,403.5,404)
        a.box('Grill',x-17,x+17,y-w,y+w,404,404.3)
        for s in (-1,1):
            for i in range(4):
                a.box('SafetyYellow',x-26,x+26,y+s*(w-9-i*14)-4,y+s*(w-9-i*14)+4,404.4,404.7)
    for x in (5500,6860,8190):
        a.box('Steel',x-13,x+13,-1490,-1000,403.6,403.9)
        for j in range(6):a.box('Light',x-6,x+6,-1470+j*81,-1410+j*81,404,404.4)
    for x,y in ((3996,-1207),(6953,-1212),(8135,-2025)):
        for i in range(3):
            xx=x+60*i
            # amber like every other route chevron (wayfinding standard, 2026-12-13)
            a.prism('LampAmber','z',403.6,404.3,[(xx,y-59),(xx+18,y-59),(xx+51,y),(xx+18,y+59),(xx,y+59),(xx+33,y)])

def entry(a):
    # Switchback, leaving the approved view through the services divider.
    for y,s in ((-2100,1),(-1000,-1)):
        end=4896 if s==1 else 5298
        def wall(m,v,V,x,b,z,Z1,c=0):
            a.panel(m,'y',*sorted((y+s*v,y+s*V)),x,b,z,Z1,c)
        wall('Graphite',0,3,3800,end,401,798)
        for x in range(3820,end-100,258):
            e=min(x+250,end)
            wall('Silk',3,6,x,e,459,704,16)
            wall('Light',3,8,x,e,421,449,6)
            wall('Cobalt',6,7,x,e,527,551)
            wall('Ink',7,8,x+6,e-6,622,670,8)
            for i in range(4):
                wall('Light',8,9,x+19,e-19,632+i*9,635+i*9)
            a.xprism('Steel',x-14,x+2,[(y+s*v,z) for v,z in [(0,420),(9,420),(9,690),(94,773),(94,799),(0,799)]])
            wall('Lamp',9,10,x-8,x-4,581,679)
        a.xprism('Light',3800,end,[(y+s*v,z) for v,z in [(0,690),(9,690),(87,775),(87,797),(0,797)]])
        for x in range(3848,end-159,260):
            wall('Ink',86,92,x,x+155,766,788)
            wall('Lamp',91,94,x+11,x+144,768,777)
    for y0,y1 in ((-2100,-1700),(-1400,-1000)):
        y=(y0+y1)/2
        end=5200 if y0==-2100 else 5300
        a.box('Steel',3800,end,y0,y1,790,800)
        for x in range(3860,end-150,253):
            a.box('Graphite',x,x+203,y-98,y+98,781,792,16)
            a.box('Trim',x+22,x+180,y-56,y+56,778,781)
            a.box('Light',x-47,x-28,y-135,y+135,769,792)
            a.box('Lamp',x-43,x-32,y-74,y+74,767,770)
    a.box('Graphite',3800,4200,-1700,-1400,790,799)
    for y in (-2040,-1550,-1050):
        a.panel('Steel','x',3800,3810,y-53,y+53,409,790,11)
        a.panel('Lamp','x',3810,3811,y-4,y+4,520,701)
    for y in (-1794,-1300):
        a.panel('Silk','x',3800,3808,y-185,y+185,419,729,17)
        a.panel('Cobalt','x',3808,3810,y-183,y+183,502,636,9)
        a.panel('Ink','x',3810,3811,y-168,y+168,514,624,8)
    # Relay indicator islands inside the window, preserving the cross-view between them.
    for x in (4536,4986):
        a.box('Steel',x-72,x+72,-1582,-1506,442,529,11)
        for y,s in ((-1582,-1),(-1506,1)):
            a.panel('Ink','y',*sorted((y,y+8*s)),x-61,x+61,445,526,9)
            screen(a,'1A' if x==4536 else '3C',(x,y+9*s,487),X if s==1 else NX,Z,98,61,Y if s==1 else NY)
            for j in range(3):
                a.panel('Green' if j!=1 else 'Lamp','y',*sorted((y+s*8,y+s*10)),x-41+j*13,x-34+j*13,450,454)
    for x in (4244,4633,5010):
        for y in (-1701,-1399):
            a.panel('Light','y',y-2,y+2,x,x+19,433,765,3)
    a.box('Steel',4208,5198,-1688,-1412,426,444)
    for x in (4390,4840,5110):
        for j in range(3):
            tube(a,'Teal' if j==1 else 'Steel',(x+j*24,-1532,440),(x+j*24,-1532,772),10,16)
            for z in (489,716):collar(a,(x+j*24,-1532,z),Z,10)
    # D4 & hatch mechanism surrounds outside the swept opening.
    a.panel('Silk','x',5300,5308,-1584,-1401,407,799)
    a.panel('Silk','x',5300,5308,-999,-901,407,799)
    for x0,s in ((5300,1),(5200,-1)):
        for y in (-1436,-964):
            if s<0:continue
            a.box('Steel',x0,x0+29,y-28,y+28,406,795,8)
            a.box('Light',x0+29,x0+31,y-17,y+17,444,719,4)
            for z in (493,526,559):
                a.box('Green',x0+31,x0+32,y-8,y+8,z,z+13)
        a.box('Steel',*sorted((x0,x0+48*s)),-1399,-1001,768,800,8)
        for y in (-1320,-1080):
            tube(a,'Alu',(x0+29*s,y-62,766),(x0+29*s,y+62,766),7,16)
            collar(a,(x0+29*s,y,766),Y,8)
    for y in (-1871,-1587):
        a.box('Graphite',5400,5423,y-18,y+18,901,1181,5)
        for z in range(949,1085,40):
            a.box('Green',5423,5424,y-6,y+6,z,z+19)
    a.box('Steel',5401,5440,-1847,-1613,1161,1186,5)
    a.box('Lamp',5412,5422,-1793,-1661,1159,1162)

def lift(a):
    a.panel('Steel','x',6800,6803,-2098,-1902,403,1194,12)
    a.panel('Silk','x',6803,6805,-2087,-1913,456,1120,23)
    a.panel('Ink','x',6805,6806,-2078,-1922,578,788,20)
    a.panel('Cobalt','x',6806,6807,-2072,-1928,585,666,12)
    for z in range(865,1066,21):
        a.panel('Steel','x',6805,6807,-2042,-1958,z,z+11,4)
    a.panel('Lamp','x',6805,6807,-2050,-1950,803,810)
    # All vertical equipment mounted outside the east wall flight zone.
    for axis,plane,s,mid,low in [('y',-3100,1,7300,400),('x',6800,1,-2600,400),('y',-2100,-1,7300,1200)]:
        def face(m,h,H,r,R,z,Z1,k=0):
            a.panel(m,axis,*sorted((plane+s*h,plane+s*H)),mid+r,mid+R,z,Z1,k)
        def point(d,u0,z):
            return (mid+u0,plane+s*d,z) if axis=='y' else (plane+s*d,mid+u0,z)
        face('Graphite',0,1,-498,498,low,1995)
        for j in (-1,1):
            def slab(m,d,D,x,b,z,Z1,k=0):
                face(m,d,D,*sorted((j*x,j*b)),z,Z1,k)
            slab('Silk',1,3,180,392,low+8,1933,34)
            slab('Steel',1,3,127,190,low+3,1941,11)
            slab('Light',3,3.6,139,145,low+36,1929)
            slab('Ink',3,3.6,151,178,low+40,1925)
            slab('Sweep',3.6,4.25,156,169,low+43,1922)
            slab('Teal',2,4,308,367,low+55,1911,9)
            # Recess guide services slightly into the wall.
            for x in (204,286):
                tube(a,'Light',point(-1.6,j*x,low+12),point(-1.6,j*x,1930),6,16)
            for z in range(534,1900,343):
                if z<low+115:continue
                slab('Steel',3,6,216,280,z-82,z+64,10)
                for x in (229,249,268):
                    ins(a,'Porcelain',point(0,j*x,z-67),Z,128,3,7,6,5,12)
                for h in (-76,62):slab('Light',6,7,219,278,z+h,z+h+9)
        for z in (751,1094,1437,1780):
            if z<low:continue
            face('Steel',1,5.05,-377,377,z-83,z+83,32)
            for i in (-2,-1,0,1,2):
                xx=i*147
                face('CopperDark',5,6,xx-68,xx+68,z-56,z+56,14)
                for j in range(-4,5):
                    span=61-max(abs(j)-2,0)*9
                    face('Copper' if abs(j)<4 else 'Alu',6,7,xx-span,xx+span,z+j*11-3,z+j*11+3,2)
                for h in (-62,57):
                    face('Light',5,6.5,xx-54,xx+54,z+h,z+h+5)
                for j in (-1,1):
                    face('Alu',6,7.9,xx+62*j-6,xx+62*j+6,z-68,z+68,5)
                    face('Ink',7.9,8,xx+62*j-3,xx+62*j+3,z-10,z+10)
            face('Sweep',5,5.7,-238,238,z-77,z-69)
        for z in (926,1270,1611):
            if z<low:continue
            if z!=1270:
                # Closed induction winding behind a four-way clamped circular pole shoe.
                p=point(1.45,0,z)
                normal=X if axis=='x' else (Y if s>0 else NY)
                ring(a,'Steel',p,normal,0,3.2,1,117,n=64)
                ring(a,'Alu',p,normal,3.2,4,102,111,n=64)
                ring(a,'CopperDark',p,normal,3.2,3.4,60,102,n=72)
                ring(a,'Ink',p,normal,2,4,1,60,n=64)
                ring(a,'Sweep',p,normal,4,4.8,52,55,n=64)
                for d in range(0,360,30):
                    for j in range(7):
                        band(a,'Copper',p,normal,3,4.5,65,97,d+2+j*3.6,d+4.1+j*3.6,96)
                    band(a,'Light',p,normal,3,5,56,102,d-3,d+2,96)
                    if d%90==0:
                        band(a,'Silk',p,normal,4.75,6,58,107,d-10,d+10,96)
                        band(a,'Ink',p,normal,6,6.25,69,95,d-6,d+6,96)
                        band(a,'LampAmber',p,normal,6.25,6.5,75,89,d-2,d+2,96)
                bolt(a,'Ink',add(p,mul(normal,4)),normal,106,24,3,1.5)
                for h in (-21,0):
                    a.prism('Sweep',axis,*sorted((plane+s*5.45,plane+s*6.1)),[(mid+x,z+h+dz) for x,dz in [(-32,0),(-32,9),(0,24),(32,9),(32,0),(0,15)]])
                continue
            face('Ink',1,4,-118,118,z-76,z+76,18)
            for i in (0,1,2):
                zz=z-57+i*37
                pts=[(-74,0),(-74,16),(0,45),(74,16),(74,0),(0,29)]
                a.prism('Sweep',axis,*sorted((plane+s*4,plane+s*5)),[(mid+x,zz+t) for x,t in pts])
        face('Steel',1,6,-490,490,1934,1992)
        for x in range(-424,436,111):
            face('Light',6,7,x-40,x+40,1944,1983,9)
            face('Lamp',7,8,x-26,x+26,1959,1966)
    for z in (581,948,1314,1698):
        a.panel('Steel','x',7794,7800,-3050,-2810,z-134,z+129,25)
        a.panel('Teal','x',7793,7794,-3000,-2840,z-105,z+100,19)
        for k in range(6):
            a.panel('Light','x',7792,7793,-2987,-2853,z-76+25*k,z-62+25*k)
    a.panel('Cobalt','y',-3095,-3093,7140,7460,481,624,28)
    a.panel('Ink','y',-3093,-3092,7151,7449,491,614,23)

def launchpad(a):
    p=(7300,-2600,400)
    lathe(a,'Steel',p,Z,[(1,0),(1,110),(6,110),(9,100),(9,0)],72)
    disk(a,'Launch',p,Z,9.2,92,96)
    ring(a,'Alu',p,Z,8,9.6,92,98,n=96)
    ring(a,'LampBlue',p,Z,8,9.3,98,100,n=96)
    bolt(a,'Ink',(7300,-2600,408),Z,104,32,1.6,1.4)
    # Break the outer shoe carrier along the inspection slot at x 7380.
    for i in range(20):
        b=i*18
        if b>=198 and b<288:continue
        for m,r,R,h,H,g in [('Steel',110,198,3.5,4.5,.3),('Alu',115,125,4.5,5.3,1),
            ('Ink',128,171,4.5,6,1),('CopperDark',135,166,6,6.6,1.7),
            ('Silk',176,191,4.5,5.4,.6),('LampBlue',179,183,5.4,5.6,3)]:
            band(a,m,p,Z,h,H,r,R,b+g,b+18-g,140)
        for j in range(7):band(a,'Copper',p,Z,6.6,7,136,164,b+2+j*2,b+3.25+j*2,140)
        for d in (b+1.2,b+16.8):
            q=polar(p,Z,6,147,d)
            disk(a,'Light',q,Z,1.4,4,8)
        if i%3==0:band(a,'LampAmber',p,Z,5.3,5.7,117,122,b+4,b+13,144)
    for r in (208,245):
        for i in range(0,360,20):
            if i>=180 and i<300:continue
            band(a,'Teal' if r==208 else 'Light',p,Z,3.6,4.2,r,r+5,i+1,i+17,120)


groups=[('Network',(6600,-820,740),consoles),('Server',(5700,-1700,620),server),('Coffers',(6900,-1580,1100),vaults),
        ('Concourse',(6120,-1300,400),deck),('Switchback',(4440,-1400,540),entry),('Transfer',(7300,-2600,1200),lift),
        ('Launcher',(7300,-2600,400),launchpad)]
targets={n:path+'/SM_Z3_'+n for n,_,_ in groups}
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
    a.set_actor_label('Z3_'+name)
    a.set_folder_path('Induction/Z3Operations/'+sub)
    a.set_actor_enable_collision(False)
    return a

def spawn(m,name,pos,sub='Structure',yaw=0,scale=(1,1,1),pitch=0):
    a=tag(ed.spawn_actor_from_object(m,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch)),name,sub)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(u.Vector(*scale))
    return a


kit={
    "M04": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/CABLE_PIPE/SM_CABLE_MASS_01",
    "M05": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/CABLE_PIPE/SM_CABLE_MASS_02",
    "M12": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/CABLE_PIPE/SM_PIPE_CONNECTOR_01",
    "M21": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/BRACKET/SM_CEILING_BRACKET",
    "M22": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/BRACKET/SM_CONNECTION_DEVICE_01",
    "M26": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/COMPUTER/SM_COMPUTER_01",
    "M27": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/COMPUTER/SM_COMPUTER_02",
    "M31": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/LAMP/SM_LAMP_02",
    "M34": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/LAMP/SM_SCANNER_01",
    "M36": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE",
    "M37": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_ELECTRIC_BOX_01_OPEN",
    "M38": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_ELEVATOR_CONSOLE_01",
    "M49": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/OTHERS/SM_SACANNER_01_OUT",
    "M55": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/STAIRS/SM_STAIRCASE_CONNECTION_02",
    "M61": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/TRACK/SM_TRACK_02",
    "M77": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/DOOR_FRAME/SM_DOOR_03_BRACKET_01",
    "M78": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/DOOR_FRAME/SM_DOOR_03_BRACKET_02",
    "M87": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/DOOR_FRAME/SM_DOORFRAME_01_UP",
    "M108": "/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/WALL/SM_WALL_04_DOWN"
}
def plant(mats):
    serial=0
    def fit(k,pos,scale=1,yaw=0,pitch=0,roll=0,display=None):
        nonlocal serial
        serial+=1
        a=spawn(load(kit[k]),'Hardware%03d'%serial,pos,'Hardware',yaw,(scale,)*3 if isinstance(scale,(float,int)) else scale,pitch)
        if roll:a.set_actor_rotation(u.Rotator(yaw=yaw,pitch=pitch,roll=roll),False)
        a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-a.get_actor_bounds(False)[0],False,False)
        c=a.static_mesh_component
        for j,m in enumerate(c.get_materials()):
            if not m:continue
            nm=m.get_name().lower()
            if display and any(t in nm for t in ('screen','display','monitor')):c.set_material(j,mats[display])
            if nm in ('mi_metal_02','mi_metal_04','mi_metal_08'):c.set_material(j,mats['Steel' if j%2 else 'Light'])
    for x in (5800,6400):
        fit('M26',(x,-830,627.9),1.08,180,display='3C' if x<6000 else '1B')
        for j in (-1,1):
            fit('M04',(x+j*162,-805,824),(.29,.83,.71))
            fit('M22',(x+j*160,-811,993),.43,180)
    for i in range(7):
        fit('M37' if i==2 else 'M36',(6110,-833,656+i*52),.9,0,0,-90)
    for x in (7296,7804):
        fit('M27',(x,-835,583.6),.96,180,display='0C' if x>7550 else '3T')
    fit('M27',(7550,-837,587.9),1.03,180,display='2T')
    for x in (6100,7550):
        for k in (-1,1):
            fit('M108',(x+k*211,-802,475),(.99,.96,.55),180)
            fit('M31',(x+k*268,-827,1031),1.08)
            fit('M21',(x+k*320,-1200,1447),.88,90)
            fit('M61',(x+k*199,-1229,1460),1.65,90)
    for y in (-1318,-1190,-1062):
        fit('M38',(8319,y,618),.96,-90)
        fit('M05',(8380,y,680),.83)
        fit('M34',(8317,y,998),1, -90)
    for i,x in enumerate((5533,5677,5823,5968)):
        for z in (511,575,639,703):
            fit('M37' if i==1 and z==639 else 'M36',(x,-1690,z),(.87,.42,.94),180,0,-90)
        fit('M04',(x+54,-1670,615),(.23,.81,.63),180)
        fit('M12',(x,-1798,809),.85)
    fit('M05',(5400,-1810,615),1.19)
    for x in (5384,6050):
        fit('M31',(x,-1680,799),.74,90)
    for x in (6050,6448):
        fit('M55',(x,-1590,887-(x-6070)*5/9),.69,0,-29)
    # Scanner heads, overhead beam carriages, fitted rams and feeds.
    for x,yaw in ((5345,90),(5163,-90),(5430,90)):
        y,z=(-1730,1162) if x==5430 else (-1200,767)
        fit('M87',(x,y,z+7),.8 if x==5430 else 1.28,yaw)
        fit('M34',(x,y,z-14),.77 if x==5430 else .99,yaw)
    for y in (-1437,-966):
        fit('M77',(5334,y,585),1.17,90)
    for y in (-1875,-1586):
        fit('M78',(5425,y,1028),.82,90)
    for x in (4352,4840):
        fit('M49',(x,-1545,465),.75)
    for x in (6830,7740):
        fit('M61',(x,-3099,767),(.97,.8,.69),0,90)
    for x in (6927,7673):
        for z in (521,910,1270,1633):
            fit('M22',(x,-3102,z),(.88,.6,.87),180,90)
    for x in (8170,8460):
        fit('M31',(x,-2482,934),.89)
    return serial


def signs():
    ref=next(a for a in ed.get_all_level_actors() if a.get_actor_label()=='Induction_UpperGateMark').text_render
    idx=0
    def put(txt,pos,yaw,size):
        nonlocal idx
        idx+=1
        a=tag(ed.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(yaw=yaw)),'ID%02d'%idx,'Identification')
        t=a.text_render
        t.set_font(ref.font)
        t.set_text_material(ref.text_material)
        t.set_text(txt)
        t.set_world_size(size)
        t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
        t.set_collision_profile_name('NoCollision')
    put('CORE    /    02      +      SYSTEMS',(7550,-900,1074),-90,28)
    for txt,x,z in [('CONTAINMENT',7804,965),('THERMAL',7804,794),('TRANSFORMERS',7296,965),('COOLANT',7296,794)]:
        put(txt,(x,-821,z),-90,16)
    put('PUMP HALL',(6400,-792,987),-90,25)
    put('GRID LOAD',(5800,-792,987),-90,25)
    put('DB    /    03',(8300,-1200,1066),180,28)
    put('S3     /     COMPUTE',(5680,-1593,851),90,20)
    for i,x in enumerate((5533,5677,5823,5968)):
        put('N  0'+str(i+1),(x,-1686,790),90,13)
    put('CORE   GALLERY',(8559,-2000,1074),180,43)
    put('OPERATIONS',(5417,-1230,1006),0,47)
    put('03     /     SYSTEM CONTROL',(5420,-1230,943),0,16)
    put('09   /   SERVICE',(5860,-1887,1061),90,20)
    put('L9',(6808,-2000,720),0,64)
    put('<  SERVICE',(6808,-2000,627),0,19)
    put('VT    01',(7300,-3091,572),90,53)
    put('ROOF   TRANSFER',(7300,-3091,520),90,17)
    put('<    03    /    OPS',(3813,-1794,575),0,32)   # was '>': the turn to D4 is to the reader's left (wayfinding audit 2026-12-13)
    put('D4    /    ACCESS',(3813,-1300,575),0,28)

def lighting():
    def rect(name,p,yaw,pitch,col,cd,r,w,h,sh=True):
        a=tag(ed.spawn_actor_from_class(u.RectLight,u.Vector(*p),u.Rotator(yaw=yaw,pitch=pitch)),name,'Lighting')
        c=a.light_component
        c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
        c.set_light_color(u.LinearColor(*col,1))
        c.set_intensity(cd)
        c.set_attenuation_radius(r)
        c.set_editor_property('source_width',w)
        c.set_editor_property('source_height',h)
        c.set_cast_shadows(sh)

    white=(.72,.87,1.)
    warm=(1.,.75,.50)
    cool=(.19,.65,1.)
    for x in (6100,7550):
        rect('Vault'+str(x),(x,-1240,1398),0,-90,white,172 if x==6100 else 241,1290,693,295)
        rect('Console'+str(x),(x,-875,1034),90,-81,white,43,655,756,30)
    rect('Board',(7530,-945,808),-90,-17,(.15,.67,.93),54,882,600,240,False)
    rect('Cabinet',(5670,-1627,818),-90,-59,white,45,550,540,46)
    rect('Stairs',(6590,-1670,1140),0,-81,warm,45,754,310,48)
    rect('Entry',(4020,-1550,748),0,-64,white,45,779,670,100)
    for y in (-1900,-1200):
        rect('Run'+str(y),(4740,y,737),0,-85,white,43,584,225,85)
    rect('Threshold',(8220,-2020,1060),0,-66,white,130,1025,614,154)
    rect('Shaft',(7300,-2160,1380),-90,-42,white,295,1620,630,367)
    rect('Projector',(7300,-2610,434),0,90,cool,58,678,186,186,False)
    rect('Guide',(7640,-2450,1878),180,-23,white,141,1042,589,191)

def replace(a):
    n=a.get_actor_label()
    return (n in ['Blue_Route_UpperHall','Blue_Route_UpperHallJog','Blue_Route_WindingHall','Blue_Light_WindingHall','Blue_Light_UpperHall']
            or n.startswith('CW_') and not n.startswith(('CW_Block','CW_Guard','CW_ServerGlassCollision','CW_D4Door','CW_Beam','CW_ShaftCables','CW_BayD_','CW_BayE_'))
            and not (n=='CW_Divider' and isinstance(a,u.StaticMeshActor)))

def place():
    assert current in (study,main)
    old=[a for a in ed.get_all_level_actors() if a.get_level()==level]
    pad=next(a for a in old if a.get_actor_label()=='Blue_Pad_ShaftToRoof')
    leaf,=[c for c in pad.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Pad']
    assert leaf.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    assert all(any(a.get_actor_label()==key for a in old) for key in ('CW_Guard_R1','CW_ServerGlassCollision','CW_D4Door','CW_Architecture','Z1_Receiver'))
    baked={k:load(p) for k,p in targets.items()}
    m=materials(False)
    for a in old:
        n=a.get_actor_label()
        if n.startswith('Z3_') and str(a.get_folder_path()).startswith('Induction/Z3Operations/'):
            assert ed.destroy_actor(a)
        elif replace(a):
            a.modify()
            a.root_component.modify()
            a.root_component.set_visibility(False,True)
            a.set_actor_hidden_in_game(True)
    pad.modify()
    leaf.modify()
    leaf.set_visibility(False,False)
    leaf.set_hidden_in_game(True,False)
    for k,p,_ in groups:spawn(baked[k],k,p)
    count=plant(m)
    signs()
    lighting()
    return [count,len([a for a in ed.get_all_level_actors() if a.get_actor_label().startswith('Z3_')])]

if globals().get('MODE'):
    assert not les.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    result=dict(bake=bake,place=place)[MODE]()
