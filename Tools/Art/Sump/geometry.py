"""Blue Z5. Centimetres in the existing arena frame. The original ramp planes
and the lower ring stay in place. Only the thin tread finish uses their collision.
"""
import math, runpy
from pathlib import Path
k=runpy.run_path(str(Path(__file__).resolve().parents[1]/'InductionCore/core.py'))
A,tube,ring,lathe,bolt,disk,collar,polar,obox,X,Y,Z,NX=[k[n] for n in
    'A tube ring lathe bolt disk collar polar obox X Y Z NX'.split()]
NY=(0,-1,0)
centres={'Drain':(8230,-2100,-250),'Lift':(8000,-1730,100),
         'Header':(8230,-3000,0),'Race':(8500,-2060,0),
         'Outlet':(8910,-1550,-270),'Rim':(11400,0,-500)}

def grate(a,x,X1,y,Y1,z,along=False):
    def bar(m,b,B,l,L,h,H):
        if along:a.box(m,x+l,x+L,y+b,y+B,z+h,z+H)
        else:a.box(m,x+b,x+B,y+l,y+L,z+h,z+H)
    w,l=(Y1-y,X1-x) if along else (X1-x,Y1-y)
    bar('Ink',0,w,0,l,0,.52)
    bar('Grill',3,w-3,1,l-1,.55,.79)
    for s in (0,w-3):bar('Light',s,s+3,0,l,.5,1.04)
    for i in range(6,l-4,26):bar('Steel',3,w-3,i,i+3,.8,1.14)
    for i in range(16,l-30,192):bar('LampAmber',w-7,w-4,i,i+26,.81,.95)

def Drain(a):
    # The drop ledge is open all the way along the west ramp. No lip rail.
    a.box('Walk',7800,8700,-3200,-2700,-199.95,-199.45)
    a.box('Wet',8300,8700,-1500,-1200,-499.96,-499.45)
    grate(a,7830,8670,-3145,-3100,-199.4,True)
    grate(a,8340,8685,-1254,-1223,-499.36,True)
    for x in range(7824,8650,72):
        a.box('Amber',x,x+32,-2742,-2729,-199.38,-198.94)
    for x in (7928,8080,8232,8384):
        for s in (-1,1):
            a.prism('SafetyYellow','z',-199.39,-198.86,[(x,-2923+s*59),(x+20,-2923+s*59),
                       (x+54,-2923),(x+34,-2923)])
    for mid,slope in [(8000,1/6),(8500,-.25)]:
        def strip(m,dx,D,y,Y1,lo,hi):
            if mid==8000:
                Y1=min(Y1,-1506)
                if y>=Y1:return
            z=-200+(y+2700)*slope
            h=-200+(Y1+2700)*slope
            a.prism(m,'x',mid+dx,mid+D,[(y,z+lo),(Y1,h+lo),(Y1,h+hi),(y,z+hi)])
        strip('Walk',-199,199,-2700,-1500,.06,.52)
        for s in (-1,1):
            def edge(m,d,D,y,Y1,lo,hi):strip(m,*sorted((s*d,s*D)),y,Y1,lo,hi)
            edge('Ink',120,173,-2699,-1501,.53,.83)
            edge('Grill',126,165,-2698,-1502,.85,1.1)
            edge('Alu',122,126,-2698,-1502,.91,1.39)
            edge('Light',165,169,-2698,-1502,.92,1.4)
            for y in range(-2694,-1510,30):
                edge('Steel',126,165,y,y+4,1.13,1.51)
            for y in range(-2677,-1580,147):
                edge('LampAmber' if mid==8500 else 'Teal',108,114,y,y+85,.62,1.15)
        for y in range(-2698,-1510,100):
            strip('Wet',-99,99,y,y+94,.54,.89)
            strip('Steel',-105,105,y+94,y+99,.54,1.21)
            for d in range(-87,88,43):
                strip('Light',d,d+22,y+86,y+89,.92,1.18)
    a.box('Graphite',8687,8699,-1499,-1201,-499.42,-499)

