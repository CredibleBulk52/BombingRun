"""Loaded by transfer.py. All pavement shares the existing flush Block_15 collision."""

def pair(r):
    return [r,K.mirror_rect(r)]

def channel(g,start,end,angle,x,y,half,team=False):
    """Recessed paired feed conductors under a flush bolted safety grid."""
    def band(mat,l,r,v,w,z,h):
        radial(g,mat,angle,l,r,(w-v)*.5,z,h,x,y,(v+w)*.5)
    band('Ink',start,end,-half,half,-11,-7)
    for s in (-1,1):
        def edge(mat,v,w,z,h):
            band(mat,start,end,*sorted((s*v,s*w)),z,h)
        edge('CopperDark',5,half-16,-8,-5)
        edge('Copper',10,half-22,-6,-3.5)
        edge('LampAmber',16,20,-4,-3)
        edge('SteelDark',half-16,half-5,-8,0)
        edge('Alu',half-5,half,-7,0)
    count=round((end-start)/125)
    for j in range(count):
        t=start+(end-start)*j/count
        step=(end-start)/count
        band('Structural',t,t+14,16-half,half-16,-6,0)
        for k in range(1,7):
            b=t+14+(step-14)*(k-1)/6
            band('SteelLight' if k in (1,6) else 'SteelDark',b,b+8,16-half,half-16,-2.9,0)
        for s in (-1,1):
            band('Team' if team else 'SafetyYellow',t+5,t+step-6,*sorted((s*(half-14),s*(half-7))),-.6,.43)
        if j%2==0:
            band('SteelLight',t+21,t+step-10,-10,10,-1,.48)
            band('Ink',t+36,t+step-26,-5,5,.2,.82)

def apron(g):
    # A continuous thrust bearing carries the copper ring. Four axial ports
    # are left open to the service channels at the square boundary.
    for k in range(64):
        t=k*5.625
        lo,hi=t-2.8125,t+2.8125
        for ri,ro,m in ((877,902,'Ink'),(902,926,'Alu'),(926,1038,'SteelDark'),
                        (1038,1054,'Copper'),(1054,1072,'Ink'),(1072,1100,'CastLight')):
            g.ring_seg(m,0,0,ri,ro,lo,hi,-7,0,.75)
        radial(g,'Structural' if k%4 else 'CopperDark',t,934,1030,34,-1,.7)
        if k%4:
            for j in range(4):
                radial(g,'Ink',t,949+j*20,958+j*20,25,.35,1.05)
        else:
            for j in (-1,1):
                radial(g,'SafetyYellow',t,944,1018,5,.42,1.15,shift=j*22)
        for r in (914,1086):
            x,y=xy(0,0,r,t)
            g.lathe('Ink',x,y,[(-.4,7),(.6,7)],8)
            g.lathe('Alu',x,y,[(.3,4),(1,4)],6)
        def sq(a):
            c,s=K.dirv(a)
            d=1200/max(abs(c),abs(s))
            return c*d,s*d
        poly=[K.chord_pt(0,0,1100,a,radians(2.8125)) for a in (lo,hi)]+[sq(hi)]
        if k%16==8: poly.append(sq(t))
        poly.append(sq(lo))
        g.slab('CourtC' if k%16 not in (0,1,15) else 'Graphite_Authored',poly,-7,0,.9,1.2)
    for t in (0,90,180,270):
        radial(g,'SteelLight',t,1106,1198,47,-1,.53)
        for j in range(-2,3):
            radial(g,'Ink',t,1114,1191,5,0,1,shift=j*17)

