"""Second L0 pass. MODE=bake in CXRecovery, MODE=place there or on BlueFidelity.
Only builds new recovery assets. Original coolant assets support the pre-pass map.
"""
import math
import runpy
from pathlib import Path
import unreal as u

cx=runpy.run_path(str(Path(__file__).with_name('coolant_exchange.py')))
fd=cx['fd']
ed=cx['editor']
assets=cx['assets']
labels=cx['hall']['own']()
pipe,lathe,ring,flange,gauge,bolt,load=[cx[k] for k in ('pipe','lathe','ring','flange','gauge','bolt_ring','load')]
normal=(0,-1,0)
vertical=(0,0,1)
directory=cx['package']+'/Recovery'
folder='Induction/CoolantExchange/Recovery'
prefix='CX_HX_'
level=cx['levels'].get_current_level().get_outermost().get_name()
study='/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_CXRecovery'
main='/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
kit=cx['kit']
rotor='/Game/BombingRun/Induction/TransformerHall/Fidelity/SM_TH_FanRotor'

def skin():
    # Boolean on a copy in cube-local coordinates. Preserve UVs on the untouched upper floor.
    block=labels['Block_89']
    c=block.static_mesh_component
    assert block.get_actor_location().to_tuple()==(6400,3050,200) and block.get_actor_scale3d().to_tuple()==(16,49,4)
    target,status=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(c.static_mesh,u.DynamicMesh(),
        u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert status==u.GeometryScriptOutcomePins.SUCCESS
    tool=u.DynamicMesh()
    tool.append_box(u.GeometryScriptPrimitiveOptions(),u.Transform(location=((-25)/16,(690-3050)/49,-34)),1050/16,340/49,81)
    target.apply_mesh_boolean(u.Transform(),tool,u.Transform(),u.GeometryScriptBooleanOperation.SUBTRACT,
                              u.GeometryScriptMeshBooleanOptions(simplify_output=False))
    assert target.get_triangle_count()>12
    return target

def bend(a,mat,start,entry,exit,r,R,n=16):
    # Tangent quarter bend from incoming direction into outgoing direction.
    def vertex(t,b):
        v=fd['add'](fd['mul'](entry,math.sin(t)),fd['mul'](exit,-math.cos(t)))
        norm=fd['add'](fd['mul'](v,math.cos(b)),fd['mul'](fd['cross'](entry,exit),math.sin(b)))
        pos=fd['add'](fd['add'](start,fd['mul'](exit,R)),fd['add'](fd['mul'](v,R),fd['mul'](norm,r)))
        return pos,norm,(t*R/200,b*r/200)
    for i in range(10):
        for j in range(n):
            pts=[vertex(k*math.pi/20,h*math.tau/n) for k,h in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            for ids in ((0,1,2),(0,2,3)):
                fd['tri'](a,mat,*[list(v) for v in zip(*(pts[k] for k in ids))])

def wheel(a,p,r):
    ring(a,'SafetyYellow',p,normal,0,3,r-2.3,r,n=32)
    for k in range(4):
        b=math.pi*(k+.5)/2
        pipe(a,'SafetyYellow',p,(p[0]+math.cos(b)*(r-1),p[1]-1,p[2]+math.sin(b)*(r-1)),1.35,8)
    lathe(a,'Light',p,normal,[(-25,0),(-25,3),(0,3),(0,5),(4,5),(4,0)],16)

def fan(a,x):
    z=219
    # Dark shroud, the copper coil and a narrow machined lip. The actual rotor is a separate asset.
    p=(x,620,z)
    a.panel('Ink','y',770,792,x-128,x+128,86,357,13)
    for k in range(-14,15):
        xx=x+8*k
        a.box('Steel' if k%4 else 'Copper',xx-1.7,xx+1.7,720,771,94,354)
    for zz in (120,166,210,254,298,341):
        pipe(a,'Copper',(x-124,734,zz),(x+124,734,zz),4,10)
    lathe(a,'Steel',p,normal,[(-99,90),(-60,108),(-16,106),(0,106),(0,95),(-8,91),(-83,87),(-99,90)],56)
    ring(a,'Teal',p,normal,-6,5,97,111,n=56)
    ring(a,'Alu',p,normal,5,7,94,100,n=56)
    ring(a,'Rubber',p,normal,1,6,91,94,n=56)
    bolt(a,'Light',p,normal,105,20,2.15,8)
    for dx in [-1,1]:
        for dz in [-1,1]:
            a.panel('Steel','y',624,721,*sorted((x+dx*72,x+dx*119)),*sorted((z+dz*71,z+dz*118)),9)
            lathe(a,'Alu',(x+dx*100,624,z+dz*100),normal,[(0,0),(0,5),(5,5),(5,0)],6)
    # A wire guard with radial mounting cleats and a fixed bearing.
    for rad in [30,47,65,82]:
        ring(a,'Struct',p,normal,9,11,rad-1,rad+1,n=48)
    for k in range(8):
        b=(k+.5)*math.pi/4
        pipe(a,'Light',(x,606,z),(x+math.sin(b)*97,610,z+math.cos(b)*97),1.45,8)
    lathe(a,'Steel',p,normal,[(-99,0),(-99,13),(10,13),(10,24),(18,23),(22,17),(22,0)],32)
    ring(a,'Copper',p,normal,19,21,14,18,n=32)
    bolt(a,'Alu',p,normal,11,6,1.65,24)
    fd['disk'](a,'Ink',p,normal,22.4,8,20)

def station(a):
    # Recovery receiver, oil sight strip, isolation valve and instrument takeoff.
    x,y=6480,687
    lathe(a,'Teal',(x,y,0),vertical,[(76,0),(76,36),(85,36),(96,48),(111,56),
          (284,56),(300,48),(313,30),(317,15),(353,15),(353,0)],40)
    for z in (113,265,286):
        ring(a,'Alu',(x,y,z),vertical,0,7,55,59,n=40)
    for z in (124,256):
        ring(a,'Rubber',(x,y,z),vertical,0,3,55,57,n=40)
    a.panel('Steel','y',621,642,x-18,x+18,141,222,8)
    a.panel('Flow','y',620,622,x-9,x+9,149,214,5)
    for z in range(158,210,10):
        a.box('Alu',x-11,x-3,619,621,z,z+1.4)
    pipe(a,'Steel',(x,y,245),(x,615,245),9)
    gauge(a,(x,615,245),normal,21)
    flange(a,(x,y,332),vertical,15)
    for dx in (-36,36):
        pipe(a,'Copper',(x+dx,632,116),(x+dx,632,274),5,12)
        for z,sign in ((116,-1),(274,1)):
            bend(a,'Copper',(x+dx,632,z),(0,0,sign),(0,1,0),5,12,10)
            pipe(a,'Copper',(x+dx,644,z+sign*12),(x+dx,683,z+sign*12),5,12)
        for z in (128,271):
            pipe(a,'Steel',(x+dx,627,z),(x+dx,661,z),7,12)
    pipe(a,'Steel',(6516,652,164),(6516,615,164),7)
    wheel(a,(6516,610,164),19)
    a.box('Struct',6410,6550,612,764,66,82,cut=9)

def recovery(a):
    # The opening is under the +4 m slab. Leave a solid 12 cm head and preserve the visible floor above.
    a.box('Ink',5850,6900,847,860,64,388)
    a.box('Graphite',5850,6900,598,851,64,74)
    a.box('Steel',5850,6900,596,851,378,388)
    for x in (5860,6890):
        a.box('Steel',x-11,x+11,587,852,73,378)
        a.panel('Light','y',574,595,x-14,x+14,63,420,9)
    a.panel('Steel','y',572,603,5839,6911,50,85,10)
    a.panel('Ink','y',570,574,5856,6894,59,76,6)
    a.panel('Sea','y',573,612,5840,6910,375,436,22)
    a.panel('Steel','y',570,577,5890,6860,373,388,5)
    for x0,x1 in [(5908,6118),(6170,6375),(6417,6542),(6598,6848)]:
        a.box('Struct',x0-6,x1+6,601,646,361,379,cut=5)
        a.panel('Lamp','y',602,616,x0,x1,363,368,2)
        a.box('Lamp',x0+4,x1-4,609,627,359,362)
    for x in (6010,6275):
        fan(a,x)
    station(a)
    for x in [6142,6406,6565]:
        a.box('Steel',x-8,x+8,618,841,74,381)
        a.box('Light',x-5,x+5,612,619,92,357)
        for z in (106,336):
            a.box('SafetyYellow',x-7,x+7,610,617,z,z+6)
    # Supply and return connect to the actual pipes at y=571.
    for x,z,r in [(5902,549,10),(6821,579,13)]:
        pipe(a,'Teal',(x,571,z),(x,571,376),r)
        flange(a,(x,571,z-38),vertical,r)
        flange(a,(x,571,416),vertical,r)
        bend(a,'Teal',(x,571,376),(0,0,-1),(0,1,0),r,28)
        pipe(a,'Teal',(x,599,348),(x,811,348),r)
        flange(a,(x,654,348),(0,1,0),r)
        pipe(a,'Steel',(x-19,571,z),(x+19,571,z),r+3)
    pipe(a,'Teal',(5863,687,348),(6892,687,348),13)
    for x in (6010,6275,6685):
        pipe(a,'Teal',(x,687,348),(x,687,310 if x<6500 else 202),11)
        flange(a,(x,687,327),vertical,11)
    # Detailed motor cradle and distribution rack.
    a.box('Steel',6581,6856,604,841,72,96,cut=14)
    for x in (6615,6799):
        pipe(a,'Steel',(x,709,200),(x,709,323),13)
        flange(a,(x,709,257),vertical,13)
    a.panel('Graphite','y',760,838,6575,6876,197,362,13)
    for x in (6600,6660,6720,6780,6840):
        a.box('Steel',x,x+10,710,775,249,357)
    for x in (6006,6271,6480,6730):
        a.panel('Ink','y',567,574,x-51,x+51,394,425,6)
        a.panel('Pilot','y',565,568,x-45,x-40,401,418,1)
    # Instrument terminal bracket, manifold collars and hatch fasteners.
    a.box('Steel',6683,6763,633,704,229,249,cut=6)
    a.box('Alu',6680,6766,632,708,246,251,cut=7)
    for x in (6615,6799):
        bend(a,'Steel',(x,709,323),vertical,(0,1,0),13,21)
        pipe(a,'Steel',(x,730,344),(x,787,344),13)
        pipe(a,'Steel',(x,709,207),(x,709,162),13)
        pipe(a,'Steel',(x,709,169),(6722,709,169),12)
        flange(a,(x,709,212),vertical,13)
    # Two long finned packs bridge the supply risers. The service latches hold the removable strip.
    a.panel('Ink','y',585,596,5934,6789,441,502,12)
    for z in (453,486):
        pipe(a,'Copper',(5902,580,z),(6821,580,z),6,14)
    for left,right in ((5946,6142),(6152,6378),(6388,6584),(6594,6779)):
        for x in range(left,right,8):
            a.box('Light' if x%3 else 'Alu',x,x+2.8,570,590,448,494)
        for z in (445,497):
            a.box('Steel',left-4,right+4,568,595,z-2,z+2)
    for x in (5998,6284,6650):
        a.panel('Steel','y',565,598,x-61,x+61,450,498,8)
        for dx in (-50,50):
            lathe(a,'Alu',(x+dx,565,475),normal,[(0,0),(0,4),(4,4),(4,0)],6)
    for x in (5930,6100,6180,6350,6430,6610,6830):
        a.box('Steel',x-4,x+4,676,772,74,97)
    # Three real riser elbows replace the blunt termination over the service passage.
    for y in (-150,0,150):
        bend(a,'Teal',(7142,y,475),(0,0,-1),(1,0,0),35,48,24)
        ring(a,'Steel',(7190,y,427),(1,0,0),-8,7,34,48,n=32)
        ring(a,'Alu',(7190,y,427),(1,0,0),-10,-8,35,46,n=32)
        bolt(a,'Alu',(7181,y,427),(-1,0,0),41,12,2.7,4)
    # Folded louvres cast real shadows in the two exhaust slots.
    for s in (-1,1):
        y=s*434
        for z in range(221,614,26):
            a.prism('Light','y',y-52,y+52,[(7174,z+10),(7174,z+15),(7160,z+4),(7160,z)])
        for dy in (-57,57):
            pipe(a,'Alu',(7168,y+dy,203),(7168,y+dy,614),3,10)
            for h in (214,407,605):
                a.box('Steel',7160,7183,y+dy-5,y+dy+5,h-6,h+6)
    # Local ID and a maintenance lock on each riser access face.
    for s in (-1,1):
        for z in range(126,331,19):
            a.xprism('Light',6386,6514,[(s*100,z+8),(s*100,z+11),(s*105,z+5),(s*105,z+2)])
        for x in (6382,6518):
            pipe(a,'Steel',(x,s*101,121),(x,s*101,334),3,8)
        y=s*102
        a.panel('Steel','y',y-1,y+1,6406,6494,407,488,6)
        for x in (6414,6486):
            for z in (414,481):
                lathe(a,'Alu',(x,y,z),(0,s,0),[(0,0),(0,3),(2,3),(2,0)],6)
        a.panel('Sea','y',y-2,y+2,6412,6488,429,467,5)

def save(name,mesh,slots):
    path=directory+'/SM_CX_'+name
    if assets.does_asset_exist(path):
        sm=load(path)
        opts=u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,
             replace_materials=True,new_materials=[s.material_interface for s in slots])
        _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,opts,u.GeometryScriptMeshWriteLOD(),False)
    else:
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
        sm,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
    assert sm and result==u.GeometryScriptOutcomePins.SUCCESS,str(result)
    sm.set_editor_property('static_materials',slots)
    assert assets.save_loaded_asset(sm)
    return mesh.get_triangle_count()

