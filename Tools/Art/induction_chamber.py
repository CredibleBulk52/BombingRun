"""Build the blue induction catcher in the experimental map. Run inside Unreal Editor.

Art is baked into editable static mesh assemblies. Coordinates are in centimetres.
The source geometry and scoring actors belong to the playable map underneath.
"""
import math
from pathlib import Path
import runpy

import unreal as ue


MAP = '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction'
ROOT = '/Game/BombingRun/Induction'
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
# MAP_GUARD=False (runpy init_globals) only lends the kit to an in-place asset rebake, e.g. induction_gate.rebake_vault()
if globals().get('MAP_GUARD', True):
    assert world.get_path_name().split('.')[0] == MAP
    assert levels.get_current_level().get_outer().get_path_name().split('.')[0] == MAP
foundry = '/Game/BombingRun/Materials/Foundry/MI_Foundry_'
palette = {}


def paint(name, rgb, rough=.58, luminous=False):
    path = ROOT + '/Materials/MI_' + name
    material = ue.load_asset(path) if assets.does_asset_exist(path) else None
    if not material:
        material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            'MI_' + name, ROOT + '/Materials', ue.MaterialInstanceConstant,
            ue.MaterialInstanceConstantFactoryNew())
    editor = ue.MaterialEditingLibrary
    parent = '/Game/BombingRun/Materials/M_BRGlow' if luminous else '/Game/SciFi_Cliff/Materials/Tiled/MI_metal'
    editor.set_material_instance_parent(material, ue.load_asset(parent))
    editor.set_material_instance_vector_parameter_value(material, 'Color' if luminous else 'Base Color', ue.LinearColor(*rgb, 1))
    if not luminous:
        for key,value in [('Global_roughness',rough*.65),('Roughness',.86),
                          ('Metallic',.2 if name=='Brass' else .03),('Detail_normal_intensity',.11)]:
            editor.set_material_instance_scalar_parameter_value(material,key,value)
    editor.update_material_instance(material)
    assert assets.save_loaded_asset(material)
    palette[name] = material


def tag(actor, label):
    assert actor and actor.get_outer().get_outer().get_path_name().split('.')[0] == MAP
    actor.set_actor_label('Induction_' + label)
    actor.set_folder_path('Induction/Catcher')
    return actor


ProfileAssembly = runpy.run_path(str(Path(__file__).with_name('induction_geometry.py')))['ProfileAssembly']


class Assembly(ProfileAssembly):

    def bake(self):
        mesh=ue.DynamicMesh()
        slots=[]
        for index,(name,(verts,norms,uvs,tris)) in enumerate(self.parts.items()):
            buffers=ue.GeometryScriptSimpleMeshBuffers(vertices=verts,normals=norms,uv0=uvs,triangles=tris)
            mesh.append_buffers_to_mesh(buffers,index)
            slots.append(ue.StaticMaterial(material_interface=palette[name],material_slot_name=name))
        path=ROOT+'/Meshes/SM_'+self.name
        assert not assets.does_asset_exist(path), 'Mesh already authored: '+path
        options=ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
        result,outcome=ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,options)
        assert result, str(outcome)
        result.set_editor_property('static_materials',slots)
        assert assets.save_loaded_asset(result)
        actor=tag(actors.spawn_actor_from_object(result,ue.Vector(*self.origin)),self.name)
        actor.static_mesh_component.set_collision_profile_name('NoCollision')
        actor.set_actor_enable_collision(False)


def bulkhead():
    a=Assembly('ReactionBulkhead',(10900,0,650))
    # The rear wall carries a split ceramic shield and two inclined thrust bearings.
    a.panel('Graphite','x',10910,11000,-3220,3250,-940,1870,65)
    a.panel('Ink','x',10885,10910,-1130,1130,415,1870,140)
    for sign in (-1,1):
        def plate(mat,lo,hi,points):
            a.prism(mat,'x',lo,hi,[(sign*y,z) for y,z in points])
        plate('Bone',10856,10892,[(28,440),(790,440),(1070,720),(1070,1570),(810,1830),(28,1830)])
        plate('Cobalt',10824,10858,[(30,1540),(976,1540),(783,1778),(30,1778)])
        plate('Graphite',10690,10900,[(1110,420),(1400,420),(2130,1770),(1910,1870),(1710,1690)])
        plate('Alloy',10682,10710,[(1130,430),(1250,430),(1990,1760),(1910,1800)])
        plate('Cobalt',10676,10693,[(1230,625),(1340,625),(1810,1490),(1710,1510)])
        plate('Bone',10780,10900,[(1550,454),(2910,454),(3100,645),(3100,1540),(2290,1540)])
        plate('Ink',10755,10786,[(1720,495),(2890,495),(2995,600),(2995,810),(1890,810)])
        for j in range(6):
            y=2020+j*125
            plate('Alloy',10741,10763,[(y,550),(y+30,550),(y+95,742),(y+65,742)])
        # Vertical rivet rows and witness marks at the compression joint.
        for z in (560,755,1340,1470):
            a.panel('Alloy','x',10845,10857,*sorted((sign*63,sign*83)),z,z+18,4)
        for j in range(7):
            y=300+j*64
            plate('Ink',10842,10857,[(y,485),(y+34,485),(y+60,540),(y+26,540)])
        # Half of the crown load indicator, broken at the centre like the shutter.
        plate('Brass',10815,10842,[(55,1580),(460,1580),(494,1606),(55,1606)])
    return a


