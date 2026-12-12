"""Apply the Scientific Brutalist City material and mesh pass to the Induction duplicate."""
import unreal as ue


MAP = '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction'
PACK = '/Game/SF_Brutalist_city'
SURFACES = '/Game/BombingRun/Induction/Surfaces'
FOUNDRY = '/Game/BombingRun/Materials/Foundry'


def asset(path):
    result = ue.load_asset(path)
    assert result, path
    return result


def cast_material(name, wall, floor, wall_tile, floor_tile, tint):
    # The blockout uses scaled cubes. Use its world-space projection with the pack's maps.
    db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    path = SURFACES + '/' + name
    edit = ue.MaterialEditingLibrary
    if db.does_asset_exist(path):
        material = asset(path)
    else:
        material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, SURFACES, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(material, asset(FOUNDRY+'/M_BRFoundry'))
    for side, source, tile, color in [('Wall', wall, wall_tile, tint),
                                       ('Floor', floor, floor_tile, (.53,.59,.64))]:
        for target, source_param in [('Color','Color'), ('Normal','Normal'), ('Rough','AORM')]:
            texture = edit.get_material_instance_texture_parameter_value(source, source_param)
            assert texture, (source, source_param)
            assert edit.set_material_instance_texture_parameter_value(material, side+target, texture)
        assert edit.set_material_instance_scalar_parameter_value(material, side+'Tile', tile)
        for parameter, value in [('Tint', ue.LinearColor(*color,1)),
                                 ('RoughMask', ue.LinearColor(.8,.2,0,0)),
                                 ('MetalMask', ue.LinearColor(0,0,0,0))]:
            assert edit.set_material_instance_vector_parameter_value(material, side+parameter, value)
    assert edit.set_material_instance_scalar_parameter_value(material, 'WearAmount', 0)
    edit.update_material_instance(material)
    assert db.save_loaded_asset(material)
    return material


def build():
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    level = levels.get_current_level()
    assert level.get_outermost().get_path_name() == MAP
    labels = {a.get_actor_label():a for a in actors.get_all_level_actors()
              if a.get_outer() == level}

    course = asset(PACK+'/Materials/MI_wall_01')
    form = asset(PACK+'/Materials/MI_wall_02')
    floor = asset(PACK+'/Materials/MI_floor_02')
    wall = cast_material('MI_CourseConcrete', course, floor, 540, 320, (.40,.49,.57))
    pier = cast_material('MI_FormConcrete', form, floor, 420, 320, (.60,.67,.71))
    dark = cast_material('MI_GraphiteConcrete', course, floor, 440, 320, (.20,.26,.32))
    old_structure = asset(FOUNDRY+'/MI_Foundry_Structure')
    old_concrete = asset(FOUNDRY+'/MI_Foundry_Concrete')

    for name, actor in labels.items():
        if not isinstance(actor, ue.StaticMeshActor) or actor.hidden:
            continue
        c = actor.static_mesh_component
        if not c.visible or not c.static_mesh:
            continue
        if name.startswith(('Block_', 'ArtBlock_', 'Blue_')):
            center, extent = actor.get_actor_bounds(False)
            if center.x-extent.x >= 0 and c.get_material(0) in (old_structure, old_concrete):
                c.modify()
                c.set_material(0, dark if center.z+extent.z <= 0 else wall)
        elif name.startswith('Induction_'):
            # Keep the receiver enamel, tread, safety paint and playable team markers.
            for i, slot in enumerate(c.static_mesh.static_materials):
                target = {'Graphite':dark, 'Stone':pier}.get(str(slot.material_slot_name))
                if target and c.get_material(i) != target:
                    c.modify()
                    c.set_material(i, target)

    def place(name, mesh_path, location, scale, yaw, folder):
        label = 'Induction_'+name
        mesh = asset(PACK+'/Meshes/'+mesh_path)
        actor = labels.get(label)
        if actor is None:
            actor = actors.spawn_actor_from_object(mesh, ue.Vector(*location))
            actor.set_actor_label(label)
        assert actor.get_outer() == level
        actor.modify()
        actor.set_actor_location(ue.Vector(*location), False, True)
        actor.set_actor_rotation(ue.Rotator(yaw=yaw), False)
        actor.set_actor_scale3d(ue.Vector(*scale))
        actor.set_folder_path('Induction/'+folder)
        c = actor.static_mesh_component
        c.modify()
        if c.static_mesh != mesh:
            c.set_static_mesh(mesh)
        c.set_collision_profile_name('NoCollision')
        actor.set_actor_enable_collision(False)
        return actor

    # The grille sits in the 6 m solid interval between the canyon and mid-hall apertures.
    place('CanyonIntake', 'High_wall/SM_wall_02', (4010,350,402), (1,.40,.84), 90, 'Exterior')
    # Recess the pier backs into the two solid sides of the 3 m landing exit.
    for suffix, x in [('West',3529),('East',3974)]:
        place('LandingPier'+suffix, 'Pilars/SM_pillar_02', (x,-2150,400),
              (.56,.48,.67), 0, 'Tower Route')
    # A closed access bay occupies the solid north wall of the mid hall.
    place('ServiceBay', 'Entrance/SM_entrance_02', (6190,1904,400),
          (1,.23,.96), 0, 'Mid Hall')
    shutter = place('ServiceBayShutter', 'Door/SM_door', (6190,1895,401),
                    (1,.60,.96), 0, 'Mid Hall')
    # Keep the unplayable service door subordinate to the actual team route markers.
    db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    door_name = 'MI_ServiceShutter'
    if db.does_asset_exist(SURFACES+'/'+door_name):
        finish = asset(SURFACES+'/'+door_name)
    else:
        finish = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            door_name, SURFACES, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    edit = ue.MaterialEditingLibrary
    edit.set_material_instance_parent(finish, asset(PACK+'/Materials/MI_door'))
    assert edit.set_material_instance_scalar_parameter_value(finish, 'Emission', 0)
    edit.update_material_instance(finish)
    assert db.save_loaded_asset(finish)
    shutter.static_mesh_component.set_material(0, finish)
    # One distant urban mass supplies scale alongside the excavated industrial skyline.
    tower = place('DistrictTower', 'Circular_tower/SM_circular_tower_02',
                  (23500,29000,-3200), (1.35,1.35,2.0), -22, 'Skyline')
    tower.static_mesh_component.set_cast_shadow(False)
    assert levels.save_current_level()


if __name__ == '__main__':
    build()
