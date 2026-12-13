"""Blue gate, relay bridge and launch table for the Induction experiment."""
import math
from pathlib import Path
import runpy

import unreal as ue

kit = runpy.run_path(str(Path(__file__).with_name('induction_chamber.py')),
                     init_globals={'MAP_GUARD': globals().get('MAP_GUARD', True)})
Assembly = kit['Assembly']
actors, assets, levels = (kit[k] for k in ('actors','assets','levels'))
palette = kit['palette']
base = kit['ROOT']
for name in ('Cobalt','Ink','Brass','Bone','Lamp','Heat'):
    palette[name]=ue.load_asset(base+'/Materials/MI_'+name)
for name,source in [('Stone','Concrete'),('Steel','Trim'),('Rib','Cladding'),('Plate','Tread')]:
    palette[name]=ue.load_asset(kit['foundry']+source)
palette['Lens']=ue.load_asset('/Game/BombingRun/Materials/Art/MI_emissive_Blue')


def tower(y, top, name):
    a=Assembly(name,(3400,y,1900))
    has_tunnel = name == 'WestRelayPier'
    # A battered concrete pier and protected observation box between its two fins.
    a.panel('Rib','x',2785,4002,y-515,y+515,1046 if has_tunnel else 5,top-310,55)
    a.panel('Ink','x',2750,2810,y-355,y+355,960 if has_tunnel else 570,top-430,48)
    for sign in (-1,1):
        y0,y1=sorted((y+sign*372,y+sign*577))
        # Keep the legs at the threshold. The ramp turns through the side of this pier at its landing.
        foot = [(2620,0),(3830,0)]
        if has_tunnel:
            a.prism('Stone','y',y0,y1,[(2620,0),(2840,0),(2890,740),(2670,740)])
            a.prism('Stone','y',y0,y1,[(2670,740),(2890,740),(3090,1040),(2691,1040)])
            foot = [(2691,1040),(3830,1040)]
        a.prism('Stone','y',y0,y1,foot+[(3910,top-80),(3640,top+525),
                                       (3345,top+400),(3060,top-150),(2800,top-1010)])
        a.prism('Steel','y',y0+30,y1-30,[(2610,0),(2810,0),(2880,740),(2780,690)])
        # Follow each change in the cast batter. The enamel face has an 8 cm reveal.
        profile=[(0,2620),(740,2670),(1040,2691),(top-1010,2800)] if has_tunnel else [(0,2620),(top-1010,2800)]
        def face_x(z):
            for (za,xa),(zb,xb) in zip(profile,profile[1:]):
                if z<=zb:
                    return xa+(xb-xa)*(z-za)/(zb-za)
        stations=[705]+[z for z,_ in profile if 705<z<top-1190]+[top-1190]
        front=[(face_x(z)-8,z) for z in stations]
        rear=[(face_x(z)+4,z) for z in reversed(stations)]
        a.prism('Cobalt','y',y0+32,y1-32,front+rear)
        # Head and sill register the actual instrument gallery.
        a.panel('Steel','x',2782,3890,y0-14,y1+14,top-1020,top-965,19)
        a.prism('Ink','y',y0+32,y1-32,[(3370,top+310),(3535,top+460),(3700,top+470),(3630,top+900)])
    a.panel('Steel','x',2710,3710,y-470,y+470,top-760,top-620,48)
    a.panel('Ink','x',2790,3650,y-342,y+342,top-620,top-260,38)
    a.panel('Lamp','x',2776,2790,y-295,y+295,top-479,top-444,12)
    for offset in (-230,-75,80,235):
        a.panel('Steel','x',2756,2890,y+offset-12,y+offset+12,top-610,top-325,6)
    a.panel('Stone','x',2745,3670,y-412,y+412,top-316,top-218,23)
    for z in ((954,1480) if has_tunnel else (330,850,1480)):
        a.panel('Steel','x',2712,2800,y-354,y+354,z,z+40,12)
    if has_tunnel:
        # Follow the actual 4-in-7 rise so the two edge lines describe the playable slope.
        for edge in (-2925,-2375):
            a.prism('Cobalt','y',edge-9,edge+9,[(2900,1),(3600,401),(3600,403),(2900,3)])
            for x in (2914,3089,3264,3439):
                z=(x-2900)*4/7+4
                a.prism('Lamp','y',edge-8,edge+8,[(x,z),(x+28,z+16),(x+28,z+17),(x,z+1)])
        # The landing turns toward positive Y. Place the indicator on its solid end wall.
        a.panel('Ink','x',3886,3899,-2850,-2445,525,680,18)
        a.panel('Cobalt','x',3882,3887,-2835,-2460,538,667,12)
        for tail in (-2770,-2630):
            for direction in (-1,1):
                a.prism('Lamp','x',3879,3883,[(tail,603+direction*40),(tail+35,603+direction*40),
                                             (tail+88,603),(tail+53,603)])
    return a


