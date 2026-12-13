"""Cast-concrete wings and gallery for the blue Induction gate. Run in the duplicate map."""
from pathlib import Path
import runpy

import unreal as ue

kit = runpy.run_path(str(Path(__file__).with_name('induction_chamber.py')))
Assembly = kit['Assembly']
actors, assets, levels = (kit[key] for key in ('actors', 'assets', 'levels'))
root = kit['ROOT']
palette = kit['palette']
for name, path in {
    'Cast': 'Surfaces/MI_FormConcrete', 'Shell': 'Surfaces/MI_CourseConcrete',
    'Soot': 'Surfaces/MI_GraphiteConcrete', 'Ink': 'Materials/MI_Ink',
    'Blue': 'Materials/MI_Cobalt', 'Alloy': 'Materials/MI_Bone',
    'Amber': 'Materials/MI_Brass', 'Lens': 'Materials/MI_Lamp',
}.items():
    palette[name] = ue.load_asset(root+'/'+path)
    assert palette[name], path


def intake():
    a = Assembly('SideHallIntake', (3970, 4310, 1270))
    # This cut runs from y=3500 to 4500, with its floor at 400 and soffit at 1200.
    # Stagger the faces so the entrance casts its own shadow even in full sun.
    for edge, sign, span in [(3500,-1,245),(4500,1,495)]:
        def jamb(mat, x0, x1, points):
            a.prism(mat, 'x', x0, x1, [(edge+sign*d,z) for d,z in points])
        jamb('Cast', 3993,4010, [(5,399),(span-6,399),(span-6,845),(span-99,1334),
                                      (105,1460),(8,1240)])
        jamb('Cast', 3680,4006, [(9,982),(span,1010),(span-95,1340),(105,1470),(8,1250)])
        # The landing turns left off the narrow rail. Put the forward bearings to its sides.
        toe=270 if sign==1 else 215
        jamb('Cast',3688,3998,[(toe,399),(span-4,399),(span-4,1020),(toe,1012)])
        jamb('Ink',3674,3692,[(toe+3,430),(span-7,430),(span-7,505),(toe+3,505)])
        jamb('Soot', 3594,3998, [(11,1198),(86,1140),(span-20,1400),
                                      (span-46,1530),(111,1455)])
        jamb('Alloy', 3585,3598, [(48,1241),(82,1205),(span-48,1438),(span-63,1470)])
    a.prism('Cast','x',3580,4005,[(3395,1438),(3542,1220),(4458,1220),
                                 (4635,1415),(4548,1545),(3520,1545)])
    a.panel('Ink','x',3562,3590,3560,4450,1290,1455,35)
    a.panel('Blue','x',3554,3563,3610,4000,1320,1398,12)
    a.panel('Lens','x',3550,3556,3629,3760,1340,1356,4)
    # Broad gallery atop the opening. Project the roof beyond its inset louvres.
    a.panel('Ink','x',3920,4005,3130,5480,1660,2470,88)
    for z in (1775,1950,2125,2300):
        a.prism('Soot','y',3180,5430,[(3790,z),(3928,z+69),(3932,z+125),(3790,z+52)])
    for y in (3220,4100,5050,5400):
        a.prism('Cast','y',y,y+85,[(3660,1560),(3860,1530),(4000,2360),
                                  (3998,2590),(3810,2510)])
    a.panel('Soot','x',3804,4002,3190,5480,1518,1668,35)
    a.prism('Shell','x',3720,4320,[(3100,2540),(4510,2485),(5498,2350),
                                   (5528,2732),(4570,2840),(3100,2960)])
    a.prism('Ink','x',3698,3722,[(3100,2535),(4510,2480),(5498,2345),
                                 (5498,2397),(4510,2532),(3100,2590)])
    a.panel('Soot','x',3265,3303,3510,5475,-1080,318,80)
    a.panel('Cast','x',3225,3303,3508,5480,242,399,45)
    for y in (3540,4120,4800,5350):
        a.prism('Shell','y',y,y+95,[(3100,-980),(3302,-1140),(3302,280),(3150,235)])
    return a