def lip(a):
    # Side of the L0 drop, visible even from the return route.
    a.panel('Graphite','x',7799,7802,-3198,-2701,-199,-1)
    for y in range(-3150,-2700,89):
        a.panel('Steel','x',7802,7806,y-34,y+34,-174,-24,9)
        a.panel('Light','x',7806,7808,y-18,y+18,-54,-43)
    a.prism('Steel','x',7799,7801,[(-2699,-198),(-1512,-.8),(-2699,-.8)])

def Lift(a):
    # West ramp service end. Shallow annular wet end, inspection port,
    # bolted bronze volute, and a pair of hard return lines.
    a.panel('Sea','y',-1504,-1499,7801,8199,-22,299)
    a.panel('Steel','y',-1508,-1504,7846,8154,16,275,35)
    a.panel('Ink','y',-1510,-1508,7860,8140,28,265,39)
    for x in (7823,8177):
        tube(a,'Copper',(x,-1516,-8),(x,-1516,301),12,28)
        for z in (38,221,275):collar(a,(x,-1516,z),Z,12)
        a.panel('Cast','y',-1515,-1504,x-20,x+20,63,96,5)
        tube(a,'Steel',(x,-1517,142),(8000+(x-8000)*.4,-1517,142),16,20)
    p=(8000,-1509,142)
    lathe(a,'Teal',p,NY,[(0,0),(0,107),(7,111),(17,106),(21,96),(21,0)],80)
    for m,h,H,r,R in [('Steel',16,23,82,96),('Alu',19,25,91,94),('Copper',19,26,74,81),
                       ('Ink',20,24,1,74),('Light',22,27,58,61),('Pilot',24,26,53,55),
                       ('Teal',24,31,5,23),('Alu',31,33,3,16)]:
        ring(a,m,p,NY,h,H,r,R,n=72)
    bolt(a,'Light',(8000,-1530,142),NY,100,20,3.1,5)
    for j in range(12):
        d=j*30
        ring(a,'CopperDark',p,NY,24,28,25,51,d,d+16,72)
        ring(a,'Light',p,NY,27,29,26,50,d+2,d+5,72)
        ring(a,'Steel',p,NY,23,26,63,71,d+1,d+26,84)
    for x in (7876,8124):
        a.panel('Teal','y',-1516,-1509,x-9,x+9,48,236,6)
        a.panel('Lamp','y',-1518,-1516,x-3,x+3,84,195,2)
    a.panel('Ink','y',-1514,-1504,7860,8140,257,296,9)
    # Quiet return ramp on the other face of the structural divider.
    a.panel('Graphite','x',8198,8201,-2698,-1505,-202,299)
    for j in range(4):
        y=-2550+j*298
        z=-200+(y+2700)/6
        a.panel('Form','x',8194,8198,y-141,y+141,z-20,289,21)
        a.panel('Steel','x',8190,8194,y-123,y+123,z+48,232,16)
        a.panel('Sea','x',8188,8190,y-118,y+118,z+59,225,13)
        for h in range(4):
            a.panel('Light','x',8186,8188,y-74,y+74,159+h*13,162+h*13)
        a.panel('Teal','x',8185,8188,y-117,y+117,89,123,4)
        a.panel('Lamp','x',8183,8185,y-108,y-103,92,120)
    for x in (7880,8110):
        a.box('Steel',x-16,x+16,-2699,-1501,297,301)
        for y in (-2560,-2110,-1660):a.box('Lamp',x-7,x+7,y-77,y+77,296,297)

