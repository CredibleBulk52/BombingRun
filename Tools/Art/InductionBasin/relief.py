"""Fit High LOD scans at the break of slope. Keep UV seams and 4K atlas coordinates."""
from pathlib import Path
import json, numpy as np, math,runpy
here=Path(__file__).parent
scratch=here.parents[2]/'Saved/VolcanicPlayback'
data=json.loads((scratch/'cliffs.json').read_text())
s=runpy.run_path(str(here/'strata.py'))
# x,y, downslope normal azimuth, scale, compress uphill
mounts=[
 [('bank',-15,-99,74,2.65,.69),('bank',10,-109,113,2.55,.67),('bank',-41,-117,60,2.3,.73),
  ('side',66,-79,154,2.4,.71),('side',64,91,197,2.85,.69),
  ('side',104,-68,-149,2.0,.74),('side',111,69,158,1.9,.68),
  ('back',154,-9,183,2.95,.85),('back',157,32,173,2.65,.75)],
 [('bank',-36,-86,97,1.95,.83),('bank',2,-83,65,1.6,.81),('bank',52,-99,103,2.25,.65),
  ('bank',-13,-110,76,2.2,.84),('bank',-60,-125,89,2.4,.71),
  ('side',80,-65,122,1.75,.73),('side',82,67,-107,2.1,.68),
  ('side',76,-85,165,2.65,.77),('side',84,96,147,2.3,.8),
  ('back',159,-31,178,2.6,.82),('back',152,12,190,2.55,.8)]]
def fit(index):
    scans=[np.asarray(v) for k,v in data.items() if k.startswith(('qkofQ','qjycI')[index])]
    raw=np.concatenate(scans).reshape(-1,5)
    pt,inds=np.unique(np.round(raw,5),axis=0,return_inverse=True)
    tr=inds.reshape(-1,3)
    # Detect outer, open edges geometrically, ignoring UV splits.
    _,ids=np.unique(pt[:,:3],axis=0,return_inverse=True)
    ids=ids.flatten()
    edges=ids[tr[:,[0,1,1,2,2,0]].reshape(-1,2)]
    pairs,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    boundary=np.isin(ids,pairs[n==1].flatten())
    p=pt[:,:3]/100
    x,y,z=p.T
    u=x-(x.max()+x.min())*.5
    v=.84*z-.54*y-(1.1 if index else 1.6)
    relief=.84*y+.54*z-(.8 if index else 1.14)
    out=[];faces=[]
    for j in ((0,3,4,7),(0,1,2,5,6,9))[index]:
        k,xc,yc,angle,scale,climb=mounts[index][j]
        theta=math.radians(angle)
        dx,dy=math.cos(theta),math.sin(theta)
        X=xc+(u*dy-v*climb*dx)*scale
        Y=yc-(u*dx+v*climb*dy)*scale
        # Match the carved grade. Submerge the perimeter lips into the parent bank.
        Z=np.array([s[k](float(i),float(j)) for i,j in zip(X,Y)])
        Z+=np.where(boundary,-1.75,(relief+.28)*scale)
        assert ((abs(Y)>55.16)|(X>146.21)).all()
        faces.append(tr+len(out)*len(x))
        out.append(np.c_[X,Y,Z,pt[:,3:]])
    np.savez(scratch/f'quarry{index}.npz',pts=np.concatenate(out),tri=np.concatenate(faces))
    print(index,len(x),boundary.mean(),len(faces)*len(tr))
if __name__=='__main__':
    fit(0)
    fit(1)
