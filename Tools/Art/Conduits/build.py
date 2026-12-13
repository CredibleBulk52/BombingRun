"""Confined induction currents. Run in the Conduits study, one bank per call."""
import runpy
from pathlib import Path
import unreal as u

here = Path(__file__).resolve().parent
lc = runpy.run_path(str(here.parent / 'LongCore/build.py'))
s = lc['s']
core = s['core']
F = core['F']
A, X, Y, Z, ring, tube, lathe, polar = [core[k] for k in 'A X Y Z ring tube lathe polar'.split()]
db, le, ed, sms = [lc[k] for k in ('db','le','ed','sms')]
folder = '/Game/BombingRun/Induction/Conduits'
lab = '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Conduits'
live = lc['live']
banks = {'heat':('LC_heat',(9800,0,-1120),(9530,9960,10390,10820),-1170,100),
         'basin':('Kiln_Basin',(12550,0,-1120),(11530,11800,12070),-1176,84)}
source = {'heat':70872,'basin':208920}
def target(key):
    return folder+'/SM_Conduit_'+key

def actors(baking=False,inspecting=False):
    assert lc['world']==lab or (not baking and lc['world']==live)
    assert not le.is_in_play_in_editor() and not u.MultiUserClientStatics.get_multi_user_session_info().valid
    assert lc['level'].get_outer()==lc['w']
    d=core['own']()
    for k,(name,origin,*_) in banks.items():
        a=d[name]
        c=a.static_mesh_component
        assert a.get_actor_location().to_tuple()==origin
        assert a.get_actor_scale3d().to_tuple()==(1.,1.,1.) and max(map(abs,a.get_actor_rotation().to_tuple()))<1e-4
        if any(c.get_editor_property('override_materials')):
            # The later thermal pass only changes these three surface slots.
            # A physical rebuild still requires restoring the stock materials.
            assert inspecting and not baking and lc['world']==live
            finishes={'Steel':'MI_Basin_Black','Light':'MI_Basin_Bright','Oxide':'M_Basin_Oxide'}
            slots=c.static_mesh.get_editor_property('static_materials')
            for i,m in enumerate(c.get_editor_property('override_materials')):
                if not m:continue
                key=str(slots[i].material_slot_name)
                assert key in finishes and m.get_path_name().split('.')[0]=='/Game/BombingRun/Induction/BasinFX/'+finishes[key]
        assert c.static_mesh.get_path_name().split('.')[0] in (lc['path'](k),target(k))
        assert str(c.get_collision_profile_name())=='BlockAll' and a.get_actor_enable_collision()
    assert d['Blue_GoalRoomPit'].get_actor_location().to_tuple()==(11550.,50.,-1150.)
    assert d['Blue_GoalRoomPit'].get_editor_property('size').to_tuple()==(5500.,6500.,300.)
    return d

def shader(update=False):
    actors(True)
    F['_material'].__globals__['MAT_DIR']=folder
    m,new=F['_material']('M_ConfinedCurrent',update)
    if not new:return m
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    pins={'UV':u.MaterialExpressionTextureCoordinate,
          'ViewDir':u.MaterialExpressionCameraVectorWS,'T':u.MaterialExpressionTime,
          'Fx':u.MaterialExpressionTextureObject,'Marble':u.MaterialExpressionTextureObject}
    code=(here/'current.hlsl').read_text(encoding='utf-8-sig')
    node=F['_custom'](m,code,list(pins)+['Speed','Gain'],u.CustomMaterialOutputType.CMOT_FLOAT3,0,0)
    for i,(n,typ) in enumerate(pins.items()):
        e=F['_expr'](m,typ,-520,i*173-550)
        if n=='Fx':
            e.set_editor_property('texture',core['load']('/Game/BombingRun/Induction/Collector/T_Kiln_Flow'))
            e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        if n=='Marble':
            e.set_editor_property('texture',core['load']('/Game/FreeStylizedLaserBeamVFX/Textures/T_MarbleNoise_1'))
        F['_wire'](e,node,n)
    for i,(n,v) in enumerate((('Speed',1.),('Gain',.93))):
        F['_wire'](F['_scalar'](m,n,v,-520,610+120*i),node,n)
    assert u.MaterialEditingLibrary.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    return F['_finish'](m)

def shell(k):
    # Replay only the authoritative geometry functions, omitting exactly
    # the old heater loops. Keep the LongCore coordinate system for UVs.
    if k=='heat':
        return s['function']('LongCore/shapes.py','heat',s,[
            ('for x in (9530,9960,10390,10820):','for x in ():')])()
    a=A('Basin',(10550,0,-1120))
    s['function']('InductionCore/collector.py','bore',core,[
        ('for x in (9530,9800,10070):','for x in ():'),
        ('(8870,v*side,z),(9170,v*side,z)','(6800,v*side,z),(7100,v*side,z)'),
        ('(9134,v*side,z)','(7050,v*side,z)')])(a)
    return a

