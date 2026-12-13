"""Longitudinal extension. Dimensions in the original Blue world frame, in cm."""
from pathlib import Path
import ast, runpy, math
from types import SimpleNamespace

art=Path(__file__).resolve().parents[1]
core=runpy.run_path(str(art/'InductionCore/core.py'))
A,tube,collar,ring,beam,ins,X,Y,Z=[core[k] for k in 'A tube collar ring beam ins X Y Z'.split()]

# Only pure assembly functions are extracted. Importing the roof script would
# execute the original level pass and reinstate the superseded geometry.
def function(file,name,ns,changes=()):
    source=(art/file).read_text(encoding='utf-8-sig')
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name)
    code=ast.get_source_segment(source,node)
    for old,new in changes:
        assert old in code,(name,old)
        code=code.replace(old,new)
    env=ns.copy()
    exec(compile(code,file,'exec'),env)
    return env[name]

def decks():
    # Preserve both ramps, their landings and their foot at the crawl gallery.
    # Move only rear coordinates. The approach-side fascia at 11700 stays put.
    a=A('Decks',(10550,0,0))
    changes=[(str(x),str(x+2000)) for x in (11900,12300,11943,12220,11912,11899,12287,12040,11701,11706,11712,11890)]
    changes += [('(11460,10930','(13500,12940,12280,11890,11460'),
                ('11252,14040','11252,12040,12840,13440,14040'),
                ('(11700,14300,-2600','(13700,14300,-2600'),
                ('(9300,11700,2600','(9300,13700,2600'),
                ('(11700,-1)','(13700,-1)'),('(11700,1)','(13700,1)'),
                ('11700,13900,-60','13700,13900,-60'),('11700,13900,y','13700,13900,y'),
                ('range(11700,13899','range(13700,13899'),('9320,11660','9320,13660')]
    function('InductionCore/core.py','runs',core,changes)(a)
    return a

def paving():
    k=SimpleNamespace(**runpy.run_path(str(art/'induction_kit.py')))
    path='roof_pass.py'
    src=(art/path).read_text()
    env={'K':k,'ue':k.ue,'ROOF':2000.,'DECK':2002.,'MONITOR':(12250,14050,-1150,1150)}
    exec(src[src.index('W = 30.0'):src.index('def roof_materials')],env)
    # Re-tile the complete east portion at the kit's original module size.
    cells={(i,j) for i,j in function(path,'roof_cells',env)() if i<103}
    cells.update((i,j) for i in range(103,146) for j in range(-55,55)
                 if not (122<=i<141 and -12<=j<12))
    return function(path,'deck',env,[('P.bake(a)','return a')])(cells)

# Original supporting blocks remain in place through each joint. Adjacent
# volumes meet at opposite faces. Each added solid has its own simple box.
shell=[
 ('Foundation',12600,14600,-5500,5500,-1400,-1300),
 ('Concrete',12600,14600,-5500,-3200,-1300,2000),
 ('Concrete',12300,14300,3300,5500,-1300,2000),
 ('Tread',12300,14300,-3200,-2600,-600,-500),
 ('Tread',11700,13700,2600,3300,-600,-500),
 ('Tread',12300,14300,-3200,-2900,300,400),
 ('Tread',11900,13900,2900,3300,300,400),
 ('Tread',12300,14300,-3200,-1000,1900,2000),
 ('Tread',10400,12400,-1000,3300,1900,2000)]
def structure():
    a=A('Structure',(12000,0,0))
    for m,*b in shell:a.box(m,*b)
    return a