def Header(a):
    # Condensate header along the outside wall of the trench.
    a.panel('Graphite','y',-3201,-3197,7801,8699,-201,299)
    for i in range(3):
        x=7950+i*300
        a.panel('Cast','y',-3197,-3192,x-144,x+144,-187,284,14)
        a.panel('Steel','y',-3192,-3186,x-125,x+125,-147,248,18)
        a.panel('Ink','y',-3186,-3183,x-113,x+113,-130,212,24)
        for h in range(9):
            a.panel('Struct','y',-3183,-3173,x-90,x+90,-112+h*16,-104+h*16,4)
        a.panel('Sea','y',-3186,-3178,x-123,x+123,128,176,8)
    header_lines(a)
    # Five-metre-high face seen straight across the drop.
    a.panel('Steel','x',8696,8701,-3199,-2701,-201,299)
    a.panel('Form','x',8693,8696,-3121,-2724,-148,257,28)
    a.panel('Sea','x',8689,8693,-3111,-2740,-72,219,31)
    a.panel('Ink','x',8685,8689,-3104,-2747,-30,114,13)
    for y in (-3088,-2763):
        a.panel('LampAmber','x',8682,8685,y-4,y+4,-16,95,3)
    for z in (-120,171):
        for y in range(-3050,-2780,27):
            a.panel('Struct','x',8683,8689,y-6,y+6,z-18,z+17,4)
    header_finish(a)

def header_lines(a):
    for z,r,m in ((66,25,'Teal'),(200,14,'Copper'),(244,10,'CopperDark')):
        tube(a,m,(7798,-3154,z),(8702,-3154,z),r,24)
        for x in (7840,8070,8130,8370,8430,8660):collar(a,(x,-3154,z),X,r)
    for x in (7815,8100,8400,8685):
        a.panel('Steel','y',-3198,-3166,x-14,x+14,-201,298,7)
        for z in (66,200,244):
            a.box('Light',x-8,x+8,-3172,-3151,z-13,z+13,3)
        a.panel('Lamp','y',-3166,-3164,x-5,x+5,-117,-17,4)

def header_finish(a,access=False):
    a.panel('Ink','x',7798,7803,-3199,-3001,0,297)
    for z in (24,240):
        a.panel('Copper','x',7803,7808,-3180,-3010,z-7,z+7,5)
    # Divider's leading edge is rounded off visually. Preserve the corner cut.
    a.panel('Steel','y',-2703,-2699,8200,8300,-201,298)
    a.panel('Teal','y',-2706,-2703,8206,8294,-159,263,10)
    a.panel('Ink','y',-2709,-2706,8224,8276,-121,182,10)
    for x in (8235,8265):
        a.panel('Alu' if access else 'LampAmber','y',-2711,-2709,x-4,x+4,-97,156,3)
    for x in (8000,8500):
        a.box('Steel',x-154,x+154,-3112,-3022,293,301,14)
        a.box('Lamp',x-115,x+115,-3088,-3047,291,293,8)
    if not access:lip(a)

