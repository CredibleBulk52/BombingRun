"""Build contact-fit variants entirely offline. Does not import Unreal or start an editor.
Read only the pure geometry definitions from the authored passes. In particular,
court_pass and roof_pass have level/material side effects if run as modules.
"""
import ast
from collections import defaultdict
import math
from pathlib import Path
from types import SimpleNamespace

ART=Path(__file__).resolve().parents[1]
CX='LowerFoyer/coolant_exchange.py'
HX='LowerFoyer/recovery.py'
TRIM_DROP=3.5
PIPE_RETREAT=105
SIGN_Y=591.5

class Vec(tuple):
    def __new__(cls,*v):
        return tuple.__new__(cls,v)
    x=property(lambda s:s[0])
    y=property(lambda s:s[1])
    z=property(lambda s:s[2])
    def __sub__(self,b):
        return Vec(*(v-w for v,w in zip(self,b)))
    def length(self):
        return math.hypot(*self)
    def normal(self):
        return Vec(*(v/self.length() for v in self))
    def dot(self,b):
        return sum(v*w for v,w in zip(self,b))
    def cross(self,b):
        return Vec(self.y*b.z-self.z*b.y,self.z*b.x-self.x*b.z,self.x*b.y-self.y*b.x)

def definitions(path,names,env,edit=None):
    source=(ART/path).read_text(encoding='utf-8-sig')
    names=set(names.split())
    for node in ast.parse(source).body:
        if not isinstance(node,(ast.FunctionDef,ast.ClassDef)) or node.name not in names:
            continue
        code='\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])
        if edit:
            code=edit(node.name,code)
        exec(compile(code,path,'exec'),env)
        names.remove(node.name)
    if names:
        raise ValueError((path,names))

def splice(s,a,b,insert):
    if s.count(a)!=1 or s.count(b)!=1:
        raise ValueError('Geometry source changed. Reconcile '+a)
    return s[:s.index(a)]+insert+s[s.index(b):]

def change(s,pairs):
    for old,new in pairs:
        if s.count(old)!=1:
            raise ValueError('Review upstream change at '+old)
        s=s.replace(old,new)
    return s

def fit(name,s):
    if name=='spine':
        # Replace the surface-mounted pipe with a shallow, fluted return cover.
        # Windows, manifold instruments, floor inlays and stair cut remain intact.
        s=splice(s,"            a.box('Form' if side", "    for _,_,y0,y1,_,_ in windows[122]", """
            def relief(mat,d0,d1,lo,hi,z0,z1):
                a.box(mat,*sorted((x+side*d0,x+side*d1)),lo,hi,z0,z1)
            skin='Form' if side==1 else 'Graphite'
            relief(skin,0,1,y0,y1,0,300)
            relief('Steel',.5,2.6,y0,y1,0,38)
            relief('Teal',.5,1.9,y0,y1,59,68)
            # Keep the deep ceiling reveal in plan, folding it tight to the slab.
            a.prism('Struct','y',y0,y1,[(x,295),(x+side*3,295),(x+side*62,298),
                                        (x+side*62,300),(x,300)])
            relief('Ink',.5,1.7,y0,y1,179,213)
            a.prism('Teal','y',y0+10,y1-10,[(x+side*d,z) for d,z in
                     [(1.4,185),(2.5,188),(3.1,194),(3.1,198),(2.5,204),(1.4,207)]])
            for end in (y0+10,y1-10):
                relief('Steel',1,3.5,end-10,end+10,159,235)
                relief('Light',3,4,end-4,end+4,170,221)
            for z in (182,210):
                pipe(a,'Copper',(x+side*2.65,y0+20,z),(x+side*2.65,y1-20,z),1.15,10)
            for y in range(y0+50,y1-22,290):
                relief('Alu',1.7,3.95,y-2,y+2,180,212)
            for y in (-2790,-2370,-1130,-504,465,956,2110,2400):
                if y0+25<y<y1-25:
                    relief('Steel',.5,3.3,y-13,y+13,0,295)
                    relief('Light',3,3.7,y-8,y+8,32,177)
                    relief('Lamp',3.6,4,y-3,y+3,60,159)
                    relief('Steel',1,93,y-13,y+13,296,300)
""")
        return change(s,[
            ("7793,7820","7797,7820"),("7791,7794","7796,7798"),
            ("x-6,x+6,ys-500","x-3,x+3,ys-500"),("x-5,x+5,ys+dy","x-2,x+2,ys+dy"),
            ("x-17,x+17,14,282","x-3.4,x+3.4,14,282"),("x-18,x+18,y-6","x-4,x+4,y-6"),
            ("sign*327+17,268,299","sign*327+17,296,299"),
            ("-3000,-2993","-3000,-2997"),("-2993,-2989","-2997,-2996")])
    if name=='recovery':
        # Bay front and sill only. Leave the two rotors, service inserts and
        # overhead collector untouched. Preserve the wall opening in Block_89.
        return change(s,[("587,852,73,378","598,852,73,378"),
            ("574,595,x-14,x+14,63,420","595.5,600,x-14,x+14,63,420"),
            ("572,603,5839","595,603,5839"),("570,574,5856","594,596,5856"),
            ("573,612,5840","595,612,5840"), ("570,577,5890","594,596,5890")])
    if name=='walls':
        # Keep the high cantilever. At body height the north wall and its
        # embedded lighting sit inside a six-centimetre finish allowance.
        return change(s,[
          ("lo,hi,594,600,0,887","lo,hi,598,600,0,887"),("594,600,0,64","598,600,0,64"),
          ("594,600,388,887","598,600,388,887"),
          ("(s*b,h) for b,h","(s*(max(b,596.5) if s>0 and h<=436 else b),h) for b,h"),
          ("s*571-4,s*571+4","*( (595.4,598) if s>0 else (-575,-567) )"),
          ("s*566-2,s*566+2","*( (594.4,596) if s>0 else (-568,-564) )"),
          ("y-13,y+13,5602","(595 if s>0 else y-13),y+13,5602")])
    if name=='channel':
        # Cut a continuous louvred chase into the hidden slab. Use the original
        # kit pipes behind the cover. No new collision or recoverable ledge.
        s=s[:s.index('    P.bake(a)')]+'    return a\n'
        s=change(s,[("W - 40.0, W + 1.0, BED - 30.0, -10.0)", """W - 88, W - 78, BED - 30.0, -10.0)
    for lo,hi in ((BED-30,-379),(-283,-10)):
        a.box('Graphite',X0,X1,W-78,W+1,lo,hi)
    for z in (-379,-289):
        a.box('Steel',X0,X1,W-78,W+3,z,z+6)
    for z in (-360,-335,-310):
        a.box('Steel',X0,X1,W-6,W+1.5,z,z+4)
    for x in range(-5280,5300,96):
        a.box('Trim',x-2,x+2,W-5,W+3,-373,-289)"""),
          ("W, W + 5.0, BED + 130.0, -40.0)","""W, W + 5.0, BED + 130.0, -379)
        a.box('Cast', x0 + .75, x1 - .75, W, W + 5.0, -283, -40.0)""")])
        return splice(s,"    # Heat main on brackets","    # Heat bed at the hazard","""    for x in range(-5100,5300,400):
        a.box('Steel',x-6,x+6,W-79,W-7,-369,-356)
""")
    return s