def transfer():
    """Insulated transfer line connects the observation wall to the crown."""
    a=A('Transfer',(10600,0,1200))
    a.box('Graphite',9600,11600,-3198,3298,1876,1900)
    for side in (-1,1):
        wall=-3200 if side<0 else 3300
        def panel(m,lo,hi,x,X1,z,Z1,c=0):
            a.panel(m,'y',*sorted((wall-side*hi,wall-side*lo)),x,X1,z,Z1,c)
        panel('Graphite',-1,6,9600,11600,-1210,1874)
        panel('Cobalt',6,10,9620,11595,1128,1275,24)
        # Two banks of deeply recessed fins with a load-bearing centre pier.
        for mid in (10112,11092):
            panel('Steel',6,15,mid-370,mid+370,471,1085,46)
            panel('Form',15,18,mid-340,mid+340,511,1043,34)
            panel('Ink',18,21,mid-301,mid+301,577,978,23)
            for z in range(600,954,48):
                panel('Light',21,32,mid-285,mid+285,z,z+9,4)
            for x in (mid-184,mid+184):
                panel('Steel',32,39,x-9,x+9,579,974)
            panel('Alu',11,17,mid-342,mid+342,1163,1171)
            for x in (mid-245,mid+245):
                panel('Steel',6,42,x-112,x+112,-971,270,32)
                panel('Trim',42,46,x-94,x+94,-727,223)
                panel('Hot',46,48,x-65,x+65,-433,-425)
        for x in (9700,10600,11504):
            a.prism('Cast','x',x-62,x+62,[(wall-side*j,h) for j,h in
                [(-1,407),(19,407),(19,1160),(270,1610),(455,1786),(455,1876),(-1,1876)]])
            panel('Steel',19,27,x-44,x+44,433,1165,13)
            panel('Lamp',27,30,x-5,x+5,505,982)
            a.box('Steel',x-60,x+60,*sorted((side*841,wall-side*333)),1727,1878)
            a.box('Ink',x-42,x+42,*sorted((side*1020,side*2710)),1714,1727)
            for h in (1320,2260):
                a.box('Lamp',x-15,x+15,side*h-171,side*h+171,1709,1714)
        for r in (570,694):
            y=side*r
            tube(a,'Struct',(9590,y,1688),(11590,y,1688),52,24)
            for x in (9750,10220,10600,11010,11400):collar(a,(x,y,1688),X,52)
        for y in (side*248,side*380):
            tube(a,'CopperDark',(9588,y,1774),(11583,y,1774),28,20)
            for x in (9700,10600,11504):
                ins(a,'Porcelain',(x,y,1798),Z,79,4,9,33,27,12)
        for x in (9700,10600,11504):
            a.box('Steel',x-54,x+54,*sorted((side*515,side*922)),1619,1642,10)
            a.box('Steel',x-46,x+46,*sorted((side*790,side*856)),1641,1866,7)
            a.box('Copper',x-15,x+15,*sorted((side*540,side*879)),1613,1619)
        a.box('Cast',11571,11598,*sorted((side*170,side*462)),1720,1877,12)
    return a

def basin():
    # Keep the six pairs of feed sleeves at the west wall. Their circular
    # risers stay under the crawl deck when the hot end moves 20 m east.
    a=A('Basin',(10550,0,-1120))
    function('InductionCore/collector.py','bore',core,[
        ('(8870,v*side,z),(9170,v*side,z)','(6800,v*side,z),(7100,v*side,z)'),
        ('(9134,v*side,z)','(7050,v*side,z)')])(a)
    return a

def heat():
    # Extend the same irregular fluid surface with the original wave phase.
    a=A('Bed',(9800,0,-1120))
    def bed(i,j):
        return (10800+i*50,-3200+j*50,-1281+7*math.sin(i*.57+j*.17)+4*math.cos(j*.92-i*.39))
    for i in range(-40,0):
        for j in range(130):core['quad'](a,'Melt',[bed(i,j),bed(i+1,j),bed(i+1,j+1),bed(i,j+1)],Z)
    # Removable heat exchangers. Nothing solid projects above the kill plane.
    for x in (9530,9960,10390,10820):
        tube(a,'Element',(x,-2580,-1170),(x,2580,-1170),103,32)
        for y in range(-2460,2550,200):
            ring(a,'Oxide',(x,y,-1170),Y,-35,35,99,136,n=32)
            ring(a,'CopperDark',(x,y,-1170),Y,-8,8,136,146,n=32)
    for side in (-1,1):
        for j in range(7):
            y=side*(870+j*288)
            a.box('Steel',9320,11320,y-12,y+12,-1081,-1027,6)
            a.box('Light',9320,11320,y-18,y+18,-1033,-1024,6)
            if j==6:continue
            for x in range(9360,11320,50):
                a.box('Oxide',x-4,x+4,*sorted((y+side*13,y+side*275)),-1060,-1036)
        for x in (9420,10070,10720):
            a.box('Steel',x-21,x+21,*sorted((side*856,side*2611)),-1118,-1016,7)
    return a