def Race(a):
    # Exposed expansion joints and low return pipes follow the east descent.
    for side in (-1,1):
        wall=8500+side*200
        def face(m,p,q,y,Y1,z,Z1,c=0):
            a.panel(m,'x',*sorted((wall-side*p,wall-side*q)),y,Y1,z,Z1,c)
        face('Graphite',-1,2,-2699,-1500,-500,299)
        for i in range(4):
            y=-2550+i*300
            z=-200-(y+2700)*.25
            face('Form',2,5,y-146,y+146,z-44,291,13)
            face('Steel',5,9,y-132,y+132,z+74,199,24)
            face('Sea',9,11,y-124,y+124,z+87,180,21)
            face('Ink',11,13,y-110,y+110,z+100,z+221,13)
            for j in range(6):
                face('Light',13,16,y-87,y+87,z+117+16*j,z+122+16*j,2)
            face('Teal',11,14,y-117,y+117,70,127,6)
            face('Amber',14,16,y+46,y+98,86,96)
            face('LampAmber',9,12,y-124,y-119,z+117,98,2)
            # Kick lights under each return grille.
            face('Struct',5,10,y-79,y+79,z+35,z+56,6)
            face('LampAmber',10,12,y-53,y+53,z+40,z+48,3)
        # Keep the high services on the side walls. Neither crosses the jump lane.
        for z,r,m in ((222,16,'CopperDark'),(264,11,'Copper')):
            x=wall-side*21
            tube(a,m,(x,-2695,z),(x,-1506,z),r,22)
            for y in (-2630,-2350,-2050,-1750,-1570):collar(a,(x,y,z),Y,r)
            for y in (-2691,-1511):
                face('Steel',1,42,y-8,y+8,z-r-4,z+r+4,6)
        if side<0:
            face('Graphite',-1,3,-1500,-1201,-501,299)
            face('Steel',3,6,-1498,-1220,-471,260,16)
            face('Teal',6,9,-1480,-1240,-382,-227,15)
            face('Ink',9,11,-1470,-1250,-370,-239,13)
            face('Lamp',11,13,-1450,-1270,-257,-251)
    a.box('Steel',8432,8568,-2698,-1210,298,301)
    for y in (-2520,-2100,-1680,-1340):
        a.box('Light',8410,8590,y-31,y+31,295,298,8)
        a.box('Lamp',8430,8570,y-14,y+14,294,295,5)
    # End wall opposite the approaching player. Keep the final three metres open.
    a.panel('Graphite','y',-1202,-1199,8302,8699,-498,299)
    a.panel('Sea','y',-1204,-1202,8314,8624,-478,260,24)
    a.panel('Steel','y',-1205,-1203,8330,8609,-402,-215,19)
    a.panel('Ink','y',-1207,-1205,8338,8601,-395,-222,16)
    for x in (8360,8590):
        a.panel('LampAmber','y',-1209,-1207,x-4,x+4,-370,-239)
    for x in (8376,8470,8564):
        tube(a,'Teal',(x,-1236,-146),(x,-1236,301),25,24)
        for z in (-112,130,227):collar(a,(x,-1236,z),Z,25)
        a.panel('Steel','y',-1268,-1202,x-42,x+42,-198,-143,9)
        a.panel('Copper','y',-1272,-1268,x-27,x+27,-186,-165,5)