def standard(a, x, y, width, bottom, top):
    # A faceted hanging standard. Its centre crease and swallowtail cast real shadows.
    yz=[(-.5,.04),(-.24,0),(0,.07),(.24,0),(.5,.04)]
    for i in range(4):
        p,q=yz[i:i+2]
        a.prism('Cobalt','x',x-7+(i%2)*3,x+8,[(y+p[0]*width,bottom+p[1]*width),
            (y+q[0]*width,bottom+q[1]*width),(y+q[0]*width,top),(y+p[0]*width,top)])
    a.panel('Steel','x',x-15,x+48,y-width*.57,y+width*.57,top,top+32,6)
    # Split-wing insignia; the centre points down toward the runner.
    z=bottom+(top-bottom)*.59
    for sign in (-1,1):
        a.prism('Bone','x',x-13,x-8,[(y+sign*u*width,z+v*width) for u,v in
            ((.038,-.24),(.14,-.046),(.37,.15),(.12,.075),(.038,-.026))])
    a.prism('Bone','x',x-15,x-8,[(y,z+.02*width),(y+.071*width,z+.11*width),
                                      (y,z+.24*width),(y-.071*width,z+.11*width)])


def west_entry():
    a=Assembly('TowerEntryVault',(1800,-2700,450))
    center=-2700

    def cast(mat,x0,x1,side,profile):
        a.prism(mat,'x',x0,x1,[(center+side*r,z) for r,z in profile])

    # Two unequal abutments occupy the original walls. Their inner faces follow the tunnel.
    for side,width in ((-1,400),(1,600)):
        cast('Ink',1306,2899,side,[(300,0),(width-6,0),(width-6,858),(300,858)])
        # Projecting shoes, clipped shoulders and deep joints model the load path of the vault.
        for x0,x1 in ((1280,1510),(1810,1960),(2320,2470),(2720,2880)):
            cast('Stone',x0,x1,side,[(295,0),(width+12,0),(width+12,112),
                (width-18,470),(width-68,590),(312,590),(295,270)])
            cast('Steel',x0+12,x1-12,side,[(299,24),(width+14,24),(width+14,92),(299,92)])
        for x0,x1 in ((1290,1530),(1810,1960),(2320,2470),(2720,2890)):
            cast('Stone',x0-5,x1+5,side,[(297,365),(342,420),(width-4,595),
                (width-4,720),(235,720),(235,610)])
        # Dark inclined haunches join the piers along the length of each wall.
        cast('Steel',1300,2900,side,[(300,490),(327,520),(260,670),(247,649)])
    a.prism('Ink','y',-3000,-2400,[(1300,650),(2899,650),(2899,858),(1300,858)])
    # Shallow ribs give a runner successive frames through which to see the ramp.
    for x0,x1 in ((1290,1510),(1810,1960),(2320,2470),(2720,2890)):
        a.prism('Steel','x',x0+5,x1-5,[(center-250,606),(center+250,606),
            (center+285,653),(center-285,653)])
    # Retain both walkable roof footprints. The cantilever thins at its free end.
    a.prism('Stone','z',854,900,[(1300,-3100),(2900,-3100),(2900,-2100),(1300,-2100)])
    # 1 cm inside the relay deck's sides and 1 cm past its end: in the blue fidelity map the deck's last 5 m sits exactly
    # in this cantilever, and their shared faces flickered along the deck's edge band (2026-12-13, Claude)
    a.prism('Stone','y',-2899,-2101,[(800,867),(855,835),(1230,801),(1301,800),
                                     (1301,900),(800,900)])
    for y0,y1 in ((-2885,-2810),(-2235,-2150)):
        a.prism('Steel','y',y0,y1,[(840,856),(1300,694),(1300,802),(910,852)])
    # A folded collar projects from the threshold. Its two ends bear directly on the shoes.
    for side,width in ((-1,400),(1,600)):
        cast('Stone',1170,1350,side,[(300,460),(330,425),(width,555),(width,720),
                                      (245,774),(201,714)])
        cast('Steel',1152,1170,side,[(301,478),(328,465),(272,679),(208,720),(199,708)])
    a.prism('Stone','x',1164,1354,[(center-247,702),(center+247,702),
                                   (center+270,765),(center-270,765)])
    a.prism('Steel','x',1147,1170,[(center-208,702),(center+208,702),
                                   (center+221,722),(center-221,722)])
    return a


