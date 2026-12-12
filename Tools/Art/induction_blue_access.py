"""Finish the gate service access and intake balcony in the expanded working level."""
from pathlib import Path
import math
import runpy

import unreal as u

s = runpy.run_path(str(Path(__file__).with_name('induction_spatial_study.py')))
actors, editor, levels = s['by_name'], s['editor'], s['levels']
assets, mats = s['db'], s['materials']
V = u.Vector
group = 'Blue Service Access'
folder = 'Spatial Study/' + group
geo = s['Geometry']('BlueServiceAccess', (5300, 0, 650))
cube = u.load_asset('/Engine/BasicShapes/Cube')
mats['Metal'] = u.load_asset('/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_03')
mats['Lamp'] = u.load_asset('/Game/BombingRun/Induction/Materials/MI_Lamp')


def block(name, center, size, material=None, pitch=0):
    actor = s['spawn'](name, cube, center, group, True)
    actor.modify()
    actor.set_actor_location(V(*center), False, True)
    actor.set_actor_scale3d(V(*(v/100 for v in size)))
    actor.set_actor_rotation(u.Rotator(pitch=pitch), False)
    comp = actor.static_mesh_component
    comp.modify()
    comp.set_visibility(material is not None)
    actor.set_actor_hidden_in_game(material is None)
    if material:
        comp.set_material(0, material)
    return actor


def handrail(a, b, z0, z1):
    # A continuous cap and open intermediate rail follow the stair pitch.
    x0,y0 = a
    x1,y1 = b
    along_x = x0 != x1
    lo,hi = (x0,x1) if along_x else (y0,y1)
    fixed = y0 if along_x else x0
    axis = 'y' if along_x else 'x'
    for dz, thickness, width, material in [(98,9,7,'Lip'),(48,6,4,'Metal')]:
        geo.prism(material,axis,fixed-width,fixed+width,
                  [(lo,z0+dz),(hi,z1+dz),(hi,z1+dz+thickness),(lo,z0+dz+thickness)])
    count = max(1,math.ceil((hi-lo)/160))
    for j in range(count+1):
        t = (j+.04)/(count+.08)
        p = lo+t*(hi-lo)
        foot = z0+t*(z1-z0)
        geo.panel('Metal',axis,fixed-5,fixed+5,p-5,p+5,foot-7,foot+98,2)


def wall_and_stair():
    wall = actors['Block_214']
    wall.modify()
    material = wall.static_mesh_component.get_material(0)
    # Keep the original full-width lintel and split its lower wall around the new bore.
    wall.set_actor_location(V(5350,-1400,1593),False,True)
    wall.set_actor_scale3d(V(1,10,8.14))
    for name,y0,y1 in [('West',-1900,-1850),('East',-1610,-900)]:
        block('HatchWall'+name,(5350,(y0+y1)/2,993),(100,y1-y0,386),material)
    block('HatchSill',(5350,-1730,850),(100,240,100),material)
    bp = u.load_asset('/Game/BombingRun/Induction/Architecture/BP_InductionSlideDoor')
    if 'Blue_ServiceHatch' not in actors:
        door = editor.spawn_actor_from_class(bp.generated_class(), V(5350,-1730,900))
        door.set_actor_label('Blue_ServiceHatch')
        door.set_folder_path(folder)
    # The cast-in sill lands flush with the grated catwalk. Nose-to-nose spacing
    # stays constant over the full rise. A hidden ramp carries the player capsule.
    start,end = 6070,6970
    block('ServiceGrateFloor',(5735,-1730,887),(670,280,23))
    pitch = -math.atan2(500,end-start)
    thick = 22
    block('ServiceStairSlope',((start+end)/2+math.sin(pitch)*thick/2,-1730,
                              650-math.cos(pitch)*thick/2),
          (math.hypot(end-start,500),280,thick),pitch=math.degrees(pitch))
    for y in (-1870,-1599):
        geo.panel('Metal','y',y,y+9,5400,start,853,900,5)
        geo.prism('Metal','y',y,y+9,[(start,853),(end,355),(end,400),(start,900)])
    for y in range(-1860,-1599,17):
        geo.panel('Lip','y',y,y+4,5400,start,884,900)
    for x in range(5408,start,42):
        geo.panel('Body','x',x,x+7,-1860,-1600,878,896)
    for i in range(25):
        x = start+36*i
        top = 900-20*i
        geo.panel('Body','z',top-8,top,x,x+36,-1863,-1597,2)
        geo.panel('Lip','z',top-1,top+1,x+29,x+36,-1855,-1605,2)
    for x in (5530,5880):
        geo.prism('Body','x',x,x+28,[(-1900,702),(-1900,877),(-1590,877),(-1590,851)])
        geo.panel('Lip','x',x-6,x+34,-1900,-1887,690,878,4)
    handrail((5408,-1593),(start,-1593),900,900)
    handrail((start,-1593),(end,-1593),900,400)
    # The opposite side is against the existing wall, leaving the lower hall open.
    block('LandingGuard',(5739,-1593,951),(662,12,102))
    length = math.hypot(end-start,500)
    block('StairGuard',((start+end)/2,-1593,701),(length,12,94),
          pitch=math.degrees(pitch))
    for x in (5510,5870):
        geo.panel('Lamp','z',850,852,x,x+100,-1640,-1624,3)


