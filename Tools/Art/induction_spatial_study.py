"""Build the court and rooftop experiment in the isolated SpatialStudy level pair."""
from pathlib import Path
import math
import runpy
import unreal as u

Geometry = runpy.run_path(str(Path(__file__).with_name('induction_geometry.py')))['ProfileAssembly']
MAP = 'Lvl_BRInduction_SpatialStudy'
ART = 'Lvl_BRInduction_SpatialArt'
ASSETS = '/Game/BombingRun/Induction/SpatialStudy'
D = 1300
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
editor = u.get_editor_subsystem(u.EditorActorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
db = u.get_editor_subsystem(u.EditorAssetSubsystem)
assert world.get_name()==MAP and levels.get_current_level().get_outer().get_name()==MAP
assert {l.get_outer().get_name() for l in u.EditorLevelUtils.get_levels(world)}=={MAP,ART}
original = list(editor.get_all_level_actors())
by_name = {a.get_actor_label():a for a in original}
root='/Game/BombingRun/Induction/'
materials = {name:u.load_asset(root+path) for name,path in {
    'Cast':'Surfaces/MI_FormConcrete','Body':'Surfaces/MI_GraphiteConcrete',
    'Ink':'Materials/MI_Ink','Lip':'Materials/MI_Bone','Copper':'Materials/MI_Brass',
    'Blue':'Materials/MI_Cobalt','Heat':'Materials/MI_Heat'}.items()}
assert all(materials.values())


def mesh_asset(name, parts, slots, refresh=False, directory=None):
    path=(directory or ASSETS)+'/SM_'+name
    if db.does_asset_exist(path) and not refresh:
        return u.load_asset(path)
    mesh=u.DynamicMesh()
    for slot,(vertices,normals,uv,triangles) in parts.items():
        mesh.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(
            vertices=vertices,normals=normals,uv0=uv,triangles=triangles),slot)
    if db.does_asset_exist(path):
        result=u.load_asset(path)
        opts=u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True,
            replace_materials=True,new_materials=[s.material_interface for s in slots],
            new_material_slot_names=[s.material_slot_name for s in slots])
        _,outcome=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,result,opts,u.GeometryScriptMeshWriteLOD())
        assert outcome==u.GeometryScriptOutcomePins.SUCCESS
    else:
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
        result,outcome=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
        assert result,str(outcome)
    result.set_editor_property('static_materials',slots)
    assert db.save_loaded_asset(result)
    return result


def spawn(name,mesh,location,folder,collision=False):
    label='Study_'+name
    if label in by_name:
        return by_name[label]
    actor=editor.spawn_actor_from_object(mesh,u.Vector(*location))
    actor.set_actor_label(label)
    actor.set_folder_path('Spatial Study/'+folder)
    actor.static_mesh_component.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
    actor.set_actor_enable_collision(collision)
    by_name[label]=actor
    return actor


def bake(a,folder,offset=0,refresh=False):
    slots=[u.StaticMaterial(material_interface=materials[n],material_slot_name=n) for n in a.parts]
    mesh=mesh_asset(a.name,dict(enumerate(a.parts.values())),slots,refresh)
    x,y,z=a.origin
    return spawn(a.name,mesh,(x+offset,y,z),folder)


def reshape_shared(actor):
    # Preserve the center's painted ring and the opposite half of the shared catwalk art.
    c=actor.static_mesh_component
    src=c.static_mesh
    slots=src.static_materials
    parts={}
    for sec in range(src.get_num_sections(0)):
        vs,ix,ns,uv,_=u.ProceduralMeshLibrary.get_section_from_static_mesh(src,0,sec)
        vertices=[];normals=[];uvs=[];tris=[]
        for j in range(0,len(ix),3):
            tri=[ix[j+k] for k in range(3)]
            pts=[vs[k]+actor.get_actor_location() for k in tri]
            apron=actor.get_actor_label()=='Induction_ApronAndServiceDeck'
            paint=apron and max(p.z for p in pts)<1.4 and max(p.x for p in pts)<1300
            left=not apron and max(p.x for p in pts)<=0
            base=len(vertices)
            for k,p in zip(tri,pts):
                delta=(0 if paint else D) if not left else (0 if abs(p.x)<.01 else -D)
                vertices.append(vs[k]+u.Vector(delta,0,0))
                normals.append(ns[k]);uvs.append(uv[k])
            tris.append(u.IntVector(base,base+1,base+2))
        parts[sec]=(vertices,normals,uvs,tris)
    # The apron originally retained an unused material slot; use the actual LOD section mapping.
    subsystem=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    parts={subsystem.get_lod_material_slot(src,0,i):b for i,b in parts.items()}
    c.modify()
    c.set_static_mesh(mesh_asset(actor.get_actor_label(),parts,slots))