def bake():
    assert level==study
    mats={k:load(p) for k,p in cx['hall']['MATS'].items()}
    for name in ('Pier','Walls','Floor','Treatment'):
        for slot in load(cx['package']+'/SM_CX_'+name).get_editor_property('static_materials'):
            mats[str(slot.material_slot_name)]=slot.material_interface
    mats['Rubber']=load(cx['materials']+'MI_TH_Rubber')
    results={}
    for name,build in [('Recovery',recovery),('HXWalls',lambda a:cx['walls'](a,True))]:
        shape=cx['Asm'](name,cx['center'])
        build(shape)
        mesh=u.DynamicMesh()
        slots=[]
        for index,(key,(verts,norms,uvs,tris)) in enumerate(shape.parts.items()):
            mesh.append_buffers_to_mesh(u.GeometryScriptSimpleMeshBuffers(
                vertices=verts,normals=norms,uv0=uvs,triangles=tris),index)
            slots.append(u.StaticMaterial(material_interface=mats[key],material_slot_name=key))
        results[name]=save(name,mesh,slots)
    results['Liner']=save('HXSocket',skin(),[u.StaticMaterial(
        material_interface=labels['Block_89'].static_mesh_component.get_material(0),material_slot_name='Surface')])
    # Bake the fan radius into the mesh. The shared rotation shader expects an unscaled actor.
    src=load(rotor)
    tm,status=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src,u.DynamicMesh(),
        u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert status==u.GeometryScriptOutcomePins.SUCCESS
    tm.scale_mesh(u.Vector(2.44,1.,2.44))
    results['Rotor']=save('HXWheel',tm,list(src.get_editor_property('static_materials')))
    sm=load(directory+'/SM_CX_HXWheel')
    for prop in ('positive_bounds_extension','negative_bounds_extension'):
        sm.set_editor_property(prop,u.Vector(7,1,7))
    assert assets.save_loaded_asset(sm)
    fd['_mi'].__globals__['MAT_DIR']=directory
    for i,speed in enumerate((4.3,5.15)):
        fd['_mi']('MI_CX_Rotor'+str(i),load(cx['materials']+'M_TH_Rotor'),
                  dict(Speed=speed, Metallic=.63, Roughness=.40),
                  dict(Axis=(0,1,0,0),BaseColor=(.17,.20,.22,1)))
    return results