def Outlet(a):
    # The original cyan route marker is fixed in its sill. Only line the two
    # faces around the opening, never across the 300 x 300 cm aperture.
    for x,s in ((8700,-1),(8800,1)):
        def plate(m,p,q,y,Y1,z,Z1,c=0):
            a.panel(m,'x',*sorted((x+s*p,x+s*q)),y,Y1,z,Z1,c)
        plate('Steel',-1,5,-1500,-1200,-200,298)
        plate('Teal' if s<0 else 'Cobalt',5,10,-1499,-1210,-181,-61,12)
        plate('Ink',10,12,-1486,-1224,-163,-80,9)
        plate('Alu',5,12,-1490,-1210,-198,-187)
        plate('LampAmber',12,14,-1450,-1250,-197,-190)
        for y in range(-1465,-1209,28):
            plate('Light',5,12,y-5,y+5,-30,218,4)
        plate('Steel',5,14,-1572,-1501,-498,-149,6)
        plate('LampAmber',14,16,-1532,-1522,-451,-201,4)
    # Bore side. Close the untreated wall up to the existing Z1 observation panels.
    a.panel('Graphite','x',8799,8803,-3199,-1500,-499,299)
    for i in range(3):
        y=-2910+i*542
        a.panel('Steel','x',8803,8808,y-263,y+263,-479,280,26)
        a.panel('Form','x',8808,8810,y-244,y+244,-448,246,20)
        a.panel('Cobalt','x',8810,8813,y-226,y+226,-265,-212,7)
        a.panel('Struct','x',8810,8821,y-202,y+202,-137,183,21)
        for z in range(-113,158,29):
            a.panel('Light','x',8821,8826,y-174,y+174,z,z+6,3)
        a.panel('Lamp','x',8810,8814,y-237,y-230,-401,201)
    # The next wall is seen straight through the slot. Its cobalt destination
    # band continues into the two paths to the ring and central observation cut.
    for y0,y1 in ((-2099,-701),(801,2099)):
        y=(y0+y1)/2
        a.panel('Graphite','x',9297,9301,y0,y1,-499,299)
        for mid in (y-458,y,y+458):
            a.panel('Steel','x',9293,9297,mid-223,mid+223,-479,272,26)
            a.panel('Form','x',9290,9293,mid-201,mid+201,-428,205,21)
            a.panel('Cobalt','x',9286,9290,mid-218,mid+218,-384,-266,11)
            a.panel('Ink','x',9284,9286,mid-158,mid+158,-367,-284,8)
            a.panel('Graphite','x',9286,9290,mid-162,mid+162,-216,139,17)
            for z in range(-181,122,32):
                a.panel('Steel','x',9280,9286,mid-149,mid+149,z,z+13,4)
            for k in (-1,1):
                a.panel('Lamp','x',9281,9286,mid+k*184-4,mid+k*184+4,-359,-291,3)
    a.panel('Steel','x',9296,9301,-700,800,100,301)
    for y in (-2880,-2010,-1310,-540,450,1250,2050,2880):
        a.box('Steel',8828,9294,y-28,y+28,295,301,6)
        a.box('Lamp',8924,9205,y-7,y+7,293,295,4)
    # A short drain directly below the mouth.
    grate(a,8833,8879,-1630,-1205,-498.8)
    # Intake banks at the two changes of direction below the gallery ramps.
    # Stop short of the paired LongCore plenums at x=9600.
    for s,w in ((-1,-3200),(1,3300)):
        def intake(m,p,q,x,X1,z,Z1,c=0):
            a.panel(m,'y',*sorted((w-s*p,w-s*q)),x,X1,z,Z1,c)
        intake('Graphite',-1,4,8801,9599,-498,299)
        for x in (9018,9400):
            intake('Steel',4,10,x-184,x+184,-476,281,19)
            intake('Form',10,13,x-170,x+170,-455,252,17)
            intake('Cobalt',13,16,x-163,x+163,-265,-212,7)
            intake('Ink',16,18,x-113,x+113,-259,-217,7)
            intake('Steel',13,19,x-142,x+142,-168,181,23)
            intake('Ink',19,21,x-129,x+129,-156,169,16)
            for z in range(-133,150,28):
                intake('Light',21,30,x-116,x+116,z,z+6,3)
            for dx in (-96,0,96):
                intake('Steel',13,16,x+dx-36,x+dx+36,-409,-298,10)
                intake('LampAmber',16,18,x+dx-23,x+dx+23,-329,-323,2)
        for x in (8846,9209,9575):
            intake('Steel',10,20,x-14,x+14,-464,282,8)
            intake('Lamp',20,22,x-4,x+4,-259,139,3)

def Rim(a):
    # Existing LongCore fitted deck is continuous beneath these inlaid drains.
    for y in (-2752,2690):
        grate(a,9310,13690,y,y+56,-498.78,True)
    grate(a,13840,13892,-2590,2590,-498.78)
    for y,Y1 in ((-2600,-2140),(-2060,-760),(-675,772),(838,2080),(2150,2570)):
        grate(a,9146,9184,y,Y1,-498.78)
    for x in (9460,10300,11140,11980,12820,13540):
        for y in (-2680,2774):
            a.box('Steel',x-58,x+58,y-9,y+9,-498.78,-497.87,6)
            for dx in (-34,0,34):
                a.box('Amber',x+dx-9,x+dx+9,y-6,y+6,-497.82,-497.32,2)
    for y in (-2260,-1630,-1000,-370,260,890,1520,2150):
        a.box('Steel',13902,13914,y-109,y+109,-498.78,-497.8,4)
        a.box('LampAmber',13905,13911,y-61,y+61,-497.74,-497.35,2)

def shape(name):
    a=A(name,centres[name])
    globals()[name](a)
    return a
