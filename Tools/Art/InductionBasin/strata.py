"""Fitted volcanic shoulders, metres. No Unreal dependency."""
from math import sin,cos,exp,sqrt,floor,hypot,atan2,pi
import runpy
from pathlib import Path
lib=runpy.run_path(str(Path(__file__).with_name('basin.py')))
noise=lib['noise']
s=lib['smooth']
def g(d):
    return exp(-d*d)
def fold(x,y):
    return (noise(x/26,y/22)*4.5+noise(x/9,y/6)*2.6+noise(x/3.6,y/2.9)*1.2+
            noise(x/1.7,y/1.4)*.45+1.25*sin(y*.33-x*.16))
def bench(z,x,y):
    w=.16*x+.065*y+noise(x*.09,y*.09)*1.6
    a=(z+w)/4.4
    return z+.68*4.4*(floor(a)+s((a%1-.25)*2)-a)
def side(x,y):
    t=abs(y)
    u=x+3*noise(x/12,t/18)
    v=t+5*noise(x/17,y/16)
    body=s((u-49)/98)
    ripple=fold(x,y)
    # A cut face drops to the exterior service slot. Level the top
    # against the drum piers, then fold the long outer slope into the dikes.
    ramp=s((v-57)/58)
    toe=-17+body*31
    crest=12+31*body+11*sin(.043*x+y*.015)+ripple*1.4
    z=toe*(1.-ramp)+crest*ramp+ripple
    z-=8*g((x-94-.14*(t-61))/10)
    z=bench(z,x,y)
    z=min(z,15.7+(t-55)*1.25)
    z=-32+(z+32)*s((x-40)/32)*s((t-55.15)/1.9)*s((179-t)/68)*s((196-x)/34)
    return z
def back(x,y):
    front=10+4*sin(y*.107)+fold(x,y)
    v=x+6*noise(x*.034,y*.065)
    top=67+13*sin(y*.045)+10*cos(y*.098)+fold(x,y)*1.9
    z=front+(top-front)*s((v-146)/64)
    return -37+(bench(z,x,y)+37)*s((x-146.17)/2.4)*s((284-x)/81)*s((143-abs(y))/50)
def bank(x,y):
    # Asymmetric spurs across the outer basin, steep coves on the arena side.
    t=-y
    a=x+4*noise(x*.083,y*.048)
    b=t+5*noise(x*.042,y*.097)
    far=s((b-98-11*sin(a*.08))/37)
    z=-23+far*(37+7*sin(x*.13))+fold(x,y)*1.25
    z+=14*g((a-18+.58*(b-88))/10)*g((b-98)/33)
    z+=13*g((a+39-.43*(b-78))/12)*g((b-87)/29)
    z+=10*g((a+3+.52*(b-75))/6)*g((b-82)/13)
    z-=10*g((a+21+.48*(b-81))/10)
    z=min(z, -15.7+max(t-74,0)*.61)
    return -34+(bench(z,x,y)+34)*s((t-54)/12)*s((181-t)/39)*s((88-abs(x))/20)
def grid(key):
    if key=='West': return (40,196,-179,-55.15,126,100,side)
    if key=='East': return (40,196,55.15,179,126,100,side)
    if key=='Spine':return (146.17,284,-143,143,94,188,back)
    if key=='Gorge':return (-88,88,-181,-54,158,114,bank)
    raise ValueError(key)
def field(key):
    x0,x1,y0,y1,n,m,z=grid(key)
    verts=[]
    tris=[]
    for j in range(m+1):
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            y=y0+(y1-y0)*j/m
            if 0<i<n and 0<j<m:
                x+=.24*sin(127.7*i+31.51*j)
                y+=.22*cos(181.12*j+31.94*i)
            verts.append((x,y,z(x,y)))
            if i and j:
                a=len(verts)-1
                b=a-n-2
                if abs(verts[a][2]-verts[b][2])<abs(verts[a-1][2]-verts[b+1][2]):
                    tris.extend(((b,a,a-n-1),(b,a-1,a)))
                else:tris.extend(((b,a-1,b+1),(a-1,a,b+1)))
    return verts,tris