def balcony():
    rail = actors['Blue_SideCatwalkRail']
    rail.modify()
    rail.set_actor_location(V(-350,4700,455),False,True)
    rail.set_actor_scale3d(V(99,.15,1.1))
    # Keep the rest of the shared flank art, including the red half and both
    # transfer walks. Remove only the section of upper rail crossing this balcony.
    old = actors['Induction_FlankCatwalkEdges']
    comp = old.static_mesh_component
    mesh = u.load_asset(s['ASSETS']+'/SM_Induction_FlankCatwalkEdges')
    slots = mesh.static_materials
    parts = {}
    origin = old.get_actor_location()
    subsystem = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for i in range(mesh.get_num_sections(0)):
        vs,indices,ns,uv,_ = u.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)
        verts,norms,uvs,tris = [],[],[],[]
        for j in range(0,len(indices),3):
            ids = indices[j:j+3]
            points = [vs[k]+origin for k in ids]
            if min(p.y for p in points)>4680 and min(p.z for p in points)>=399.9:
                if min(p.x for p in points)>=4600:
                    continue
                points = [V(min(p.x,4600),p.y,p.z) for p in points]
            if (points[1]-points[0]).cross(points[2]-points[0]).length()<.001:
                continue
            n = len(verts)
            for k,p in zip(ids,points):
                verts.append(p-origin); norms.append(ns[k]); uvs.append(uv[k])
            tris.append(u.IntVector(n,n+1,n+2))
        parts[subsystem.get_lod_material_slot(mesh,0,i)] = (verts,norms,uvs,tris)
    comp.modify()
    comp.set_static_mesh(s['mesh_asset']('IntakePerimeterEdges',parts,slots))
    for name,a,b in [('Inner',(4612,3510),(4612,4480)),
                     ('Outer',(4612,4714),(4612,5485)),
                     ('Return',(4612,5485),(5298,5485))]:
        handrail(a,b,400,400)
        size = (max(12,b[0]-a[0]),max(12,b[1]-a[1]),105)
        block('BalconyGuard'+name,((a[0]+b[0])/2,(a[1]+b[1])/2,452.5),size)