def rebake_vault():
    """Rebuild SM_TowerEntryVault from west_entry() into the existing asset: placed actors, their transforms, material
    overrides and collision are left alone, and the slot materials come from the asset. Returns (tris before, after)."""
    sm=ue.load_asset(base+'/Meshes/SM_TowerEntryVault')
    assert sm
    slots={str(s.material_slot_name):s.material_interface for s in sm.get_editor_property('static_materials')}
    a=west_entry()
    assert list(a.parts)==list(slots), (list(a.parts),list(slots))
    mesh=ue.DynamicMesh()
    for index,(verts,norms,uvs,tris) in enumerate(a.parts.values()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts,normals=norms,uv0=uvs,triangles=tris),index)
    before=sm.get_num_triangles(0)
    opts=ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,
                                                 replace_materials=True,new_materials=[slots[k] for k in a.parts])
    _,outcome=ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,opts,ue.GeometryScriptMeshWriteLOD(),False)
    assert outcome==ue.GeometryScriptOutcomePins.SUCCESS, str(outcome)
    sm.set_editor_property('static_materials',[ue.StaticMaterial(material_interface=slots[k],material_slot_name=k) for k in a.parts])
    assert assets.save_loaded_asset(sm)
    return before,sm.get_num_triangles(0)


def bridge():
    a=Assembly('RelayBridge',(3400,0,2700))
    for x in (2995,3755):
        # Two deep haunches resolve into a thin suspended middle span.
        for side in (-1,1):
            def girder(mat,lo,hi,profile):
                a.prism(mat,'x',lo,hi,[(side*y,z) for y,z in profile])
            stations=((0,2590),(760,2590),(1510,2530),(2180,2400),(2260,2415))
            for (y0,z0),(y1,z1) in zip(stations,stations[1:]):
                girder('Ink',x-20,x+120,[(y0,z0),(y1,z1),(y1,2780),(y0,2780)])
                girder('Steel',x-46,x+145,[(y0,z0-20),(y1,z1-20),(y1,z1+32),(y0,z0+32)])
            # A separate diagonal compression strut leaves a triangular opening above the bearing.
            girder('Steel',x-76,x+155,[(1150,2550),(1360,2530),(2180,2120),(2180,1990)])
            girder('Rib',x-60,x+176,[(2080,2010),(2250,1950),(2250,2510),(2150,2460)])
        a.panel('Steel','x',x-38,x+155,-2260,2260,2740,2802,12)
    for y in (-1840,-995,0,994,1840):
        a.panel('Steel','y',y-56,y+56,2925,3840,2485,2660,31)
        a.panel('Lamp','z',2478,2486,3010,3270,y-24,y+24,9)
    # Rear strip anchors the span. Low kerbs preserve the jump from the tower roof.
    for y in (-1450,-305,830):
        a.panel('Brass','x',2952,2962,y,y+194,2755,2772,4)
    standard(a,2930,-1035,420,1710,2570)
    return a


