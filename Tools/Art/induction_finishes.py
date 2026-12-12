"""Cast lift joints, form-tie pockets and service inserts for the blue approach."""
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy

import numpy as np
from PIL import Image
import unreal as ue

gate=runpy.run_path(str(Path(__file__).with_name('induction_gate.py')))
assets,actors,levels=(gate[k] for k in ('assets','actors','levels'))
root=gate['base']+'/Surfaces'


def cast_textures(directory):
    n=1024
    rng=np.random.default_rng(3106)
    y,x=np.mgrid[:n,:n]
    def grain(size):
        grid=rng.integers(15,242,(size,size),dtype=np.uint8)
        return np.asarray(Image.fromarray(grid).resize((n,n),Image.Resampling.BICUBIC)).astype(float)/255-.5
    mottling=grain(7)*12+grain(24)*13+grain(128)*10+grain(512)*8+rng.normal(0,2,(n,n))
    dx=np.minimum(x,n-x)
    dy=np.minimum(y%512,512-y%512)
    joint=np.minimum(dx,dy)
    h=np.clip(joint/4.,0,1)*2.5
    tone=mottling-30*np.exp(-joint/4.)-8*np.exp(-joint/16.)
    for cx in (120,512,904):
        for cy in (108,402,623,905):
            r=np.sqrt((x-cx)**2+(y-cy)**2)
            h-=2.8*np.clip(1-r/7,0,1)
            tone-=32*np.exp(-r*r/26)+14*np.exp(-((r-7)/2.5)**2)
            tone-=4*np.exp(-abs(x-cx)/5-np.maximum(y-cy,0)/40)*(y>cy)
    base=np.array([144,148,149])[None,None,:]+tone[:,:,None]
    Image.fromarray(np.uint8(np.clip(base,0,255))).save(directory/'T_RelayCast.png')
    gy,gx=np.gradient(h+mottling*.009)
    normal=np.stack((-gx*.76,gy*.76,np.ones_like(h)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    Image.fromarray(np.uint8(127.5+127.5*normal)).save(directory/'T_RelayCast_N.png')


def surface():
    db=ue.AssetToolsHelpers.get_asset_tools()
    with TemporaryDirectory() as temp:
        direct=Path(temp)
        cast_textures(direct)
        for path in sorted(direct.glob('*.png')):
            task=ue.AssetImportTask()
            for prop,value in dict(filename=str(path),destination_path=root,automated=True,save=True).items():
                task.set_editor_property(prop,value)
            db.import_asset_tasks([task])
            assert task.imported_object_paths
    diffuse=ue.load_asset(root+'/T_RelayCast')
    normal=ue.load_asset(root+'/T_RelayCast_N')
    normal.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_NORMALMAP)
    normal.set_editor_property('srgb',False)
    assert assets.save_loaded_asset(normal)
    mat=db.create_asset('MI_RelayCast',root,ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew())
    ed=ue.MaterialEditingLibrary
    ed.set_material_instance_parent(mat,gate['palette']['Stone'])
    for side in ('Wall','Floor'):
        ed.set_material_instance_texture_parameter_value(mat,side+'Color',diffuse)
        ed.set_material_instance_texture_parameter_value(mat,side+'Normal',normal)
        ed.set_material_instance_scalar_parameter_value(mat,side+'Tile',420)
        ed.set_material_instance_vector_parameter_value(mat,side+'Tint',ue.LinearColor(.85,.91,1,1))
    ed.update_material_instance(mat)
    assert assets.save_loaded_asset(mat)
    return mat


def fit(label,mesh_name,loc,scale,yaw=90):
    mesh=ue.load_asset('/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'+mesh_name)
    assert mesh
    a=actors.spawn_actor_from_object(mesh,ue.Vector(*loc),ue.Rotator(0,0,yaw))
    a.set_actor_label('Induction_'+label)
    a.set_actor_scale3d(ue.Vector(*scale));a.set_folder_path('Induction/Exterior')
    a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_profile_name('NoCollision')


def build():
    assert levels.get_current_level().get_outer().get_name()=='Lvl_BRInduction'
    assert not assets.does_asset_exist(root+'/MI_RelayCast')
    mat=surface()
    labels={a.get_actor_label():a for a in actors.get_all_level_actors()}
    names=('WestRelayPier','EastRelayPier','GateB1','ApronAndServiceDeck','TowerEntryVault')
    for name in names:
        c=labels['Induction_'+name].static_mesh_component
        for i,s in enumerate(c.static_mesh.static_materials):
            if str(s.material_slot_name)=='Stone':
                c.modify();c.set_material(i,mat)
    c=labels['Block_15'].static_mesh_component
    c.modify();c.set_material(0,mat)
    for side,y in [('L',758),('R',2056)]:
        fit('GateActuator'+side,'SRTUCTURE/DOOR_FRAME/SM_DOORFRAME_01_1_3',
            (3375,y,430),(1.35,.88,2.05),90 if side=='L' else -90)
    for i,(y,z) in enumerate(((-1580,1325),(-580,1325),(370,1325))):
        fit('Intake'+str(i),'SRTUCTURE/WALL/SM_WALL_07',(3925,y,z),(1.27,.63,.95))
    for i,(x,y,z) in enumerate(((3303,1400,1213),(4010,1410,1150),(4450,1410,1150))):
        fit('GateLuminaire'+str(i),'PROP/LAMP/SM_LAMP_02',(x,y,z),(1.6,1.25,1.35))
    # Two smaller working-scale anchors set just below each observation gallery.
    for side,y,h in [('West',-2650,3650),('East',2700,3320)]:
        for j,off in enumerate((-270,270)):
            fit(side+'GalleryMount'+str(j),'PROP/BRACKET/SM_WALL_INSTALLATION_02',
                (2740,y+off,h-647),(.64,1.4,1.45))
    assert levels.save_current_level()


def gate_depth():
    labels={a.get_actor_label():a for a in actors.get_all_level_actors()}
    assert levels.get_current_level().get_outer().get_name()=='Lvl_BRInduction'
    assert 'Induction_ReceiverPassage' not in labels
    # Warm work lamps sit inside the passage; the coloured marker belongs on its outside.
    a=gate['Assembly']('ReceiverPassage',(4910,1400,850))
    for i,x in enumerate((4070,4710,5380)):
        for y0,y1 in ((901,929),(1871,1899)):
            a.panel('Steel','x',x,x+86,y0,y1,405,1198,8)
            y=934 if y0==901 else 1867
            a.panel('Brass','y',y-3,y+3,x+12,x+69,565,775,5)
            a.panel('Lamp','y',y-4,y+4,x+30,x+47,800,1050,4)
        a.panel('Rib','x',x-3,x+95,904,1896,1164,1198,8)
        a.panel('Heat','z',1159,1165,x+10,x+69,1060,1740,12)
    for y in (966,1815):
        a.panel('Brass','z',401.2,402,4005,5465,y,y+9,3)
    a.bake()
    for index,x in enumerate((4450,5360,6260)):
        gate['kit']['lamp']('PassageWorklight'+str(index),(x,1440,1050),(1,.47,.20),3.9,1175)
    gate['kit']['lamp']('LaunchFill',(-280,-310,760),(.94,.87,.66),.8,1620)
    # Low-sheen silkscreen separates the insignia from the polished enamel steel.
    db=ue.AssetToolsHelpers.get_asset_tools()
    m=db.create_asset('MI_StandardInk',root,ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew())
    ed=ue.MaterialEditingLibrary
    ed.set_material_instance_parent(m,ue.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
    ed.set_material_instance_vector_parameter_value(m,'Color',ue.LinearColor(.81,.84,.79,1))
    ed.set_material_instance_scalar_parameter_value(m,'Roughness',.86)
    ed.update_material_instance(m);assert assets.save_loaded_asset(m)
    for label in ('Induction_B1Standards','Induction_RelayBridge'):
        c=labels[label].static_mesh_component
        for i,slot in enumerate(c.static_mesh.static_materials):
            if str(slot.material_slot_name)=='Bone':
                c.modify();c.set_material(i,m)
    for o in actors.get_all_level_actors():
        if o.get_actor_label() not in labels and o.get_actor_label().startswith('Induction_'):
            o.set_folder_path('Induction/Exterior')
    assert levels.save_current_level()


if __name__=='__main__':
    build()
    gate_depth()
