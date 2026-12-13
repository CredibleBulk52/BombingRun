"""Validate both geometry builds and lock the input revision. No connection to Unreal."""
from pathlib import Path
from hashlib import sha256
import json
import math
import re
import runpy

HERE=Path(__file__).resolve().parent
G=runpy.run_path(str(HERE/'geometry.py'))
ROOT=G['ART'].parents[1]
LOCK=HERE/'baseline.json'

def require(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def capture():
    dump=json.loads((ROOT/'Saved/collision_dump.json').read_text())
    out={}
    for r in dump:
        n=r['label']
        if r['lvl']!='Lvl_BRInduction_BlueFidelity' or not re.fullmatch(
            r'Block_(?:15|25|41|66|89|122|290|293|294|298)|CX_(?:Spine|Walls|HX_Recovery|HX_Socket)|'
            r'Court_(?:Channel_[NS]|HeatMain_[NS]_\d\d)|Roof_(?:DeckEdges|Exchangers|Switchgear)',n):
            continue
        require(n not in out,n)
        out[n]={k:r[k] for k in ('box','mesh','aco','vis','prof')}
    require(len(out)==41,len(out))
    files=[G['ART']/p for p in ('induction_geometry.py','induction_kit.py','roof_pass.py',
        'court_pass.py','TransformerHall/fidelity.py','TransformerHall/transformer_hall.py',G['CX'],G['HX'])]
    for path in sorted({r['mesh'] for r in out.values() if r['mesh'].startswith('/Game/')}):
        files.append(ROOT/'Content'/(path[6:]+'.uasset'))
    return dict(actors=out,sha={p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest() for p in files})

def points(a):
    for verts,_,_,_ in a.parts.values():
        for x,y,z in verts:
            yield x+a.origin[0],y+a.origin[1],z+a.origin[2]

def xray(a,y,z):
    # Moller-style barycentric test in the plane perpendicular to the ray.
    hits=[]
    for verts,_,_,tris in a.parts.values():
        for tri in tris:
            p,q,r=[verts[i] for i in tri]
            u,v=q-p,r-p
            d=u.y*v.z-u.z*v.y
            if abs(d)<1e-7:
                continue
            dy,dz=y-p.y-a.origin[1],z-p.z-a.origin[2]
            i,j=(dy*v.z-dz*v.y)/d,(u.y*dz-u.z*dy)/d
            if i>=0 and j>=0 and i+j<=1:
                hits.append(p.x+i*u.x+j*v.x+a.origin[0])
    return sorted(hits)

def check():
    lock=json.loads(LOCK.read_text())
    for p,h in lock['sha'].items():
        require(sha256((ROOT/p).read_bytes()).hexdigest()==h,'Reconcile changed file '+p)
    rows=lock['actors']
    shapes={}
    baseline_count=0
    final_count=0
    for (n,old),(key,new) in zip(G['builds'](False),G['builds']()):
        require(n==key and G['bounds'](old)==rows[n]['box'],n+' source bounds')
        asset=ROOT/'Content'/(rows[n]['mesh'][6:]+'.uasset')
        with asset.open('rb') as f:
            tags=f.read(192*1024)
        count=sum(len(t) for v,w,uv,t in old.parts.values())
        baseline_count+=count
        require(re.search(rb'\x00Triangles\x00.{4}'+str(count).encode()+rb'\x00',tags,re.S),n+' triangles')
        require(set(new.parts)==set(old.parts),n+' slots')
        # Preserve component material overrides by the original slot index.
        new.parts={k:new.parts[k] for k in old.parts}
        for v,w,uv,tris in new.parts.values():
            require(len(v)==len(w)==len(uv) and all(math.isfinite(c) for vs in (v,w,uv) for p in vs for c in p),n+' buffers')
            require(all(0<=min(t)<=max(t)<len(v) for t in tris),n+' indices')
            require(all((v[j]-v[i]).cross(v[k]-v[i]).length()>1e-6 for i,j,k in tris),n+' collapsed face')
            final_count+=len(tris)
        print(n,count,'->',sum(len(t) for v,w,uv,t in new.parts.values()))
        shapes[n]=new
    require(len(shapes)==5,'Missing assembly')
    print('Combined visual triangles:',baseline_count,'->',final_count)
    # The two channel skins must still be exact half-turn copies.
    for k,part in shapes['Court_Channel_N'].parts.items():
        v=part[0]
        other=shapes['Court_Channel_S'].parts[k][0]
        require(len(v)==len(other) and all((-p.x,-p.y,p.z)==q for p,q in zip(v,other)),'Channel symmetry '+k)
    for x,y,z in points(shapes['CX_Spine']):
        require(not (7304<x<7796 and -2996<y<2500 and 4<z<295),'Spine intrusion')
    for n in ('CX_Walls','CX_HX_Recovery'):
        for x,y,z in points(shapes[n]):
            require(not (5635<x<7160 and 500<y<594 and 0<z<320),n+' bay intrusion')
    for side,sign in [('N',1),('S',-1)]:
        for i in range(11):
            x,y,z,X,Y,Z=rows[f'Court_HeatMain_{side}_{i:02d}']['box']
            y,Y=sorted([sign*y-G['PIPE_RETREAT'],sign*Y-G['PIPE_RETREAT']])
            require(3422<y<Y<3494 and -373<z<Z<-289,'Pipe outside chase')
        for x,y,z in points(shapes['Court_Channel_'+side]):
            if -385<=z<=-282 and 3505<sign*y<3601:
                raise RuntimeError('Old bracket still present')
    require(2002<rows['Roof_DeckEdges']['box'][5]-G['TRIM_DROP']<2004,'Deck trim')
    roof=G['exchangers']()
    require(G['bounds'](roof)==rows['Roof_Exchangers']['box'],'Manifold source moved')
    require(all(x>11900 and abs(y)>1000 for x,y,z in points(roof)),'Roof drop')
    # Check clear air under and above each vessel and two solid bands.
    for y in (-2100,2100):
        for z,solid in [(2027,True),(2081,False),(2201,True),(2308,False),(2353,True),(2397,False)]:
            require(bool(xray(roof,y+1.3,z))==solid,('roof',y,z))
    print('Geometry checks passed. UE collision cooking and traversal still require the lab.')
    return shapes,rows

if __name__=='__main__':
    check()