def gate():
    a=Assembly('GateB1',(4000,900,1010))
    # Back wall has three playable apertures. Clad the solid spandrel above them.
    a.panel('Rib','x',3986,4025,-2120,2110,1266,1995,20)
    a.panel('Steel','x',3890,4020,-2110,2100,1900,2000,25)
    for y in (-1720,-735,240):
        a.panel('Stone','x',3955,3986,y,y+875,1310,1810,42)
        a.panel('Ink','x',3937,3956,y+30,y+845,1380,1500,14)
    # Three nested octagonal frames. All clear the true mid-hall aperture.
    for x0,x1,outer,mat in ((3380,3540,148,'Stone'),(3690,3770,92,'Steel'),(3930,3995,60,'Cobalt')):
        a.prism(mat,'x',x0,x1,[(900-outer,418),(914-outer,404),(886,404),
                (900,418),(900,1203),(980,1260),(1820,1260),(1900,1203),
                (1900,418),(1914,404),(1886+outer,404),(1900+outer,418),
                (1900+outer,1320),(1820,1370),(980,1370),(900-outer,1320)])
    for y in (815,1980):
        a.panel('Ink','y',y-25,y+25,3370,3990,620,665,12)
    for x in (3420,3720,3950):
        a.panel('Lamp','z',1254,1261,x-23,x+23,1080,1710,12)
    a.panel('Ink','x',3360,3385,1050,1750,1370,1510,20)
    a.panel('Lens','x',3353,3362,1240,1558,1390,1410,4)
    # Mark the lower opening as a separate service route.
    a.panel('Stone','x',3930,4000,-364,364,728,845,28)
    for y in (-350,350):
        a.panel('Steel','x',3930,3998,y-28,y+28,14,740,8)
    # The lower cut-through sits inside the thick end wall. Its splayed jambs meet a broad lintel.
    for side in (-1,1):
        a.prism('Stone','x',3940,4003,[(side*y,z) for y,z in
                ((308,0),(492,0),(485,640),(421,807),(308,727))])
        a.prism('Steel','x',3856,3996,[(side*y,z) for y,z in
                ((303,696),(367,653),(555,846),(481,911),(297,785))])
    a.prism('Stone','x',3870,4001,[(-482,865),(-318,745),(318,745),(482,865),(415,935),(-415,935)])
    # Deep forked shoulders gather the mid-hall frames into the upper parapet.
    for side,edge in ((-1,900),(1,1900)):
        a.prism('Stone','y',min(edge,edge+side*168),max(edge,edge+side*168),
                [(3350,1280),(3505,1260),(3995,1530),(3995,1840),(3860,1795)])
    a.prism('Steel','x',3820,3995,[(690,1695),(890,1530),(1920,1530),
                                    (2100,1695),(2040,1775),(760,1775)])
    return a


def table():
    a=Assembly('LaunchTable',(0,0,125))
    for i in range(16):
        start=i*22.5
        a.sector('Steel','z',191,245,0,0,841,878,start+.3,start+22.2)
        a.sector('Plate','z',250.7,251.9,0,0,664,851,start+.3,start+22.2)
        a.sector('Bone','z',252,252.8,0,0,705,720,start+1,start+21)
        if i%4 in (0,3):
            a.sector('Lens','z',252,253,0,0,769,792,start+3,start+19)
        a.sector('Ink','z',8,190,0,0,861,874,start+.3,start+22.2)
    for i in range(4):
        a.sector('Brass','z',250.4,251.1,0,0,274,285,i*90+10,i*90+80)
    return a


def set_visible(a,visible):
    assert a.get_outer().get_outer().get_name() in ('Lvl_BRInduction','Lvl_BRInduction_Art')
    a.modify()
    a.set_actor_hidden_in_game(not visible)
    for c in a.get_components_by_class(ue.PrimitiveComponent):
        c.modify()
        c.set_visibility(visible)


def forecourt():
    a=Assembly('ApronAndServiceDeck',(1400,0,250))
    # The plate seams match the real inclined walk surface from X=1300 to 2300.
    def ramp(mat,x0,x1,y0,y1,lift):
        h=lambda x:.4*(x-1300)+lift
        a.prism(mat,'y',y0,y1,[(x0,h(x0)-2),(x1,h(x1)-2),(x1,h(x1)),(x0,h(x0))])
    for y0,y1 in ((309,383),(389,1040),(1046,1154),(1160,1810),(1817,1890)):
        for i in range(4):
            x=1304+i*248
            ramp('Plate' if y1-y0>200 else 'Steel',x,x+244,y0,y1,2)
    for y in (364,1820):
        ramp('Cobalt',1310,2290,y,y+28,3.2)
        for x in (1380,1840,2170):
            ramp('Bone',x,x+55,y+3,y+25,4.5)
    for i in range(5):
        x=2304+338*i
        a.panel('Plate','z',400.4,401.6,x,x+330,320,1882,12)
    for sy in (-1,1):
        y=1100+sy*635
        a.panel('Brass','z',402,402.8,2310,3970,y-7,y+7)
    # A deep continuous recess beneath the deck lip, tied back by three inclined corbels.
    a.panel('Rib','x',2288,2304,-2088,-319,8,892,18)
    a.prism('Steel','y',-2090,-315,[(2246,0),(2300,0),(2300,165),(2263,132)])
    a.prism('Stone','y',-2096,-307,[(2170,725),(2295,638),(2300,898),(2170,898)])
    a.prism('Steel','y',-2102,-299,[(2158,830),(2174,819),(2174,896),(2158,883)])
    for y0,y1 in ((-2098,-1965),(-1435,-1260),(-477,-305)):
        a.prism('Stone','y',y0,y1,[(2260,55),(2301,55),(2301,850),(2150,850),(2150,715)])
    for y0,y1 in ((-1950,-1450),(-1245,-492)):
        a.panel('Ink','x',2275,2288,y0,y1,188,632,45)
    # Surface paint establishes the neutral ball station and the two running lanes.
    for sy in (-1,1):
        for i in range(6):
            x=-1750+i*500
            a.panel('Bone','z',.6,1.2,x,x+330,sy*1150-6,sy*1150+6,3)
        for x in (930,1060,1190):
            a.prism('Bone','z',.6,1.25,[(x,sy*43),(x+48,sy*43),(x+120,sy*185),(x+69,sy*185)])
    for i in range(4):
        a.sector('Brass','z',.5,1.2,0,0,1035,1058,(i*90)+11,(i*90)+65)
    return a