def place():
    assert level in (main,study)
    for key in ('CX_Walls','CX_RiserSign','Block_89','Induction_UpperGateMark'):
        assert key in labels,key
    wall,cell,socket=[load(directory+'/SM_CX_'+k) for k in ('HXWalls','Recovery','HXSocket')]
    gen=kit+'PROP/MACHINE/SM_POWER_GENERATOR_01'
    console=kit+'PROP/COMPUTER/SM_COMPUTER_02'
    sleeve='/Game/SciFi_Cliff/Meshes/Pipes/SM_pipe_04'
    coupling=kit+'PROP/BRACKET/SM_CONNECTION_DEVICE_01'
    parts={p:load(p) for p in [gen,console,sleeve,coupling]}
    wheel_mesh=load(directory+'/SM_CX_HXWheel')
    for name,a in labels.items():
        if name.startswith(prefix) and str(a.get_folder_path())==folder:
            assert ed.destroy_actor(a)
    def tag(a,name):
        a.set_actor_label(prefix+name)
        a.set_folder_path(folder)
        a.set_actor_enable_collision(False)
        return a
    def spawn(m,name,pos,scale=(1,1,1),yaw=0):
        a=cx['place_mesh'](m,'HX_'+name,pos,'/Recovery',yaw,scale)
        return a
    b=labels['Block_89']
    assert b.get_actor_enable_collision()
    b.modify()
    b.static_mesh_component.modify()
    b.static_mesh_component.set_visibility(False,True)
    b.set_actor_hidden_in_game(True)
    spawn(socket,'Socket',b.get_actor_location().to_tuple(),b.get_actor_scale3d().to_tuple())
    c=labels['CX_Walls'].static_mesh_component
    c.modify()
    c.set_static_mesh(wall)
    spawn(cell,'Recovery',cx['center'])
    def fit(p,name,pos,scale,yaw=0,pitch=0):
        a=spawn(parts[p],name,pos,(scale,)*3,yaw)
        if pitch:
            a.set_actor_rotation(u.Rotator(pitch=pitch,yaw=yaw),False)
        a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-a.get_actor_bounds(False)[0],False,False)
        return a
    for i,x in enumerate((6010,6275)):
        fan_actor=spawn(wheel_mesh,'Rotor'+str(x),(x,644,219))
        fan_actor.static_mesh_component.set_material(0,load(directory+'/MI_CX_Rotor'+str(i)))
    motor=fit(gen,'Compressor',(6722,725,166),.599,90)
    for i,m in enumerate(motor.static_mesh_component.get_materials()):
        if m and m.get_name()=='MI_Metal_04':
            motor.static_mesh_component.set_material(i,load(cx['package']+'/MI_CX_Deep'))
    fit(console,'Control',(6723,657,289),.68,180)
    for x in (6615,6799):
        fit(sleeve,'Flex'+str(x),(x,709,291),.23,0,90)
    for i,x in enumerate((5998,6284,6650)):
        fit(coupling,'Latch'+str(i),(x,559,475),.60,0)
    ref=labels['Induction_UpperGateMark'].text_render
    def sign(name,text,pos,yaw,size):
        a=tag(ed.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(yaw=yaw)),name)
        t=a.text_render
        t.set_text(text)
        t.set_text_material(ref.text_material)
        t.set_font(ref.font)
        t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
        t.set_world_size(size)
        t.set_collision_profile_name('NoCollision')
    for x,text in [(6006,'HX   01'),(6271,'HX   02'),(6480,'V   04'),(6730,'C   01')]:
        sign('Bay'+str(x),text,(x+4,565,409),-90,14)
    for s in (-1,1):
        sign('Riser'+str(s),'R   02',(6450,106*s,448),s*90,18)
    j=labels['CX_JunctionSign']
    j.modify()
    j.set_actor_location(u.Vector(7163,0,362),False,False)
    j.text_render.modify()
    j.text_render.set_text('<   SUMP      /      PUMP HALL   >')
    j.text_render.set_world_size(22)
    t=labels['CX_RiserSign']
    t.modify()
    t.set_actor_location(u.Vector(6375,566,68),False,False)
    t.text_render.modify()
    t.text_render.set_world_size(13)
    def illuminate(name,loc,rot,tint,cd,radius,width):
        a=tag(ed.spawn_actor_from_class(u.RectLight,u.Vector(*loc),u.Rotator(yaw=rot[0],pitch=rot[1])),name)
        l=a.light_component
        l.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
        l.set_light_color(u.LinearColor(*tint,1))
        l.set_intensity(cd)
        l.set_editor_property('attenuation_radius',radius)
        l.set_editor_property('source_width',width)
        l.set_editor_property('source_height',11.)
        l.set_cast_shadows(True)
    illuminate('Wash',(6140,577,351),(90,-62),(.69,.87,1.),23,374,455)
    illuminate('Service',(6644,551,350),(90,-54),(1.,.8,.57),18,358,318)
    illuminate('Backlight',(6140,697,178),(90,14),(.43,.85,1.),9,243,356)
    return len([n for n in cx['hall']['own']() if n.startswith(prefix)])

if globals().get('MODE') in ('bake','place'):
    assert not cx['levels'].is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    result={'bake':bake,'place':place}[MODE]()