def terrace():
    a = Assembly('CoolingTerrace',(5700,-4350,720))
    # The terrace carries a pickup and has a walkable floor at z=400.
    # Use the two existing solid walls as the backs of the heat exchangers.
    a.panel('Soot','y',-3538,-3497,4070,7470,540,1940,64)
    for start in (4120,5770):
        a.panel('Ink','y',-3570,-3536,start+10,start+1530,760,1735,65)
        for z in (880,1080,1280,1480):
            a.prism('Shell','x',start+45,start+1495,
                    [(-3565,z),(-3650,z+43),(-3650,z+96),(-3565,z+111)])
    for x in (4120,5580,7110):
        a.prism('Cast','x',x,x+170,[(-3495,398),(-3705,398),(-3705,546),
                (-3580,880),(-3720,1690),(-3890,1890),(-3800,2080),(-3500,2110)])
    a.panel('Soot','x',7450,7504,-5480,-3630,490,1910,60)
    for y in range(-5380,-3670,310):
        a.prism('Cast','y',y,y+142,[(7228,398),(7480,398),(7510,1880),
                                    (7400,2260),(7235,2215),(7350,1430)])
    a.prism('Ink','y',-5508,-3495,[(7280,1900),(7500,1860),(7560,1975),(7310,2005)])
    # Taper the edge down into the trench, leaving a level walking surface.
    a.panel('Soot','x',3955,4002,-5492,-3490,-1180,330,90)
    a.panel('Cast','x',3890,4002,-5496,-3500,210,399,52)
    a.panel('Cast','y',-5560,-5495,4010,7480,205,399,55)
    for y in (-5380,-4910,-4010,-3590):
        a.prism('Cast','y',y,y+117,[(3790,-1020),(3980,-1150),(4005,198),
                                    (3800,255),(3690,130)])
    return a


def gallery():
    a = Assembly('SideHallGallery',(5560,4050,800))
    # Positive-Y wall is solid. The opposite side has three lateral openings.
    for x0,x1 in ((4010,5450),(5520,6830),(6900,7450)):
        a.panel('Ink','y',4470,4504,x0,x1,480,1105,46)
        a.panel('Shell','y',4440,4472,x0+42,x1-52,630,1012,55)
        a.panel('Soot','y',4420,4442,x0+78,x1-90,680,780,22)
    for x in (4110,5630,6590):
        for edge,s in ((3500,1),(4500,-1)):
            a.prism('Cast','x',x,x+144,[(edge-5*s,402),(edge+16*s,402),
                (edge+31*s,760),(edge+108*s,990),(edge+230*s,1100),
                (edge+230*s,1200),(edge-5*s,1200)])
        a.prism('Soot','x',x-36,x+174,[(3670,1085),(3775,1045),(4220,1045),
                                       (4330,1090),(4330,1200),(3670,1200)])
        a.panel('Alloy','z',1040,1054,x-16,x+154,3805,4210,18)
        a.panel('Lens','z',1035,1042,x+30,x+56,3850,4150,8)
    return a


def retaining_wall():
    a = Assembly('FlankRetainingWalls',(5650,0,500))
    # Each wing has a deep plinth, with the deck level expressed as a continuous reveal.
    for side,end in ((1,9000),(-1,7500)):
        def band(mat,near,far,x0,x1,z0,z1,cut):
            a.panel(mat,'y',*sorted((side*near,side*far)),x0,x1,z0,z1,cut)
        band('Soot',5500,5525,4000,end,-1260,240,75)
        band('Ink',5525,5550,4000,end,150,215,20)
        for x in range(4120,end-280,1060):
            a.prism('Cast','x',x,x+180,[(side*y,z) for y,z in
                [(5500,-1210),(5630,-1120),(5740,-600),(5580,230),(5500,285)]])
    for x0,x1 in ((4080,5700),(5800,7350),(7480,8910)):
        a.panel('Ink','y',5500,5540,x0,x1,625,1820,80)
        a.panel('Shell','y',5540,5585,x0+75,x1-65,715,1650,100)
        a.prism('Cast','y',5550,5660,[(x0,520),(x0+200,520),(x0+480,1650),
                                    (x0+400,2010),(x0+230,2050)])
    a.panel('Soot','y',5490,5630,4240,8960,1800,1980,50)
    return a


def tower_returns():
    a = Assembly('RelayPierReturns',(3320,0,1780))
    for side,face,top in ((-1,3242,3320),(1,3302,3030)):
        def plate(mat,near,far,points):
            a.prism(mat,'y',*sorted((side*(face+near),side*(face+far))),points)
        plate('Ink',0,13,[(2750,1110),(2990,840),(3820,1010),(3950,1410),
                         (3940,top-220),(3660,top),(2930,top-245)])
        plate('Soot',13,36,[(2780,1130),(3000,916),(3760,1060),(3910,1480),
                           (3900,top-250),(3670,top-90),(2975,top-300)])
        plate('Blue',36,45,[(2910,1280),(2945,1180),(3185,top-550),(3148,top-490)])
        for x in (3010,3550):
            plate('Cast',33,95,[(x,1090),(x+84,1065),(x+298,top-302),
                               (x+225,top-210)])
        plate('Alloy',32,101,[(3200,top-355),(3850,top-355),(3850,top-312),(3200,top-312)])
    return a


