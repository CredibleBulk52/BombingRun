"""Offline verification and cylindrical terrain profile. No Unreal or graphics dependencies."""
import math as m
import sys
import zlib
import struct
from pathlib import Path
from basin import (build,mesh,normals,BANDS,N,ground,ASSETS,ROCKS,PLANT,VENTS,LEVEL,
                   SKY,CLOUD,package,tags,clamp)

def check_kit(rows,limits):
    for role,x,y,yaw,s,embed in ROCKS+PLANT:
        z=ground(rows,x,y)-embed
        w,h,height=[int(v)*s/100 for v in tags(ASSETS[role])['ApproxSize'].split('x')]
        sn,cs=abs(m.sin(m.radians(yaw))),abs(m.cos(m.radians(yaw)))
        assert (abs(y)-(w*sn+h*cs)/2>limits[2] or
                abs(x)-(w*cs+h*sn)/2>limits[0 if x>0 else 1])
        if role in ('column','shelf'):
            continue
        for eye in (-80,0,80):
            # Terrain only. A ray to the upper third of each kit envelope.
            for step in range(10,100):
                t=step/100
                try:
                    h0=ground(rows,eye+(x-eye)*t,y*t)
                except ValueError:  # central reserve
                    continue
                assert h0 < 1.7+(z+height*.67-1.7)*t,role

def verify(rows):
    for path in [*ASSETS.values(),SKY+'SM_OrbitalSky',SKY+'T_InductionSky',CLOUD,
                 '/Game/SciFi_Cliff/Materials/Props/MI_rock_02']:
        assert package(path).is_file(),path
    for role in ASSETS:
        assert 'ApproxSize' in tags(ASSETS[role])
    count=0
    for name in BANDS:
        vs,ts=mesh(rows,name)
        for a,b,c in ts:
            p,q,r=vs[a],vs[b],vs[c]
            assert (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])<0
            # The vertex triplet lies wholly outside one common rectangle edge.
            assert any(all(v[j]*sgn>lim for v in (p,q,r))
                       for j,lim in [(0,175),(1,80)] for sgn in (-1,1))
        assert max(m.hypot(*p) for p in vs)<1490
        count+=len(ts)
    assert count==49152
    assert all(n[2]>0 for row in normals(rows) for n in row)
    assert all(abs(ground(rows,x,y)-LEVEL)<.01 for _,x,y,_,_,_ in PLANT)
    for x,y in VENTS:
        assert m.isfinite(ground(rows,x,y))
    check_kit(rows,(175,175,80))
    for limits in [(202,175,80),(175,205,80),(205,205,95)]:
        other=build(limits)
        assert other[10:]==rows[10:]
        check_kit(other,limits)
    # Sample the full height field from the centre. +/-X are team approaches.
    sky=[max(m.degrees(m.atan2(row[i][2]-1.7,m.hypot(*row[i][:2]))) for row in rows) for i in range(N)]
    for a in [0,90,180,270]:
        peak=max(sky[(a*N//360+i)%N] for i in range(-21,22))
        print('Yaw %d +/- 15 deg, max elevation %.1f deg'%(a,peak))
        if a in (0,180):
            assert peak<6
    print('Highest skyline %.1f deg, yaw %.1f deg'%(max(sky),sky.index(max(sky))*360/N))
    print('Verified %d triangles, package references and three reserve variants.'%count)

def chunk(k,b):
    return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))

def panorama(rows,out):
    # Eye 1.7 m. Two half-turns, first Red to Blue via -Y, then Blue to Red
    # via +Y. Rasterize the projected mesh with linear angular interpolation.
    w,h=2048,432
    scale=w/m.pi
    def tint(a,b,t):
        return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
    buf=[bytearray(bytes(tint((91,127,158),(218,224,224),clamp(y/342)**.77))*w)
         for y in range(h)]
    buf+= [bytearray(bytes((23,35,44))*w) for _ in range(6)] + [b.copy() for b in buf]
    sun=(-.333,-.832,.443)
    ns=normals(rows)
    for key in reversed(BANDS):
        vs,ts=mesh(rows,key)
        lo,hi=BANDS[key]
        diffuse=[clamp(sum(a*b for a,b in zip(n,sun))) for row in ns[lo:hi+1] for n in row]
        sy=[336-scale*m.atan2(z-1.7,m.hypot(x,y)) for x,y,z in vs]
        for ia,ib,ic in reversed(ts):
            p,q,r=vs[ia],vs[ib],vs[ic]
            a,b,c=(q[k]-p[k] for k in range(3))
            d,e,f=(r[k]-p[k] for k in range(3))
            normal=(c*e-b*f,a*f-c*d,b*d-a*e)
            length=m.hypot(*normal)
            light=clamp(sum(i*j for i,j in zip(normal,sun))/length)
            dist=sum(m.hypot(*v[:2]) for v in (p,q,r))/3
            haze=clamp(1-m.exp(-max(0,dist-120)/820))
            def vertex_color(k):
                lum=.21*light+.79*diffuse[k]
                albedo=tint((24,34,45),(126,123,112),lum**.8)
                return tint(albedo,(194,211,223),haze)
            i=ia%N
            if (i-1)%N in (ib%N,ic%N):
                i=(i-1)%N
            offset=0 if i>=N//2 else h+6
            x0=(i%(N//2))*8
            # Triangle with two endpoints on one spoke and one on its neighbor.
            left=[k for k in (ia,ib,ic) if k%N==i]
            right=[k for k in (ia,ib,ic) if k%N!=i]
            l1,l2,r1,r2=left[0],left[-1],right[0],right[-1]
            if max(sy[ia],sy[ib],sy[ic])<0 or min(sy[ia],sy[ib],sy[ic])>=h:
                continue
            colors={k:vertex_color(k) for k in (ia,ib,ic)}
            for xx in range(8):
                t=(xx+.5)/8
                ya,yb=round(sy[l1]*(1-t)+sy[r1]*t),round(sy[l2]*(1-t)+sy[r2]*t)
                if ya==yb:
                    continue
                ca,cb=tint(colors[l1],colors[r1],t),tint(colors[l2],colors[r2],t)
                k=(x0+xx)*3
                for y in range(max(0,min(ya,yb)),min(h,max(ya,yb))):
                    buf[y+offset][k:k+3]=bytes(tint(ca,cb,(y+.5-ya)/(yb-ya)))
    data=b''.join(b'\x00'+line for line in buf)
    out.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,len(buf),8,2,0,0,0))+
                    chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))

if __name__=='__main__':
    rows=build()
    verify(rows)
    if len(sys.argv)>1:
        output=Path(sys.argv[1])
        if output.suffix.lower()!='.png':
            raise ValueError('Expected a .png output')
        panorama(rows,output)
