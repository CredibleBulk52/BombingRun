"""Offline terrain source, metres, +X toward Blue. Standard library only."""
import math as m
from pathlib import Path
from functools import lru_cache
import re
import struct

ROOT = Path(__file__).resolve().parents[3]
CL = '/Game/SciFi_Cliff/Meshes/'
BC = '/Game/SF_Brutalist_city/Meshes/'
ASSETS = dict(column=CL+'Rocks/SM_rock_01', shelf=CL+'Rocks/SM_rock_02',
              separator=CL+'Circular_module/SM_circular_module_04',
              dogleg=CL+'Pipes/SM_pipe_10', mast=CL+'Antenna/SM_antenna_03',
              plant=BC+'Buildings/SM_building_07', stack=BC+'Circular_tower/SM_circular_tower_01')
CLOUD = '/Game/SF_Brutalist_city/Textures/T_sky/T_cloud_04'
SKY = '/Game/BombingRun/Induction/Sky/'
# The last row of each band belongs to both adjacent meshes.
BANDS = {'Apron':(0,10), 'Faults':(10,27), 'Divide':(27,48)}
N = 512
SITE = (-152,284)
LEVEL = 23
# role, centre (m), yaw, uniform scale, embed depth. Site equipment uses
# the flattened bench as datum. Rock toes use the local terrain instead.
ROCKS = [('column',-207,-131,35,2.9,19),('shelf',-190,-147,-17,2.45,14),
         ('shelf',-227,-115,82,2.15,15),('column',-44,-204,-65,1.9,17),
         ('shelf',-33,-196,12,2.25,13),('column',-209,151,82,2.75,22),
         ('shelf',-196,167,11,2.5,15)]
PLANT = [('plant',-141,279,0,1,5), ('stack',-174,294,0,.86,5),
         ('separator',-151,270,0,1.45,-22.45), ('separator',-139,270,0,1.45,-22.45),
         ('dogleg',-141,281,0,1.8,-22.45), ('mast',-126,290,0,1,-22.4)]
VENTS = [(-180,-254),(-160,-260),(89,-211),(-210,261)]
def clamp(x):
    return max(0.,min(1.,x))

def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)

@lru_cache(maxsize=32768)
def value(i,j):
    k = (i*0x1f123bb5 ^ j*0x5f356495 ^ 8237) & 0xffffffff
    k = ((k^(k>>16))*0x7feb352d) & 0xffffffff
    k = ((k^(k>>15))*0x846ca68b) & 0xffffffff
    return (k^(k>>16))/2147483648.-1.

def noise(x,y):
    i,j=m.floor(x),m.floor(y)
    a,b=smooth(x-i),smooth(y-j)
    return ((1-a)*value(i,j)+a*value(i+1,j))*(1-b)+((1-a)*value(i,j+1)+a*value(i+1,j+1))*b

def bell(x):
    return m.exp(-x*x)

def height(x,y):
    r=m.hypot(x,y)
    # Leave a low saddle behind each base, even from the far side of midfield.
    flank=smooth((abs(y)/r-.23)/.57)
    warp=noise(x/115,y/115)
    u=x+warp*24
    v=y+noise(x/93+39,y/93)*21
    folds=sum((1-abs(noise(u/s,v/s))-.56)*a for s,a in
              [(143,.89),(70,.54),(31,.32),(15,.17),(7,.09)])
    # A scarp, an intervening subsidence trench and a high watershed.
    shoulder=bell((r-336-57*warp)/101)
    middle=bell((r-586+88*warp)/138)
    horizon=bell((r-1040-115*warp)/207)
    h=-32+smooth((r-143)/120)*19
    h+=(.32+.68*flank)*(
        shoulder*(47+30*warp+29*folds)+middle*(88+51*warp+68*folds)+
        horizon*(182+87*warp+120*folds))
    # Asymmetric breached volcanic cone. The near wall failed toward the plant.
    dx,dy=(x+248)/1.12,y+869
    dist=m.hypot(dx,dy)
    az=m.atan2(dy,dx)
    rim=124+12*m.sin(3*az)+19*noise(x/62,y/62)
    gullies=noise(31*m.cos(az)+dist/220,31*m.sin(az))
    cone=clamp(1-max(0,dist-rim)/(422+52*warp))
    lip=smooth((dist-rim+78)/79)
    breach=smooth((m.sin(az)-.22)/.7)
    cleft=bell((dx-42+.09*dy)/53)
    mass=cone**1.53*(191+168*lip-112*breach+37*folds+22*gullies+26*m.cos(az*3)-116*cleft)
    h=h*(1-.74*cone)+mass
    # Harder lava courses visible on the inner terraces.
    if r<470:
        shelf=m.floor(h/8)*8+8*smooth((h%8-2)/4)
        h+=.56*(shelf-h)*smooth((470-r)/70)
    bench=max(abs(x-SITE[0])-43,abs(y-SITE[1])-34)
    return LEVEL+(h-LEVEL)*smooth(bench/40)