def window(a,x,z,y0,y1,r,lane):
    # 64 facets make each UV step exact even at half precision.
    import math
    uv=a.parts['Current'][2]
    first=len(uv)
    tube(a,'Current',(x,y0,z),(x,y1,z),r,64,False)
    for i in range(first,len(uv)):
        u0,v=uv[i].to_tuple()
        uv[i]=u.Vector2D(2*lane + u0*100/(math.pi*r), (y0+v*200)/100)

def clamp(a,p,r,hub):
    # Hot throat, ceramic isolation, dark flanges and exposed copper pack.
    w=56 if hub else 45
    lathe(a,'Oxide',p,Y,[(-w-8,r-2),(-w-8,r+3),(-w,r+10),(-w,r+16),
        (-w+6,r+19),(w-6,r+19),(w,r+16),(w,r+10),(w+8,r+3),(w+8,r-2)],40)
    ring(a,'Ink',p,Y,-26,26,r+18,r+21,n=40)
    for h in (-18,-9,0,9,18):
        lathe(a,'Copper',p,Y,[(h-3.6,r+20),(h-3.6,r+26),(h-2,r+28),
                               (h+2,r+28),(h+3.6,r+26),(h+3.6,r+20)],40)
    for sign in (-1,1):
        for m,l,h,ri,ro in [('Porcelain',23,29,18,28),('Steel',29,w-3,18,32),
                           ('Alu',w-3,w+1,17,29),('CopperDark',w+1,w+4,6,11)]:
            ring(a,m,p,Y,*sorted((sign*l,sign*h)),r+ri,r+ro,n=40)
    # Split shoes straddle the windings. Radial lock washers and hex heads.
    for deg in (0,45,90,135,180,225,270,315):
        f=10 if deg%90==0 else 6
        ring(a,'Struct',p,Y,-w+6,w-6,r+26,r+39,deg-f,deg+f,72)
        if deg in (45,90,135):continue
        ring(a,'Light',p,Y,-w+9,w-9,r+38,r+41,deg-f+1,deg+f-1,72)
        axis=polar((0,0,0),Y,0,1,deg)
        for h in (-w+18,w-18):
            q=polar(p,Y,h,r+40,deg)
            lathe(a,'Ink',q,axis,[(-1,7),(2,7),(2,4)],10)
            lathe(a,'Alu',q,axis,[(1,4.8),(5,4.8),(5,0)],6)
    # Anchored on a pair of refractory feet below the fluid surface.
    x,y,z=p
    for sign in (-1,1):
        v=x+sign*(r-7)
        a.box('Oxide',v-15,v+15,y-23,y+23,-1304,z-62,5)
    if hub:
        a.box('Steel',x-36,x+36,-32,32,z+r+34,-1023,6)
        for y0 in (-17,17):
            a.box('Porcelain',x-27,x+27,y0-11,y0+11,-1025,-1017,4)
            a.box('CopperDark',x-35,x+35,y0-9,y0+9,-1018,-1010,3)

def tail(a,p,r,end,sign):
    # Reduced diameter under the grating, including the buried return elbow.
    x,y,z=p
    axis=(0,sign,0)
    lathe(a,'Oxide',p,axis,[(-25,r-2),(-25,r+2),(-18,r+8),(18,r+8),(25,r+2),(25,r-2)],32)
    ring(a,'CopperDark',p,axis,-8,8,r+7,r+10,n=32)
    if end:
        lathe(a,'Steel',p,axis,[(17,r+4),(30,r+4),(55,r-19),(55,0)],32)
        tube(a,'Oxide',p,(x,y,-1306),r-18,24)
    else:
        a.box('Steel',x-31,x+31,y-15,y+15,-1306,z-74,5)

def assemble(k):
    base=shell(k)
    a=A('Conduit',base.origin)
    name,origin,xs,z,r=banks[k]
    offset=origin[0]-a.origin[0]
    for j,world_x in enumerate(xs):
        x=world_x-offset
        lane=j+(4 if k=='basin' else 0)
        span=751 if k=='heat' else 514
        window(a,x,z,-span,span,r,lane)
        clamp(a,(x,0,z),r,True)
        for sign in (-1,1):
            clamp(a,(x,sign*span,z),r,False)
            rr=85 if k=='heat' else r
            ring(a,'Steel',(x,sign*span,z),Y,-8,8,rr-4,r+3,n=40)
            ends=(1012,1588,2164,2530) if k=='heat' else (978,)
            window(a,x,z,*sorted((sign*(span+6),sign*(ends[-1]+24))),rr,lane)
            for y in ends:
                tail(a,(x,sign*y,z),rr,y==ends[-1],sign)
    # Twin solid copper bus bars from the take-offs to the generator skirt.
    # Short steps down at the generator engage the existing end shoe.
    for y0 in (-17,17):
        start=(9498 if k=='heat' else 11190)-offset
        stop=(11194 if k=='heat' else 12450)-offset
        a.box('Copper',start,stop,y0-6,y0+6,-1014,-1006)
        if k=='basin':
            a.box('Steel',start-14,start+16,y0-9,y0+9,-1017,-1003,3)
            a.box('CopperDark',stop-22,stop+10,y0-11,y0+11,-1095,-1004,5)
    for m,part in a.parts.items():
        assert all(pt.z+origin[2]<-1000 for pt in part[0]),m
        base.parts['Feed_'+m]=part
    return base

