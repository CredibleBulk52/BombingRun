"""Refine only the summit sector and the rim, preserving shared edge topology."""
import runpy, math, json
from math import hypot,sin,cos,atan2,exp
from pathlib import Path
here=Path(__file__).parent
b=runpy.run_path(str(here/'basin.py'))
s=b['smooth'];noise=b['noise']
def peak(x,y):
    a=x+242
    v=y+868
    r=hypot(a*.92,v)
    theta=atan2(v,a)
    q=r-137-12*sin(theta*3.)-8*noise(x*.033,y*.033)
    front=s(v/103)
    eroded=sin(29*theta+.009*r+2*noise(x/61,y/78))+sin(theta*13+.02*r)
    rib=(noise(a/14,v/19)*9+noise(x/6,y/7)*5+eroded*7+noise(x/3,y/3)*2)
    wall=378+41*sin(theta*3.+.24)+18*sin(theta*7)+23*noise(x/44,y/39)-123*front
    h=wall-1.04*max(q,0)-max(-q,0)*2.6
    h=max(230+15*noise(x/46,y/40)-64*front,h)
    z=b['height'](x,y)
    far=1-s((r-134)/153)
    z+=far*.68*(h-z)
    z+=(rib+13*exp(-(q/15)**2))*(1-s((r-164)/214))
    t=max(0.,min(1.,(y+880)/360))
    beds=[-96-t*77-11*sin((1-t)*14),-96+t*138-13*sin((1-t)*10),
          -326-t*72-14*sin((1-t)*17),-347+t*166-8*cos((1-t)*18)]
    d=min(abs(x-u) for u in beds)
    return z-11*exp(-(d/7)**2)*s((y+973)/140)*(1-s((y+680)/147))
def make():
    verts,tris=b['mesh'](b['build'](),'Divide')
    for step in range(3):
        mid={}
        def edge(i,j):
            key=(min(i,j),max(i,j))
            if key in mid:return mid[key]
            a,c=verts[i],verts[j]
            x,y=(a[0]+c[0])/2,(a[1]+c[1])/2
            if hypot(x+244,y+869)>[420,325,226][step] or hypot(x,y)<695:return None
            idx=len(verts)
            verts.append((x,y,0))
            mid[key]=idx
            return idx
        refined=[]
        for a,c,d in tris:
            abc=[a,c,d]
            ms=[edge(a,c),edge(c,d),edge(d,a)]
            k=3-ms.count(None)
            if k==0: refined.append((a,c,d));continue
            if k==3:
                l,m,n=ms
                refined.extend(((a,l,n),(l,c,m),(n,m,d),(l,m,n)))
                continue
            i=(next(i for i,m in enumerate(ms) if m is not None) if k==1 else (ms.index(None)+1)%3)
            a,c,d=(abc*2)[i:i+3]
            l,m,n=(ms*2)[i:i+3]
            refined.append((a,l,d))
            if k==1:refined.append((l,c,d))
            else:refined.extend(((l,c,m),(l,m,d)))
        tris=refined
    out=[]
    for x,y,z in verts:
        if hypot(x+244,y+869)<446:
            blend=s((hypot(x,y)-681)/34.)
            if not z:z=b['height'](x,y)
            z+=blend*(peak(x,y)-z)
        out.append((round(x,3),round(y,3),round(z,3)))
    return out,tris
if __name__=='__main__':
    v,t=make()
    print(len(v),len(t))
    with (here.parents[2]/'Saved/VolcanicPlayback/summit.json').open('w') as f:json.dump([v,t],f)