def coolant(patched=True):
    g=dict(math=math,defaultdict=defaultdict,ue=SimpleNamespace(Vector=Vec,Vector2D=Vec,IntVector=Vec),
           vertical=(0,0,1),normal=(0,-1,0),AX=dict(x=(1,0,0),y=(0,1,0),z=(0,0,1)))
    definitions('induction_geometry.py','ProfileAssembly',g)
    definitions('TransformerHall/transformer_hall.py','Asm',g)
    definitions('TransformerHall/fidelity.py','add sub mul dot cross norm basis tri quad lathe tube bolt_ring ring disk',g)
    g.update(fd=g,bolt=g['bolt_ring'],original_tri=g['tri'])
    definitions(CX,'project_cap pipe flange gauge',g)
    g.update(tri=g['project_cap'],windows={122:[(7390,7710,y-145,y+145,300,361)
            for y in (-2450,-1720,-900,0,800,1530,2220)]})
    definitions(CX,'spine walls',g,fit if patched else None)
    definitions(HX,'bend fan station wheel recovery',g,fit if patched else None)
    for label,fn,args,origin in [('CX_Spine','spine',(),(7550,0,160)),
                                 ('CX_Walls','walls',(True,),(6450,0,400)),
                                 ('CX_HX_Recovery','recovery',(),(6450,0,400))]:
        a=g['Asm'](label,origin)
        g[fn](a,*args)
        yield label,a

def kit():
    k=dict(math=math,defaultdict=defaultdict,ue=SimpleNamespace(Vector=Vec,Vector2D=Vec,IntVector=Vec))
    definitions('induction_kit.py','V ccw area hashf Asm',k)
    return k

def exchangers():
    g=dict(K=SimpleNamespace(**kit()),P=SimpleNamespace(bake=lambda a:a),math=math,
           MANIFOLDS=((-2700,-1500),(1500,2800)),ROOF=2000,DECK=2002)
    definitions('roof_pass.py','hcyl manifolds',g)
    return g['manifolds']()

def court(patched=True):
    k=kit()
    g=dict(K=SimpleNamespace(**k),Asm=k['Asm'],STONES=(0,1600,-1600,3300,-3300),CY=3500,BED=-600)
    def version(name,s):
        return fit(name,s) if patched else s[:s.index('    P.bake(a)')]+'    return a\n'
    definitions('court_pass.py','channel',g,version)
    for mir in (False,True):
        a=g['channel'](mir)
        yield 'Court_'+a.name,a

def builds(patched=True):
    yield from coolant(patched)
    yield from court(patched)

def bounds(a):
    points=[p for v,_,_,_ in a.parts.values() for p in v]
    return [round(fn(p[i] for p in points)+a.origin[i]) for fn in (min,max) for i in range(3)]