def service_walks():
    a = Assembly('ServiceWalkTreads',(2000,0,400))
    for side in (-1,1):
        for x in range(0,3980,250):
            a.panel('Soot','z',400.4,401.5,x+2,min(x+248,4000),
                    *sorted((side*4501,side*4690)),5)
        for x in range(100,3900,800):
            a.panel('Alloy','z',401.6,402.0,x,x+66,*sorted((side*4511,side*4523)),3)
    return a


def furnace_material():
    path=root+'/Surfaces'
    name='M_InductionHeatBed'
    edit=ue.MaterialEditingLibrary
    if assets.does_asset_exist(path+'/'+name):
        m=ue.load_asset(path+'/'+name)
        if edit.get_material_property_input_node(m,ue.MaterialProperty.MP_EMISSIVE_COLOR):
            return m
        edit.delete_all_material_expressions(m)
    else:
        m=ue.AssetToolsHelpers.get_asset_tools().create_asset(name,path,ue.Material,ue.MaterialFactoryNew())
    m.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
    position=edit.create_material_expression(m,ue.MaterialExpressionWorldPosition,-600,0)
    field=edit.create_material_expression(m,ue.MaterialExpressionTextureObject,-600,160)
    field.set_editor_property('texture',ue.load_asset('/Engine/EngineMaterials/T_Default_MacroVariation'))
    pattern=edit.create_material_expression(m,ue.MaterialExpressionCustom,-260,0)
    inputs=[]
    for key in ('P','Field'):
        pin=ue.CustomInput()
        pin.set_editor_property('input_name',key)
        inputs.append(pin)
    pattern.set_editor_property('inputs',inputs)
    pattern.set_editor_property('output_type',ue.CustomMaterialOutputType.CMOT_FLOAT3)
    pattern.set_editor_property('description','Oxidised crust and exposed heat')
    pattern.set_editor_property('code',"""
float2 uv = P.xy / 2600.0;
float2 warp = float2(Texture2DSample(Field, FieldSampler, uv * .73).r,
                     Texture2DSample(Field, FieldSampler, uv * .91 + .37).r);
float2 flow = uv + warp * .7;
float grain = Texture2DSample(Field, FieldSampler, flow * 4.1).r;
float seam = abs(sin(flow.x * 5.7 + 2.5 * sin(flow.y * 4.9 + warp.x * 5.0) + grain * 1.3));
float hot = 1.0 - smoothstep(.025, .18, seam);
float haze = 1.0 - smoothstep(.03, .63, seam);
return float3(.075,.039,.034) + grain * float3(.15,.038,.013)
     + haze * float3(.18,.04,.006) + hot * float3(.62,.17,.025);
""")
    assert edit.connect_material_expressions(position,'',pattern,'P')
    assert edit.connect_material_expressions(field,'',pattern,'Field')
    assert edit.connect_material_property(pattern,'',ue.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(m)
    assert assets.save_loaded_asset(m)
    return m


def thermal_bed():
    a = Assembly('FlankHeatBasins',(7000,0,-1500))
    # Dress only the two exterior strips of the fall zone on the blue half.
    # The original visible warning surface and overlap volumes sit below this layer.
    edit=ue.MaterialEditingLibrary
    furnace=furnace_material()
    path=root+'/Surfaces/MI_Ember'
    if assets.does_asset_exist(path):
        material=ue.load_asset(path)
    else:
        material=ue.AssetToolsHelpers.get_asset_tools().create_asset(
            'MI_Ember',root+'/Surfaces',ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew())
    if material.get_editor_property('parent')!=furnace:
        edit.set_material_instance_parent(material,furnace)
        edit.update_material_instance(material)
        assert assets.save_loaded_asset(material)
    palette['Ember']=material
    for s in (-1,1):
        a.panel('Ember','z',-1496,-1492,0,15000,*sorted((s*4700,s*11000)))
    return a


def gallery_turn():
    a=Assembly('SideHallTransfer',(8050,3960,830))
    # End the sightline on a transfer panel that points to the actual goal-side turn.
    a.panel('Soot','x',8930,9002,3520,4480,440,1150,85)
    a.panel('Ink','x',8895,8930,3560,4430,575,1040,58)
    for y in (3770,4040):
        a.prism('Alloy','x',8888,8896,[(y,790),(y+135,662),(y+194,662),(y+67,790)])
        a.prism('Blue','x',8888,8896,[(y,790),(y+67,790),(y+194,918),(y+135,918)])
    for x,s in ((7600,-1),(7900,1)):
        a.prism('Cast','y',3490,3540,[(x+s*4,406),(x+s*84,406),(x+s*98,980),
                                    (x+s*171,1070),(x+s*92,1130),(x+s*4,1000)])
    a.panel('Blue','y',3502,3550,7525,7975,1110,1180,15)
    return a


def edges(labels):
    a = Assembly('FlankCatwalkEdges',(2050,0,220))
    # Each legacy rail spans both bases. Reproduce its red half at its original bounds.
    palette['OriginalRail'] = labels['Blue_SideCatwalkRail'].static_mesh_component.get_material(0)
    for side in (-1,1):
        y=side*4700
        a.panel('OriginalRail','y',y-7.5,y+7.5,-4000,0,400,510)
        for start in range(0,4000,500):
            a.panel('Soot','y',y-9,y+9,start,start+500,400,434,4)
            a.panel('Alloy','y',y-10,y+10,start,start+500,493,510,5)
            a.prism('Ink','y',y-8,y+8,[(start+9,435),(start+49,435),
                                       (start+115,493),(start+74,493)])
        # The yellow catwalk is a narrow playable slab; wrap just its side below the tread.
        for yface in (side*4500,side*4700):
            a.panel('Soot','y',yface-3,yface+3,0,3998,303,394,5)
        # Octagonal shoulder under the existing circular jump surface.
        for angle in range(0,360,45):
            for z0,z1,r0,r1,mat in [(-66,-20,241,255,'Soot'),(-20,-6,243,253,'Alloy')]:
                a.sector(mat,'z',z0,z1,2000,side*4000,r0,r1,angle+1,angle+44)
    return a


def update_mesh(assembly,actor):
    target=actor.static_mesh_component.static_mesh
    assert target.get_name()=='SM_'+assembly.name
    mesh=ue.DynamicMesh()
    slots={str(s.material_slot_name):i for i,s in enumerate(target.static_materials)}
    for name,(vertices,normals,uv,triangles) in assembly.parts.items():
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(
            vertices=vertices,normals=normals,uv0=uv,triangles=triangles),slots[name])
    options=ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True)
    _,outcome=ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
        mesh,target,options,ue.GeometryScriptMeshWriteLOD(),use_section_materials=False)
    assert outcome==ue.GeometryScriptOutcomePins.SUCCESS and assets.save_loaded_asset(target)