def blocks(key):
    # The hazard owns loose-ball resets, disc loss and player death.
    return key!='Melt' and not key.startswith('Feed_')

def bake(k,update=False):
    actors(True)
    exists=db.does_asset_exist(target(k))
    assert not exists or update
    assert core['load'](lc['path'](k)).get_num_triangles(0)==source[k]
    a=assemble(k)
    m=core['materials'](False)
    for n in ('Melt','Oxide','Element'):
        m[n]=core['load']('/Game/BombingRun/Induction/Collector/M_Kiln_'+n)
    m['Current']=core['load'](folder+'/M_ConfinedCurrent')
    slots=[u.StaticMaterial(material_interface=m[n.removeprefix('Feed_')],material_slot_name=n) for n in a.parts]
    mesh=lc['fit']['buffers'](u,a)
    if exists:
        sm=core['load'](target(k))
        sm.set_editor_property('static_materials',slots)
        _,status=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh,sm,
            u.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True),
            u.GeometryScriptMeshWriteLOD(),False)
    else:
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False,
            enable_recompute_normals=False,enable_recompute_tangents=True)
        sm,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,target(k),opts)
    assert sm and status==u.GeometryScriptOutcomePins.SUCCESS
    sm.set_editor_property('static_materials',slots)
    sm.set_editor_property('has_navigation_data',False)
    assert sm.get_num_sections(0)==len(slots)
    for i in range(sm.get_num_sections(0)):
        flag=blocks(str(slots[sms.get_lod_material_slot(sm,0,i)].material_slot_name))
        if sms.is_section_collision_enabled(sm,0,i)!=flag:
            sms.enable_section_collision(sm,flag,0,i)
    # Refresh the initial cook after section flags change. No simple shapes
    # are needed here. Otherwise the editor can keep blocking on the lava.
    assert sms.remove_collisions(sm)
    lc['physical'](sm)
    return (k,sm.get_num_triangles(0),len(slots))

def apply(k,restore=False):
    d=actors()
    a=d[banks[k][0]]
    sm=core['load'](lc['path'](k) if restore else target(k))
    c=a.static_mesh_component
    if c.static_mesh!=sm:
        a.modify()
        c.modify()
        assert c.set_static_mesh(sm)
        assert le.save_current_level()
    return c.static_mesh.get_name()

def verify():
    d=actors(inspecting=True)
    out={}
    for k,(name,origin,xs,z,r) in banks.items():
        c=d[name].static_mesh_component
        sm=c.static_mesh
        assert sm==core['load'](target(k))
        assert sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        slots=sm.get_editor_property('static_materials')
        for i in range(sm.get_num_sections(0)):
            slot=sms.get_lod_material_slot(sm,0,i)
            key=str(slots[slot].material_slot_name)
            assert c.get_material(slot) and sms.is_section_collision_enabled(sm,0,i)==blocks(key),key
        # Radius, collar crown, take-off bar, exposed lava gap.
        count=0
        for profile in ('Pawn','Projectile','BlockAll'):
            for x in xs:
                for y in (230,-230,751 if k=='heat' else 514,17):
                    hit=u.SystemLibrary.line_trace_single_by_profile(lc['w'],u.Vector(x,y,-904),u.Vector(x,y,-1298),
                        profile,profile=='Projectile',[],u.DrawDebugTrace.NONE,True)
                    t=hit.to_tuple() if hit else ()
                    assert not t or not t[0],(profile,x,y,t[5] if t else None)
                    count+=1
            x=(xs[0]+xs[1])*.5
            gap=u.SystemLibrary.line_trace_single_by_profile(lc['w'],u.Vector(x,251,-904),u.Vector(x,251,-1298),
                profile,False,[],u.DrawDebugTrace.NONE,True)
            assert not gap or not gap.to_tuple()[0],(k,profile)
            count+=1
        out[name]=count
    # Control samples from the pre-pass map, separate from the 90 clear paths.
    for k,x,y,h in [('heat',9530,1158,-1024),('heat',10820,-1446,-1024),
                    ('basin',11530,1158,-1024),('basin',11800,870,-1024),
                    ('basin',11780,1250,-1238),('basin',12500,50,-1012)]:
        hit=u.SystemLibrary.line_trace_single_by_profile(lc['w'],u.Vector(x,y,-904),u.Vector(x,y,-1310),
            'Projectile',True,[],u.DrawDebugTrace.NONE,True)
        t=hit.to_tuple() if hit else ()
        assert t and t[0] and t[9]==d[banks[k][0]] and abs(t[5].z-h)<1.,(x,y,h)
    return out