def bearings():
    # Bridge the dead strip along Gate 01. The deck is only 24 cm deep,
    # preserving the volume underneath the gate approach.
    block('GateShoulder',(4648,2000,388),(1304,201,24),mats['Cast'])
    for x in (4110,4610,5150):
        geo.prism('Body','x',x,x+40,[(1900,378),(2100,378),(2100,235),(2050,245)])
    geo.panel('Body','z',399.9,402,4020,5270,1922,2080,12)
    for x in range(4040,5270,34):
        geo.panel('Lip','z',402,403,x,x+9,1932,2070,3)
    geo.panel('Body','z',403,432,4632,4738,1966,2112,10)
    # Seat all four intake fins in one beam, with triangular corbels returning
    # its outside end to the solid wall above and beside the corridor opening.
    geo.panel('Body','x',4938,5170,3208,5500,1492,1566,16)
    geo.panel('Lip','x',4932,4939,3220,5488,1525,1544,6)
    for y in (3220,4100,5050,5400):
        geo.panel('Ink','z',1558,1570,4948,5145,y-8,y+93,5)
    for y in (5054,5404):
        geo.prism('Cast','y',y,y+76,[(4950,1493),(5303,1493),(5303,1300),(5240,1310)])


def door_frame():
    # Both faces travel with the Blueprint when the door is used in another wall.
    frame = s['Geometry']('ServiceSlideFrame',(0,0,0))
    for side in (-1,1):
        def trim(mat,d0,d1,y0,y1,z0,z1,cut):
            frame.panel(mat,'x',*sorted((side*(50+d0),side*(50+d1))),y0,y1,z0,z1,cut)
        for jamb in (-136,136):
            trim('Body',0,15,jamb-19,jamb+19,0,295,6)
            trim('Lip',15,19,jamb-9,jamb+9,11,252,4)
            trim('Blue',19,20,jamb-8,jamb+8,74,148,2)
        trim('Ink',0,21,-164,164,274,299,7)
        trim('Lamp',21,22,-64,64,281,287,2)
    slots=[u.StaticMaterial(material_interface=mats[n],material_slot_name=n) for n in frame.parts]
    mesh=s['mesh_asset'](frame.name,dict(enumerate(frame.parts.values())),slots,
                         directory='/Game/BombingRun/Induction/Architecture')
    bp=u.load_asset('/Game/BombingRun/Induction/Architecture/BP_InductionSlideDoor')
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    lib=u.SubobjectDataBlueprintFunctionLibrary
    handles={str(lib.get_variable_name(lib.get_data(h))):h
             for h in sub.k2_gather_subobject_data_for_blueprint(bp)}
    if 'Casing' not in handles:
        handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(
            parent_handle=handles['DefaultSceneRoot'],new_class=u.StaticMeshComponent,blueprint_context=bp))
        assert not str(reason) and sub.rename_subobject(handle,u.Text('Casing')),str(reason)
        comp=lib.get_object_for_blueprint(lib.get_data(handle),bp)
        comp.set_static_mesh(mesh)
        comp.set_collision_profile_name('NoCollision')
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        assert assets.save_loaded_asset(bp)


def work_lights():
    for name,position,radius,power in [
        ('HatchThreshold',(5210,-1740,1145),455,3.8),
        ('AccessLanding',(5820,-1710,1110),850,3.5),
        ('AccessStair',(6560,-1750,945),940,4.0)]:
        label='Study_'+name+'Light'
        lamp=actors.get(label)
        if not lamp:
            lamp=editor.spawn_actor_from_class(u.PointLight,V(*position))
            lamp.set_actor_label(label)
            lamp.set_folder_path(folder)
        c=lamp.point_light_component
        c.modify()
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_editor_property('use_inverse_squared_falloff',False)
        c.set_intensity_units(u.LightUnits.UNITLESS)
        c.set_light_color(u.LinearColor(.78,.88,1,1))
        c.set_intensity(power)
        c.set_editor_property('attenuation_radius',radius)
        c.set_editor_property('light_falloff_exponent',2.0)
        c.set_editor_property('cast_shadows',True)


def build():
    door_frame()
    wall_and_stair()
    balcony()
    bearings()
    work_lights()
    s['bake'](geo,group,refresh=True)
    assert levels.save_current_level()


if __name__=='__main__':
    build()