def build(refresh=()):
    level = levels.get_current_level()
    labels = {a.get_actor_label():a for a in actors.get_all_level_actors() if a.get_outer()==level}
    for name in ('Blue_SideCatwalkRail','Red_SideCatwalkRail','Blue_Route_SideDoor',
                 'Blue_Route_SideCorridor'):
        for c in labels[name].get_components_by_class(ue.PrimitiveComponent):
            c.modify()
            c.set_visibility(False)
            c.set_hidden_in_game(True)
    for name in ('Blue_SteppingStone_1600','Red_SteppingStone_-1600','Block_9','Block_14'):
        c=labels[name].static_mesh_component
        c.modify()
        c.set_material(0,palette['Soot'])
    for a in (intake(),terrace(),retaining_wall(),gallery(),edges(labels),
              tower_returns(),service_walks(),thermal_bed(),gallery_turn()):
        label='Induction_'+a.name
        if label not in labels:
            a.bake()
            next(o for o in actors.get_all_level_actors() if o.get_actor_label()==label).set_folder_path('Induction/Flanks')
        elif a.name in refresh:
            update_mesh(a,labels[label])
    # 2026-12-13 (Claude): these stood clear of the blockout with no collision, so they collide as their own
    # triangles (Collision/exterior_fit.py): the tower return plates (up to 1 m off the tower sides), the cooling
    # terrace's fins, louvre banks and frame posts (up to 1.5 m into the terrace, slats far above jump height), and
    # the retaining walls' panels and buttresses on the outer flank faces
    runpy.run_path(str(Path(__file__).parent/'Collision'/'exterior_fit.py'))['solidify'](
        ['Induction_RelayPierReturns','Induction_CoolingTerrace','Induction_FlankRetainingWalls'],save=False)
    for name,x in [('GalleryMouth',4350),('GalleryTurn',6100),('GalleryEnd',7100),
                   ('GalleryTransfer',8540)]:
        if 'Induction_'+name not in labels:
            kit['lamp'](name,(x,4000,995),(.76,.85,1),2.8,1230)
    assert levels.save_current_level()


if __name__=='__main__':
    build()
