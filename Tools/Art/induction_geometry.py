"""Profile extrusion shared by the Induction level art builders."""
import math
from collections import defaultdict

import unreal as ue


class ProfileAssembly:
    def __init__(self, name, origin):
        self.name, self.origin = name, origin
        self.parts = defaultdict(lambda: [[], [], [], []])

    def face(self, material, points, normal, triangles):
        verts, norms, uvs, tris = self.parts[material]
        start = len(verts)
        for p in points:
            verts.append(ue.Vector(*(p[i]-self.origin[i] for i in range(3))))
            norms.append(normal)
            u, v = (p[1],p[2]) if abs(normal.x) > .7 else ((p[0],p[2]) if abs(normal.y) > .7 else (p[0],p[1]))
            uvs.append(ue.Vector2D(u / 200., v / 200.))
        for a,b,c in triangles:
            tris.append(ue.IntVector(start+a,start+c,start+b))

    def prism(self, material, axis, lo, hi, polygon):
        def point(depth, p):
            return (depth,*p) if axis=='x' else ((p[0],depth,p[1]) if axis=='y' else (*p,depth))
        # Order the profile as seen from the high cap. Clip ears for re-entrant
        # corners; a fan can draw overlapping triangles across the same face.
        def turn(a,b,c):
            return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        area=sum(turn((0,0),p,polygon[(i+1)%len(polygon)]) for i,p in enumerate(polygon))
        assert abs(area)>1e-6 and hi>lo,(self.name,polygon,lo,hi)
        if area<0:
            polygon=list(reversed(polygon))
        remaining=list(range(len(polygon)))
        triangles=[]
        while len(remaining)>3:
            for i,b in enumerate(remaining):
                a,c=remaining[i-1],remaining[(i+1)%len(remaining)]
                corners=[polygon[j] for j in (a,b,c)]
                if turn(*corners)<=1e-7:
                    continue
                if any(all(turn(corners[k],corners[(k+1)%3],polygon[j])>=-1e-7
                           for k in range(3)) for j in remaining if j not in (a,b,c)):
                    continue
                triangles.append((a,b,c))
                remaining.pop(i)
                break
            else:
                raise ValueError((self.name,'invalid polygon',polygon))
        assert turn(*(polygon[j] for j in remaining))>1e-7,(self.name,polygon)
        triangles.append(tuple(remaining))
        bottom, top = [[point(depth,p) for p in polygon] for depth in (lo,hi)]
        normal=ue.Vector(*point(1,(0,0)))
        if axis=='y':
            triangles=[(c,b,a) for a,b,c in triangles]
        self.face(material,top,normal,triangles)
        # Unreal's Python unary minus mutates the vector already used by the top.
        opposite=ue.Vector(-normal.x,-normal.y,-normal.z)
        self.face(material,bottom,opposite,[(c,b,a) for a,b,c in triangles])
        for i in range(len(polygon)):
            j=(i+1)%len(polygon)
            side=[bottom[i],bottom[j],top[j],top[i]]
            if axis=='y':
                side.reverse()
            a,b,c=[ue.Vector(*p) for p in side[:3]]
            self.face(material,side,(b-a).cross(c-a).normal(),[(0,1,2),(0,2,3)])

    def panel(self, material, axis, lo, hi, u0, u1, v0, v1, cut=0):
        cut=min(cut,(u1-u0)*.45,(v1-v0)*.45)
        pts=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        if cut:
            pts=[(u0+cut,v0),(u1-cut,v0),(u1,v0+cut),(u1,v1-cut),
                 (u1-cut,v1),(u0+cut,v1),(u0,v1-cut),(u0,v0+cut)]
        self.prism(material,axis,lo,hi,pts)

    def sector(self, material, axis, lo, hi, u, v, inner, outer, deg0, deg1):
        count=max(1,math.ceil((deg1-deg0)/8))
        for i in range(count):
            angles=[math.radians(deg0+(deg1-deg0)*k/count) for k in (i,i+1)]
            self.prism(material,axis,lo,hi,[(u+r*math.cos(a),v+r*math.sin(a))
                for r,a in ((inner,angles[0]),(outer,angles[0]),(outer,angles[1]),(inner,angles[1]))])