def receiver():
    a=Assembly('FloatingReceiver',(9900,0,0))
    # Suspended catcher, below the existing playable deck and scoring volume.
    for mat,z0,z1,x0,x1,y,cut in [
        ('Graphite',36,118,9368,10442,656,92),('Alloy',113,153,9360,10448,660,86),
        ('Cobalt',155,353,9375,10432,640,68),('Ink',353,395,9380,10420,630,48),
        ('Bone',382,398,9384,10415,623,38)]:
        a.panel(mat,'z',z0,z1,x0,x1,-y,y,cut)
    for sy in (-1,1):
        for x in (9490,10090):
            a.prism('Alloy','y',*sorted((sy*566,sy*644)),
                [(x,100),(x+148,100),(x+120,-65),(x+52,-155),(x+20,-138)])
        a.panel('Ink','y',*sorted((sy*641,sy*649)),9520,10262,201,315,22)
        for x in range(9570,10190,89):
            a.panel('Alloy','y',*sorted((sy*649,sy*656)),x,x+48,245,274,5)
    a.panel('Ink','x',9362,9378,-470,470,181,327,24)
    for sy in (-1,1):
        for j in range(3):
            y=sy*(338+j*39)
            a.panel('Brass','x',9358,9365,y-8,y+8,205,290,5)
    # Four dark tapering piston housings and copper bands below the island.
    for y in (-240,240):
        for x in (9650,10150):
            for mat,z0,z1,r in [('Ink',-1010,65,94),('Alloy',-850,-710,106),
                                ('Brass',-700,-648,104),('Alloy',-205,32,118)]:
                pts=[(x+r*math.cos(i*math.pi/4),y+r*math.sin(i*math.pi/4)) for i in range(8)]
                a.prism(mat,'z',z0,z1,pts)
    # Threshold markings sit on the original deck; nothing rises into the shooting lane.
    for sy in (-1,1):
        a.prism('Bone','z',400.5,402,[(x,sy*y) for x,y in
            [(9470,425),(9473,422),(9492,422),(9495,425),(9495,531),
             (10265,531),(10265,425),(10268,422),(10287,422),(10290,425),
             (10290,541),(10287,544),(9473,544),(9470,541)]])
    return a


def galleries():
    a=Assembly('ServiceGalleries',(9480,0,480))
    for sy,wall in ((-1,-3200),(1,3300)):
        # Broad cast ribs bow inward above head height, revealing service pockets.
        for i,x in enumerate((8430,9290,10150,10820)):
            pts=[(wall-sy*t,z) for t,z in ((0,430),(64,430),(74,1030),(235,1480),
                  (520,1710),(520,1880),(0,1880))]
            a.prism('Bone' if i in (0,3) else 'Alloy','x',x-65,x+65,pts)
            a.panel('Cobalt','y',*sorted((wall-sy*72,wall-sy*78)),x-59,x+59,620,860,8)
        for x0,x1 in ((8520,9200),(9380,10060),(10240,10730)):
            lo,hi=sorted((wall-sy*7,wall-sy*22))
            a.panel('Ink','y',lo,hi,x0,x1,560,1380,58)
            for z in (840,950,1060,1170):
                a.panel('Graphite','y',*sorted((wall-sy*24,wall-sy*54)),x0+42,x1-42,z,z+40,12)
            a.panel('Cobalt','y',*sorted((wall-sy*25,wall-sy*45)),x0+45,x1-45,595,747,20)
            a.panel('Lamp','y',*sorted((wall-sy*48,wall-sy*51)),x0+62,x0+177,690,704,3)
        # Rim of the upper and lower decks; colours and bevels reveal the drop.
        for edge,z in ((2900,400),(2600,-500)):
            y=sy*edge
            a.panel('Graphite','y',y-12,y+12,8300,10565,z-92,z-7,14)
            a.panel('Brass','z',z+.4,z+1.1,8320,10555,*sorted((y+sy*8,y+sy*19)),3)
    return a