def service_hardware():
    a=Assembly('GateHardware',(3000,0,1550))
    for y,cap in ((-2650,3650),(2700,3320)):
        # A load-bearing knee, expansion plates, and bolt pockets give the large fins scale.
        for offset in (-470,470):
            cy=y+offset
            a.panel('Ink','x',2552,2790,cy-115,cy+115,6,480,26)
            a.prism('Steel','y',cy-80,cy+80,[(2510,14),(2790,14),(2850,820),(2736,725)])
            for z in (190,600,1250,1850,2440):
                x=2635+z*.085
                a.panel('Steel','x',x-47,x,cy-79,cy+79,z,z+56,8)
                a.panel('Brass','x',x-50,x-47,cy-44,cy-26,z+16,z+34,3)
        for offset in (-245,0,245):
            a.panel('Ink','x',2702,2770,y+offset-94,y+offset+94,cap-740,cap-649,15)
            a.panel('Heat','x',2695,2703,y+offset-70,y+offset+70,cap-710,cap-685,5)
        # These ribs sit above the playable tunnel on the west side.
        for z in ((1040,1304) if y < 0 else (356,620)):
            a.panel('Rib','x',2633,2760,y-330,y+330,z,z+150,22)
    for i in range(7):
        y=-2020+i*615
        # Utility boxes and bridge crossbeam end plates.
        a.panel('Rib','x',2933,3035,y,y+227,2550,2675,19)
        a.panel('Brass','x',2927,2935,y+26,y+54,2590,2634,4)
    for y in (750,1990):
        a.panel('Steel','x',3350,3530,y-50,y+50,415,740,15)
        for z in (500,580,660):
            a.panel('Brass','x',3344,3355,y-28,y+28,z,z+15,3)
    return a