def separate():
    fixed={'CentrePlatform','Ball','Induction_LaunchTable','Induction_OrbitalSky',
           'Induction_ForecourtSky','Induction_CrosscourtFill','Induction_LaunchFill',
           'Induction_DistrictTower','Induction_FlankHeatBasins'}
    stretch={'Block_5','Block_15','Block_115','Block_144','Blue_SideCatwalkRail','Red_SideCatwalkRail'}
    platforms={'Block_211':1,'Block_222':-1,'Blue_FloatingPlatformColumn':1,'Red_FloatingPlatformColumn':-1}
    for a in original:
        name=a.get_actor_label()
        if 'SpatialStudyPlaced' in [str(t) for t in a.tags] or name.startswith('Study_'):
            continue
        assert a.get_outer().get_outer().get_name() in (MAP,ART)
        a.modify()
        if name in ('Induction_ApronAndServiceDeck','Induction_FlankCatwalkEdges'):
            reshape_shared(a)
        elif name in stretch:
            s=a.get_actor_scale3d()
            a.set_actor_scale3d(u.Vector(s.x+2*D/100,s.y,s.z))
        elif name in ('Blue_SidePit','Red_SidePit','FallZone'):
            size=a.get_editor_property('size')
            a.set_editor_property('size',size+u.Vector(2*D,0,0))
        elif name not in fixed and 'Escarpment' not in name and 'Sky_' not in name:
            pos=a.get_actor_location()
            sign=platforms.get(name,1 if pos.x>0 else -1 if pos.x<0 else 0)
            if sign:
                a.set_actor_location(pos+u.Vector(D*sign,0,0),False,True)
        a.set_editor_property('tags',list(a.tags)+[u.Name('SpatialStudyPlaced')])


def solid(name,p,size,material,mesh='/Engine/BasicShapes/Cube',pitch=0):
    a=spawn(name,u.load_asset(mesh),p,'Court',True)
    a.set_actor_location(u.Vector(*p),False,True)
    a.set_actor_scale3d(u.Vector(*(v/100 for v in size)))
    a.set_actor_rotation(u.Rotator(pitch=pitch),False)
    a.static_mesh_component.set_material(0,materials[material])
    return a


def court(refresh=False):
    a=Geometry('CourtRelays',(0,0,0))
    for s in (-1,1):
        # Ground-to-gallery ramp with a level top exactly abutting the moved platform.
        run,rise,thick=1920,900,80
        angle=math.atan2(rise,run)
        length=math.hypot(run,rise)
        start,end=-1420,500
        x=(start+end)/2+math.sin(angle)*thick/2
        solid('RelayRamp'+str(s),(s*x,-s*2500,rise/2-math.cos(angle)*thick/2),
              (length,540,thick),'Body',pitch=s*math.degrees(angle))
        # A reverse player can run under the high half. Only the low half needs a cheek.
        for y in (-2776,-2224):
            a.prism('Lip','y',s*y-5,s*y+5,[(s*start,0),(s*end,900),(s*end,878),(s*(start+48),0)])
        # Asymmetric in a player's view, rotationally symmetric for the other team.
        solid('ValveChest'+str(s),(s*1510,s*660,248),(440,580,496),'Body')
        for h0,h1,r in [(10,66,26),(66,429,14),(429,497,20)]:
            a.panel('Cast' if h0==66 else 'Ink','z',h0,h1,s*1510-225,s*1510+225,
                    s*660-296,s*660+296,r)
        for y in (-1760,1760):
            # The footstones recover the old jump spacing across each widened side trench.
            solid('Stepping'+str(s)+'_'+str(y),(s*1600,4000 if y>0 else -4000,-650),
                  (500,500,1300),'Body','/Engine/BasicShapes/Cylinder')
        y=s*4700
        a.panel('Ink','y',y-9,y+9,0,D,400,434,4)
        a.panel('Lip','y',y-10,y+10,0,D,493,510,4)
        for x0 in (0,440,875):
            a.prism('Ink','y',y-8,y+8,[(x0+8,432),(x0+36,432),(x0+102,495),(x0+73,495)])
    bake(a,'Court',refresh=refresh)