def vertex(i,j,limits):
    blue,red,side=limits
    a=m.tau*i/N
    c,s=m.cos(a),m.sin(a)
    # Circumscribed rounded rectangle plus construction setback. The slope
    # beyond 260 m is completely independent of the final building envelope.
    xlim=blue if c>=0 else red
    inside=1.01*((abs(c)/(xlim+10))**8+(abs(s)/(side+10))**8)**(-1/8)*2**.125
    if inside>=256:
        raise ValueError('Reserve reaches fixed terrain. Revisit the apron first.')
    if j<=10:
        r=inside+(260-inside)*j/10
    elif j<=27:
        r=260+420*(j-10)/17
    else:
        r=680+660*(j-27)/21
    x,y=r*c,r*s
    z=height(x,y)
    if j<5:
        z=-42+(z+42)*smooth(j/5)
    return (x,y,z)

def build(limits=(175,175,80)):
    if len(limits)!=3 or not all(m.isfinite(v) and v>0 for v in limits):
        raise ValueError('Expected positive Blue, Red and lateral distances in metres')
    return [[vertex(i,j,limits) for i in range(N)] for j in range(49)]

def mesh(rows,key):
    lo,hi=BANDS[key]
    vs=[v for row in rows[lo:hi+1] for v in row]
    tris=[]
    for j in range(hi-lo):
        for i in range(N):
            a,b=j*N+i,j*N+(i+1)%N
            # UE clockwise front face. Connect the gentler diagonal.
            if abs(vs[a][2]-vs[b+N][2]) < abs(vs[b][2]-vs[a+N][2]):
                tris.extend(((a,b,b+N),(a,b+N,a+N)))
            else:
                tris.extend(((a,b,a+N),(b,b+N,a+N)))
    return vs,tris

def normals(rows):
    # Use the same one-ring derivative across shared edges and UV wrap.
    def normal(j,i):
        a,b=rows[max(0,j-1)][i],rows[min(len(rows)-1,j+1)][i]
        c,d=rows[j][i-1],rows[j][(i+1)%N]
        p,q,r=(b[k]-a[k] for k in range(3))
        u,v,w=(d[k]-c[k] for k in range(3))
        n=(q*w-r*v,r*u-p*w,p*v-q*u)
        size=m.hypot(*n)
        return tuple(x/size for x in n)
    return [[normal(j,i) for i in range(N)] for j in range(len(rows))]

def ground(rows,x,y):
    # Barycentric sample of the exact triangles, including the 360-degree wrap.
    i=int((m.atan2(y,x)%m.tau)*N/m.tau)%N
    for j in range(len(rows)-1):
        a,b=rows[j][i],rows[j][(i+1)%N]
        c,d=rows[j+1][i],rows[j+1][(i+1)%N]
        faces=((a,b,d),(a,d,c)) if abs(a[2]-d[2])<abs(b[2]-c[2]) else ((a,b,c),(b,d,c))
        for p,q,t in faces:
            den=(q[1]-t[1])*(p[0]-t[0])+(t[0]-q[0])*(p[1]-t[1])
            u=((q[1]-t[1])*(x-t[0])+(t[0]-q[0])*(y-t[1]))/den
            v=((t[1]-p[1])*(x-t[0])+(p[0]-t[0])*(y-t[1]))/den
            if min(u,v,1-u-v)>=-1e-7:
                return u*p[2]+v*q[2]+(1-u-v)*t[2]
    raise ValueError(f'Anchor outside terrain at {(x,y)}')

def package(path):
    if not path.startswith('/Game/'):
        raise ValueError(path)
    return ROOT/'Content'/(path[6:]+'.uasset')

def tags(path):
    # Best-effort cooked-in registry hints. Never deserialize packages or infer
    # current streaming settings from the tags.
    with package(path).open('rb') as f:
        data=f.read(192*1024)
    result={}
    for name in ('Triangles','ApproxSize','LODs','Dimensions','Materials'):
        for found in re.finditer(rb'\x00'+name.encode()+rb'\x00(.{4})([0-9x]+)\x00',data,re.S):
            if struct.unpack('<I',found[1])[0]==len(found[2])+1:
                result[name]=found[2].decode()
    return result

if __name__=='__main__':
    rows=build()
    for k in BANDS:
        vs,ts=mesh(rows,k)
        print(k,len(ts),'triangles, peak',round(max(z for x,y,z in vs),1),'m')
    for path in [*ASSETS.values(),CLOUD,SKY+'SM_OrbitalSky',SKY+'T_InductionSky']:
        print(path,tags(path))
    for role,x,y,_,_,embed in ROCKS+PLANT:
        print(role,x,y,round(ground(rows,x,y)-embed,2))