def field():
    remove(lambda n:n in ('Court_CourtField','Court_WellApron','Court_Mains_B','Court_Mains_R') or
           n.startswith(('TC_Guide','TC_Print')))
    assert A['Block_15'].get_actor_enable_collision() and not A['Block_15'].static_mesh_component.is_visible()
    g=K.Asm('GuidePavement',(0,0,0),team='auto')
    g.box('Ink',-4600,5300,-3500,3500,-16,-10)
    cuts=[(-1200,1200,-1200,1200)]
    for r in [(1200,3600,-81,81),(-71,71,1200,3490),(1476,1584,81,670),
              (1796,1904,-1086,-81),(1246,1354,-2500,-1086),(1354,1904,-1194,-1086),
              (3600,5600,-300,300),(-5500,5500,3340,3500)]:
        cuts.extend(pair(r))
    xs=[-4600,-4200,-3600,-3100,-2600,-2200,-1700,-1200,-800,-400,0,400,800,1200,1700,2200,2600,3100,3600,4200,4800,5300]
    ys=[-3340,-3060,-2600,-2140,-1640,-1200,-720,-300,300,720,1200,1640,2140,2600,3060,3340]
    for x0,x1 in zip(xs,xs[1:]):
        for y0,y1 in zip(ys,ys[1:]):
            for l,r,b,t in K.subtract_all([(x0,x1,y0,y1)],cuts):
                x,y=abs(l+r)/2,abs(b+t)/2
                gate=(l+r)*(t+b)>0 and 2200<x<3600 and 300<y<2000
                if gate: mat='TowerPlate' if x<2600 else 'SteelDark'
                elif y>3060 or x>3600: mat='Graphite_Authored'
                elif y<300 or x<400: mat='CourtC'
                else: mat='CourtB' if K.hashf(round(x),round(y))<.38 else 'CourtA'
                if min(r-l,t-b)<10: continue
                g.rect_slab(mat,l,r,b,t,-11,0,1.15,1.55)
                if min(r-l,t-b)<232 or x<400 or y<300: continue
                # Recessed lifting eyes on opposing corners of the cast tiles.
                for u0,v0 in ((l+26,b+25),(r-26,t-25)):
                    g.box('Structural',u0-13,u0+13,v0-6,v0+6,-1,.36)
                    g.box('Ink',u0-9,u0+9,v0-3,v0+3,.2,.71)
    apron(g)
    for s in (-1,1):
        xa,xb=(-4600,5300) if s==1 else (-5300,4600)
        for x in range(xa,xb,150):
            end=min(x+150,xb)
            for l,r,b,t in K.subtract_all([(x,end,3340,3490)],[(-71,71,3340,3490)]):
                g.rect_slab('SteelDark',*sorted((s*l,s*r)),*sorted((s*b,s*t)),-11,0,1,1)
        g.box('Alu',-4600,5300,*sorted((3490*s,3505*s)),-11,0)
    bake(g,False)
    for s,label in ((1,'B'),(-1,'R')):
        g=K.Asm('GuideGrid'+label,(0,0,0),s<0)
        channel(g,1200,3600,0,0,0,81,True)
        channel(g,1200,3490,90,0,0,71)
        channel(g,81,670,90,1530,0,54)
        channel(g,81,1086,-90,1850,0,54)
        channel(g,1140,2500,-90,1300,0,54)
        channel(g,1354,1904,0,0,-1140,54)
        g.box('SteelDark',1246,1354,-1140,-1086,-9,0)
        # Reinforced inspection pads follow the equipment, with flush chamfered edges.
        for x,y,angle,L,B in [(1850,-1120,-33,442,218),(1530,730,62,380,279)]:
            def pad(mat,l,b,cut,bottom,top):
                g.prism(mat,[local(x,y,angle,i,j) for i,j in ((-l+cut,-b),(l-cut,-b),(l,-b+cut),
                    (l,b-cut),(l-cut,b),(-l+cut,b),(-l,b-cut),(-l,-b+cut))],bottom,top)
            pad('Ink',L,B,66,-.6,1.48)
            pad('SteelLight',L-7,B-7,63,1.2,1.98)
            pad('Graphite_Authored',L-15,B-15,59,1.75,2.43)
            for i in (-1,1):
                for j in range(9):
                    radial(g,'SafetyYellow' if j in (0,8) else 'Alu',angle,-265+j*60,-223+j*60,4,2.2,2.93,x,y,i*(B-23))
                for j in (-1,1):
                    px,py=local(x,y,angle,i*(L-43),j*(B-55))
                    g.lathe('Ink',px,py,[(2,10),(3,10)],8)
                    g.lathe('Alu',px,py,[(2.8,6),(3.5,6)],6)
        for i in range(20):
            x=-2480+i*250
            if abs(x)<195:continue
            g.box('SafetyYellow',x-91,x+91,3353,3364,-.8,.65)
            for j in range(6):
                g.box('Ink',x-82+30*j,x-69+30*j,3382,3468,-.5,.55)
        for j in (-1,1):
            for i in range(3):
                x=2030+i*197
                g.prism('Team',[(x,j*269),(x+91,j*269),(x+226,j*111),(x+135,j*111)],-.5,.89)
            for i in range(3):
                x=-1990+165*i
                g.prism('Team',[(x,-2500+j*197),(x+63,-2500+j*197),(x+149,-2500+j*27),(x+86,-2500+j*27)],-.5,.92)
            for i in range(10):
                x=-2350+i*338
                g.box('Bone',x,x+221,-2500+j*396-5,-2500+j*396+5,-.5,.65)
        # Indexed approach lanes finish at the steel drain 25.19 m out.
        for y in (337,833,1367,1863):
            g.box('Team',2210,2512,y-16,y+16,-1,.84)
            for j in range(3):
                l=2157-j*48
                g.box('Team',l,l+37,y-16,y+16,-1,.7)
            g.box('Alu',2220,2502,y-2,y+2,.57,1.27)
        for j in (-1,1):
            for i in range(7):
                y=1100+j*(326+57*i)
                g.prism('Bone' if i in (0,6) else 'Team',
                        [(2280,y),(2400,y+25*j),(2400,y+51*j),(2280,y+26*j)],-.9,.74)
        g.box('Ink',2240,2470,895,1305,-1,.6)
        g.box('Team',2250,2460,905,1295,.3,1.1)
        for y in (940,1260):
            g.box('Bone',2277,2433,y-4,y+4,.9,1.59)
        # Drainage at the outside lane, with bare expansion covers across the joints.
        for x in range(-3010,3190,200):
            if x<71 and x+200>-71: continue
            g.box('Structural',x,x+194,3080,3147,-1,.54)
            for i in range(9):
                p=x+12+20*i
                g.box('Ink',p,p+10,3090,3137,.35,1.08)
            g.box('Alu',x+6,x+188,3151,3157,-1,.62)
        # Flanking service lines run from the outside inspection walk into the base.
        for x in (-1650,1650):
            for i in range(6):
                g.box('SafetyYellow',x-76,x+76,3190+i*19,3200+i*19,-1,.74)
        bake(g,False)