def furnace():
    a=Assembly('QuenchBed',(9440,0,-985))
    # Slotted thermal shields over the existing hazard. Amber is only visible between slats.
    a.panel('Ink','z',-1020,-998,7480,11001,-3199,3299)
    for x0,x1 in ((7980,9480),(9550,10930)):
        for y in (-2480,-1550,-620,310,1240,2170):
            a.panel('Graphite','z',-997,-984,x0,x1,y,y+812,85)
            for j in range(4):
                yy=y+170+j*132
                a.prism('Heat','z',-984,-982,[(x0+125,yy),(x1-215,yy),(x1-142,yy+36),(x0+198,yy+36)])
            a.panel('Alloy','z',-983,-977,x0+53,x0+78,y+150,y+662,9)
    return a


def brake():
    a=Assembly('SplitInductionBrake',(10855,0,1060))
    # Two nested armatures set behind the receiver. The missing crown and sill
    # distinguish the brake from the bright, fully circular gameplay hoop.
    a.panel('Ink','x',10804,10855,-695,695,555,1510,208)
    for start,end in ((-69,68),(112,249)):
        a.sector('Graphite','x',10784,10812,0,1045,380,545,start,end)
        for i in range(5):
            t=start+i*(end-start)/5
            u=t+(end-start)/5-2
            a.sector('Alloy','x',10760,10791,0,1045,440,520,t,u)
            a.sector('Brass','x',10754,10761,0,1045,509,521,t+4,u-4)
    for sy in (-1,1):
        for z in (741,1350):
            cy=sy*676
            a.panel('Cobalt','x',10765,10836,cy-93,cy+93,z-70,z+70,34)
            a.sector('Alloy','x',10750,10766,cy,z,26,45,0,360)
        a.panel('Graphite','x',10795,10844,*sorted((sy*750,sy*970)),920,1190,35)
        for z in (954,1000,1046,1092):
            a.panel('Brass','x',10787,10795,*sorted((sy*783,sy*900)),z,z+9,3)
    # A dark, flat trajectory backdrop at the centre of the split jaws.
    for sy in (-1,1):
        a.prism('Cobalt','x',10791,10803,[(sy*y,z) for y,z in
            ((16,582),(100,582),(155,655),(155,1390),(88,1455),(16,1455))])
    return a


def bridge():
    a=Assembly('ReceiverDeck',(9900,0,400))
    a.panel('Ink','z',400.5,401.6,9408,10396,-590,590,82)
    for sy in (-1,1):
        a.panel('Cobalt','z',401.7,402.1,9462,10326,*sorted((sy*435,sy*488)),18)
        for x in (9480,10270):
            for i in range(3):
                a.panel('Bone','z',402.1,402.5,x+i*15,x+i*15+6,*sorted((sy*435,sy*486)),2)
    for angle in (20,110,200,290):
        a.sector('Alloy','z',401.7,402.3,9900,0,242,266,angle,angle+50)
    for x in (9675,10050):
        a.panel('Graphite','z',401.7,402.1,x,x+70,-94,94,12)
    return a


def roof_monitor():
    a=Assembly('DaylightMonitor',(9850,0,1900))
    # Bolt the monitor to the underside of the slab, fully outside the roof drop.
    for sy in (-1,1):
        for x0,x1 in ((8450,9080),(9130,9910),(9960,10630)):
            y0,y1=sorted((sy*1020,sy*1260))
            a.panel('Graphite','z',1710,1898,x0,x1,y0,y1,38)
            a.panel('Alloy','z',1690,1710,x0+40,x1-40,y0+20,y1-20,22)
            a.panel('Lamp','z',1687,1691,x0+100,x1-100,y0+97,y1-97,15)
        for x in (8650,9750,10550):
            a.prism('Alloy','x',x-64,x+64,[(sy*y,z) for y,z in
                ((1250,1775),(1850,1775),(2180,1870),(3000,1870),(3000,1900),(1250,1900))])
        # Flush exterior hatch markings at either long edge.
        for x in (9170,10290):
            a.panel('Brass','z',2000.6,2001.6,x,x+235,*sorted((sy*1015,sy*1045)),6)
    for x0,x1 in ((8890,9090),(10610,10770)):
        a.panel('Ink','z',1825,1900,x0,x1,-1030,1030,35)
        for y in (-820,-540,540,820):
            a.panel('Brass','z',1818,1826,x0+25,x1-25,y-15,y+15,5)
    return a