def exterior_details():
    for make in (forecourt,service_hardware,west_entry):
        make().bake()
    labels={a.get_actor_label():a for a in actors.get_all_level_actors()}
    for name in ('Block_63','Block_67','Block_207','Block_212','Blue_Route_TowerDoor'):
        set_visible(labels[name],False)
    for label,y,z,mesh,s in [('WestReceiver',-2650,3420,'04',1.46),('EastReceiver',2700,3100,'01',1.38)]:
        mast=ue.load_asset('/Game/SciFi_Cliff/Meshes/Antenna/SM_antenna_'+mesh)
        a=actors.spawn_actor_from_object(mast,ue.Vector(3480,y,z))
        a.set_actor_label('Induction_'+label);a.set_actor_scale3d(ue.Vector(s,s,s))
        a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_profile_name('NoCollision')
        a.set_folder_path('Induction/Exterior')
    # Outcrops beyond the yard establish a blasted escarpment behind the facility.
    for i,(x,y,z,s,tilt,yaw) in enumerate([
        (11200,-13700,-1540,4.7,-16,67),(14100,-15350,-750,6.1,14,-52),
        (16000,-13100,-1000,5.1,-22,-24),(18250,-14800,-1150,6.8,12,33),
        (19000,13400,-1100,6,17,73),(15300,13700,-2450,5.5,-14,28),
        (18200,15750,-1150,7.4,-12,-35),(21800,11200,-1900,5,-19,20)]):
        mesh=ue.load_asset('/Game/SciFi_Cliff/Meshes/Rocks/SM_rock_0'+str(1+i%2))
        a=actors.spawn_actor_from_object(mesh,ue.Vector(x,y,z),ue.Rotator(tilt,0,yaw))
        a.set_actor_label('Induction_Escarpment_%02d'%i);a.set_actor_scale3d(ue.Vector(s*1.65,s*1.15,s))
        a.set_folder_path('Induction/Exterior');a.set_actor_enable_collision(False)
        a.static_mesh_component.set_collision_profile_name('NoCollision')
    for label,loc,rgb,power,reach in [
        ('ForecourtSky',(-1500,-350,2250),(.72,.83,1),1.8,8200),
        ('CrosscourtFill',(900,2850,2210),(.71,.84,1),1.55,5100),
        ('UpperHall',(4470,1395,920),(1,.70,.42),2.25,1350),
        ('EastTowerKey',(2120,2360,2500),(.91,.81,.66),1.9,2400)]:
        kit['lamp'](label,loc,rgb,power,reach)
    sun=labels['Sun'].light_component
    sun.modify();sun.set_light_color(ue.LinearColor(1,.94,.88,1));sun.set_intensity(4.25)
    sky=labels['SkyLight'].light_component
    sky.modify();sky.set_mobility(ue.ComponentMobility.MOVABLE);sky.set_intensity(1.15);sky.recapture_sky()
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith('Induction_') and a.get_actor_label() not in labels:
            a.set_folder_path('Induction/Exterior')
    assert levels.save_current_level()

def build():
    world=kit['world']
    assert {l.get_outer().get_name() for l in ue.EditorLevelUtils.get_levels(world)}=={'Lvl_BRInduction','Lvl_BRInduction_Art'}
    labels={o.get_actor_label():o for o in actors.get_all_level_actors()}
    assert 'Induction_RelayBridge' not in labels
    # Preserve collision of the old kit in the private streaming level.
    for label,o in labels.items():
        if label.startswith('ART_Front_B_') and 'Sky_' not in label:
            set_visible(o,False)
        if label in ('Blue_Banner_Front','Blue_Route_MidDoor'):
            set_visible(o,False)
    for n,y,h in [('WestRelayPier',-2650,3650),('EastRelayPier',2700,3320)]:
        tower(y,h,n).bake()
    banners=Assembly('B1Standards',(2610,0,1500))
    for y in (-2650,2700):
        standard(banners,2600,y,604,950,2620)
    banners.bake()
    for fn in (bridge,gate,table):
        fn().bake()
    for label,words,loc,size in [('BridgeDesignation','B1   /   INDUCTION',(2940,854,2703),115),
        ('UpperGateMark','GATE   01',(3350,1400,1490),85),
        ('PierNumber','B1',(2580,-2650,2460),210)]:
        kit['sign'](label,words,loc,size,(220,221,202))
    # Blue-painted threshold flanked by amber worklights.
    for label,loc,rgb,power,radius in [
        ('UpperEntry',(3630,1410,1020),(1,.67,.34),2.9,1750),
        ('LowerEntry',(4090,0,518),(.67,.83,1),1.6,1150),
        ('PierWash',(2300,-2830,960),(1,.70,.43),1.9,2350),
        ('PierWashEast',(2410,2490,890),(1,.72,.49),1.65,2300)]:
        kit['lamp'](label,loc,rgb,power,radius)
    sun=labels['Sun'];sun.modify()
    sun.set_actor_rotation(ue.Rotator(0,-32,28),False)
    fog=labels['HeightFog'].component
    fog.modify()
    fog.set_editor_property('fog_inscattering_luminance',ue.LinearColor(.16,.25,.36,1))
    fog.set_editor_property('fog_density',.018)
    for name,material in [('CentrePlatform','Plate'),('Block_15','Stone'),('Blue_WalkwayRamp_B','Plate')]:
        c=labels[name].static_mesh_component
        c.modify();c.set_material(0,palette[material])
    for label in ('Lvl_BRInduction_Art','Lvl_BRInduction'):
        assert levels.set_current_level_by_name(label) and levels.save_current_level()


if __name__=='__main__':
    build()
    exterior_details()