def circular_body(a,x,y,profile,steps):
    for (z0,r0,_),(z1,r1,mat) in zip(profile,profile[1:]):
        for i in range(steps):
            a0,a1=[2*math.pi*j/steps for j in (i,i+1)]
            pts=[(x+r*math.cos(t),y+r*math.sin(t),z) for r,z,t in
                 ((r0,z0,a0),(r0,z0,a1),(r1,z1,a1),(r1,z1,a0))]
            p,q,r=[u.Vector(*v) for v in pts[:3]]
            a.face(mat,pts,(q-p).cross(r-p).normal(),[(0,1,2),(0,2,3)])


def roof(refresh=False):
    z=2000
    a=Geometry('CoolingAndDistributionDeck',(7500,0,z))
    for suffix in 'ABCDE':
        old=by_name['Blue_Stack_'+suffix]
        center,e=old.get_actor_bounds(False)
        x,y=center.x-D,center.y
        radius,h=e.x,2*e.z
        steps=16
        profile=[(z-4,radius,None),(z+54,radius+5,'Cast'),(z+118,radius-5,'Cast'),
                 (z+h*.32,radius-8,'Body'),(z+h*.37,radius-18,'Copper'),
                 (z+h*.67,radius-17,'Body'),(z+h*.70,radius+2,'Lip'),
                 (z+h*.87,radius+2,'Body'),(z+h*.94,radius-14,'Ink'),
                 (z+h,radius-10,'Lip')]
        circular_body(a,x,y,profile,steps)
        # A baffled dark throat remains walkable on the original collision cap.
        top=z+h
        a.prism('Ink','z',top-58,top-53,[(x+(radius-8)*math.cos(i*math.tau/steps),
            y+(radius-8)*math.sin(i*math.tau/steps)) for i in range(steps)])
        for i in range(steps):
            ang=i*360/steps
            a.sector('Lip','z',top-16,top+.5,x,y,radius*.78,radius-9,ang,ang+360/steps)
            if i%2==0:
                for r0,r1,bot,hi,mat in [(radius*.88,radius+3,z+110,z+h*.64,'Cast'),
                                        (radius*.79,radius*.97,top-53,top-8,'Ink')]:
                    a.sector(mat,'z',bot,hi,x,y,r0,r1,ang+1,ang+10)
        if suffix in 'DE':
            for i in range(8):
                angle=i*math.tau/8
                blade=[(x+r*radius*math.cos(angle+t),y+r*radius*math.sin(angle+t))
                       for r,t in ((.16,0),(.71,.16),(.77,.58),(.38,.54),(.16,.26))]
                a.prism('Lip','z',top-26,top-17,blade)
            a.prism('Copper','z',top-35,top-6,[(x+radius*.22*math.cos(i*math.tau/12),
                    y+radius*.22*math.sin(i*math.tau/12)) for i in range(12)])
        else:
            for i in range(-3,4):
                yy=i*radius*.18
                span=math.sqrt((radius*.79)**2-yy**2)
                a.panel('Body','z',top-17,top-.5,x-span,x+span,y+yy-8,y+yy+8,3)
        old.static_mesh_component.modify();old.static_mesh_component.set_visibility(False)
        old.set_actor_hidden_in_game(True)
    # Transformer housings use the existing cover limits and shared top elevations.
    for label in ('Block_290','Block_293','Block_244','Block_294','Block_298','Block_299'):
        old=by_name[label];center,e=old.get_actor_bounds(False)
        x,y=center.x-D,center.y;top=center.z+e.z
        if label=='Block_299':
            top=z+172
        for mat,lo,hi,inset in [('Ink',z-3,z+38,1),('Body',z+38,top-60,2),
                                ('Cast',top-60,top-20,1),('Lip',top-20,top+1,2)]:
            a.panel(mat,'z',lo,hi,x-e.x-inset,x+e.x+inset,y-e.y-inset,y+e.y+inset,22)
        for j in range(1,max(2,int(2*e.y/96))):
            yy=y-e.y+j*96
            if yy<y+e.y-32:
                a.panel('Ink','z',z+60,top-70,x-e.x-4,x+e.x+4,yy,yy+26,5)
        # Block_244 also encloses the interior below roof level.
        if label!='Block_244':
            old.static_mesh_component.modify();old.static_mesh_component.set_visibility(False)
            old.set_actor_hidden_in_game(True)
    # Flush curbs leave both jump-pad trajectories and the scoring aperture clear.
    for x0,x1,y0,y1 in [(5500,6500,-3100,-2100),(9100,10600,-1000,1000)]:
        for y in (y0-28,y1+28):
            a.panel('Ink','z',z+2,z+5,x0-45,x1+45,y-20,y+20,10)
            for x in range(x0+40,x1-50,240):
                a.panel('Copper','z',z+5,z+6,x,x+82,y-9,y+9,3)
        for x in (x0-28,x1+28):
            a.panel('Body','z',z+2,z+5,x-20,x+20,y0+4,y1-4,8)
    # Flush service trenches trace a pair of collection loops across the existing deck.
    # The western row bends around the pad shaft. No raised pipe crosses a running lane.
    def duct(x0,x1,y0,y1,vertical=False):
        a.panel('Ink','z',z+.3,z+1.3,x0,x1,y0,y1,12)
        for off in (20,44,68):
            if vertical:
                a.panel('Copper','z',z+1.3,z+2.4,x0+off,x0+off+8,y0+9,y1-9,3)
            else:
                a.panel('Copper','z',z+1.3,z+2.4,x0+9,x1-9,y0+off,y0+off+8,3)
        for t in range(int(y0 if vertical else x0)+90,int(y1 if vertical else x1)-60,160):
            if vertical:a.panel('Body','z',z+2.4,z+3.3,x0+2,x1-2,t,t+54,5)
            else:a.panel('Body','z',z+2.4,z+3.3,t,t+54,y0+2,y1-2,5)
    duct(4900,8500,1570,1660)
    duct(8430,8520,1668,2460,True)
    duct(4900,8500,-1660,-1570)
    duct(8430,8520,-2460,-1668,True)
    duct(6030,6120,-1562,1562,True)
    # Two interrupted curb segments on each long edge identify the goal drop.
    for y in (-1082,1082):
        for x in (9100,9950):
            a.panel('Cast','z',z+.4,z+9,x,x+650,y-22,y+22,15)
    bake(a,'Blue Roof',D,refresh)
    generator=u.load_asset('/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/PROP/MACHINE/SM_POWER_GENERATOR_01')
    for i,y in enumerate((2205,2595)):
        # The paired turbine sets sit inside the old transformer's cover envelope.
        b=generator.get_bounds()
        scale=u.Vector(766/(2*b.box_extent.x),365/(2*b.box_extent.y),227/(2*b.box_extent.z))
        base=u.Vector(5400+D,y,z+172+113.5)-u.Vector(b.origin.x*scale.x,b.origin.y*scale.y,b.origin.z*scale.z)
        unit=spawn('GeneratorSet'+str(i),generator,(base.x,base.y,base.z),'Blue Roof')
        unit.set_actor_scale3d(scale)


def build():
    separate()
    court()
    roof()
    for name in (ART,MAP):
        assert levels.set_current_level_by_name(name) and levels.save_current_level()


if __name__=='__main__':
    build()