def return_ducts():
    a=Assembly('ReturnPlenum',(10920,0,-300))
    # Facing the pit, a concrete plinth and inset return ducts carry the rear shield.
    a.panel('Ink','x',10965,10999,-3198,3298,-990,300)
    for sy in (-1,1):
        for j in range(3):
            y=sy*(440+910*j)
            a.panel('Graphite','x',10938,10972,y-400,y+400,-457,283,45)
            a.panel('Alloy','x',10924,10942,y-315,y+315,-280,156,42)
            a.panel('Ink','x',10916,10928,y-287,y+287,-254,135,29)
            for z in (-190,-115,-40,35):
                a.panel('Graphite','x',10905,10920,y-248,y+248,z,z+24,8)
            a.panel('Brass','x',10904,10916,y-245,y-138,186,198,2)
    return a


def finish_chamber():
    # Flatten the relief at player height along the back catwalk. Retain the depth
    # relationships of the cheek plates, lettering and brake when viewed from the side.
    for a in actors.get_all_level_actors():
        label=a.get_actor_label()
        if label in ('Induction_ReactionBulkhead','Induction_SplitInductionBrake',
                     'Induction_BayMark','Induction_BayCaption','Induction_LeagueMark','Induction_LeagueCaption'):
            p=a.get_actor_location()
            a.set_actor_location(ue.Vector(11000+(p.x-11000)*.22,p.y,p.z),False,True)
            if a.get_class()==ue.StaticMeshActor.static_class():
                scale=(.22,1.23,.67) if label=='Induction_SplitInductionBrake' else (.22,1,1)
                a.set_actor_scale3d(ue.Vector(*scale))
        if label=='Blue_Goal':
            assert a.get_outer().get_outer().get_path_name().split('.')[0]==MAP
            for c in a.get_components_by_class(ue.TextRenderComponent):
                c.modify()
                c.set_visibility(False)


def sign(label,words,location,size,color,yaw=180):
    a=tag(actors.spawn_actor_from_class(ue.TextRenderActor,ue.Vector(*location),ue.Rotator(0,0,yaw)),label)
    c=a.text_render
    c.set_text(words)
    c.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
    c.set_world_size(size)
    c.set_text_render_color(ue.Color(*color,255))
    a.set_actor_enable_collision(False)


def lamp(label,loc,rgb,intensity,radius):
    a=tag(actors.spawn_actor_from_class(ue.PointLight,ue.Vector(*loc)),label)
    c=a.point_light_component
    c.set_mobility(ue.ComponentMobility.MOVABLE)
    c.set_editor_property('use_inverse_squared_falloff',False)
    c.set_intensity_units(ue.LightUnits.UNITLESS)
    c.set_light_color(ue.LinearColor(*rgb,1))
    c.set_intensity(intensity)
    c.set_editor_property('attenuation_radius',radius)
    c.set_editor_property('light_falloff_exponent',2.0)
    c.set_editor_property('cast_shadows',False)


def build():
    assert not any(a.get_actor_label().startswith('Induction_') for a in actors.get_all_level_actors())
    for name,rgb,rough in [('Bone',(.67,.65,.55),.63),('Cobalt',(.025,.135,.34),.50),
                           ('Ink',(.022,.035,.045),.71),('Brass',(.69,.32,.055),.51)]:
        paint(name,rgb,rough)
    paint('Heat',(.74,.16,.024),luminous=True)
    paint('Lamp',(2.6,2.35,1.76),luminous=True)
    palette.update(Graphite=ue.load_asset(foundry+'Structure'),Alloy=ue.load_asset(foundry+'Trim'))
    for make in (bulkhead,receiver,galleries,furnace,brake,bridge,roof_monitor,return_ducts):
        make().bake()
    for a in actors.get_all_level_actors():
        if a.get_actor_label()=='Blue_Banner_GoalRoom':
            assert a.get_outer().get_outer().get_path_name().split('.')[0]==MAP
            a.modify()
            a.set_actor_hidden_in_game(True)
            for component in a.get_components_by_class(ue.PrimitiveComponent):
                component.set_visibility(False)
    sign('BayMark','02',(10768,-2520,1230),420,(36,58,68))
    sign('BayCaption','T E S T   C E L L',(10766,-2530,890),58,(39,52,59))
    sign('LeagueMark','INDUCTION',(10766,2500,1245),128,(34,48,60))
    sign('LeagueCaption','C A T C H E R    /    0 2',(10765,2510,1080),50,(41,60,71))
    sign('ReceiverID','C - 0 2',(9354,0,285),52,(216,222,202))
    lamp('ShieldKey',(10000,-1100,1360),(1,.88,.7),2.8,3300)
    lamp('ShieldFill',(9890,1580,1070),(.60,.78,1),1.25,3200)
    lamp('ReturnLight',(9500,100,-660),(1,.36,.09),1.5,2000)
    lamp('GalleryFill',(8460,-15,950),(.82,.88,1),1.05,2900)
    finish_chamber()
    assert levels.save_current_level()


if __name__=='__main__':
    build()
