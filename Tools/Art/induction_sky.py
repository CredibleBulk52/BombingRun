"""Generate an orbital sky panorama and map it to a distant, inward-facing dome."""
import math
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image
import unreal as ue


ROOT='/Game/BombingRun/Induction'


def panorama():
    width,height=3072,1024
    rng=np.random.default_rng(102)
    x=np.arange(width,dtype='float32')[None,:]
    y=np.arange(height,dtype='float32')[:,None]
    yaw=(x/width-.5)*2*np.pi
    el=np.radians(89.9-y/height*110)
    def noise(rows,cols):
        grid=rng.integers(0,256,(rows,cols),dtype=np.uint8)
        grid[:,-1]=grid[:,0]
        return np.asarray(Image.fromarray(grid).resize((width,height),Image.Resampling.BICUBIC)).astype('float32')/255.
    cloud=sum(noise(r,c)*w for r,c,w in [(6,24,.44),(15,70,.26),(42,170,.15),(85,330,.09),(190,760,.045),(400,1600,.015)])
    high=np.clip(np.sin(el)*1.35,0,1)
    rgb=(1-high[:,:,None])*np.array([160,174,185])+high[:,:,None]*np.array([49,78,110])
    rgb=np.broadcast_to(rgb,(height,width,3)).copy()
    # Render the satellite orthographically, including its weather and limb.
    dx=(yaw-np.radians(-8))*np.cos(np.radians(36))
    dy=el-np.radians(36)
    radius=np.radians(10.7)
    px,py=dx/radius,dy/radius
    rr=px*px+py*py
    nz=np.sqrt(np.maximum(0,1-rr))
    bands=.5+.5*np.sin(19*py+1.6*np.sin(5*px)+4.5*cloud)
    texture=noise(100,360)*.37+noise(450,1400)*.18+bands*.45
    shade=np.clip(-.53*px+.48*py+.68*nz,0,1)
    lunar=(np.array([41,57,77])+shade[:,:,None]*np.array([109,107,97])+
           (texture[:,:,None]-.5)*np.array([55,46,41])+
           np.maximum(0,1-nz)[:,:,None]**5*np.array([47,52,58]))
    # Inclined rings; their back half passes behind the disc.
    u=px*.96+py*.28
    v=(-px*.28+py*.96)/.185
    ring=np.sqrt(u*u+v*v)
    mask=(ring>1.23)&(ring<1.87)&((rr>1)|(v<0))
    stripe=.53+.21*np.sin(ring*145)+.10*np.sin(ring*512)
    stripe*=np.where((ring>1.65)&(ring<1.69),.17,1.)
    rgb=np.where((rr<1)[:,:,None],lunar,rgb)
    mix=mask*stripe*.8
    rgb=rgb*(1-mix[:,:,None])+np.array([184,183,172])*mix[:,:,None]
    density=np.clip((cloud-.43)*3.9,0,1)*np.clip((np.sin(el)+.06)*3,0,1)
    # Break up cloud edges, with a warmer sunward shoulder in the cloud deck.
    lit=np.clip(.50+3.8*(cloud-np.roll(cloud,7,axis=0))+.22*np.cos(yaw+1),0,1)
    vapour=np.array([99,115,132])+lit[:,:,None]*np.array([87,76,61])
    rgb=rgb*(1-density[:,:,None]*.85)+vapour*density[:,:,None]*.85
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)))


def build():
    e=ue.get_editor_subsystem(ue.EditorActorSubsystem)
    le=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    assert le.get_current_level().get_outer().get_name()=='Lvl_BRInduction'
    db=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    assert not db.does_asset_exist(ROOT+'/Sky/M_OrbitalSky')
    tools=ue.AssetToolsHelpers.get_asset_tools()
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'T_InductionSky.png'
        panorama().save(file)
        task=ue.AssetImportTask()
        for key,val in dict(filename=str(file),destination_path=ROOT+'/Sky',automated=True,save=True).items():
            task.set_editor_property(key,val)
        tools.import_asset_tasks([task])
        assert task.imported_object_paths
    texture=ue.load_asset(ROOT+'/Sky/T_InductionSky')
    material=tools.create_asset('M_OrbitalSky',ROOT+'/Sky',ue.Material,ue.MaterialFactoryNew())
    material.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property('two_sided',True)
    material.set_editor_property('is_sky',True)
    edit=ue.MaterialEditingLibrary
    node=edit.create_material_expression(material,ue.MaterialExpressionTextureSample)
    node.set_editor_property('texture',texture)
    assert edit.connect_material_property(node,'RGB',ue.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(material)
    assert db.save_loaded_asset(material)
    vs,uv,tri=[],[],[]
    ny,nx=24,100
    for j in range(ny+1):
        phi=math.radians(89.9-110*j/ny)
        for i in range(nx+1):
            theta=(i/nx-.5)*2*math.pi
            vs.append(ue.Vector(150000*math.cos(phi)*math.cos(theta),150000*math.cos(phi)*math.sin(theta),150000*math.sin(phi)))
            uv.append(ue.Vector2D(i/nx,j/ny))
            if i<nx and j<ny:
                k=j*(nx+1)+i
                tri.extend([ue.IntVector(k,k+1,k+nx+1),ue.IntVector(k+1,k+nx+2,k+nx+1)])
    dm=ue.DynamicMesh()
    dm.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=vs,uv0=uv,triangles=tri))
    options=ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False,enable_nanite=False)
    mesh,_=ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,ROOT+'/Sky/SM_OrbitalSky',options)
    mesh.set_material(0,material)
    assert db.save_loaded_asset(mesh)
    a=e.spawn_actor_from_object(mesh,ue.Vector(0,0,0))
    a.set_actor_label('Induction_OrbitalSky');a.set_folder_path('Induction/Exterior')
    a.set_actor_enable_collision(False)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.static_mesh_component.set_cast_shadow(False)
    return le.save_current_level()


if __name__=='__main__':
    build()
