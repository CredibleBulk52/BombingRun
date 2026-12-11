"""Shared helpers for the hand-placed art scripts in Tools/Art.

Every script places pieces for the BLUE base (world coordinates, as built). Each helper also
places the red copy, turned 180 degrees around the map centre. Kit pieces glow in team colour:
the kit's red light material stays on the red side and is swapped for a blue one on the blue side.
"""
import unreal

ART_MAP = '/Game/BombingRun/Maps/Lvl_BRGreybox_Art'
CLIFF = '/Game/SciFi_Cliff/Meshes/'
MECH = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'

# the kit's light material, and the team version that replaces it on the blue side
KIT_GLOW = '/Game/SciFi_Cliff/Materials/Tiled/MI_emissive'
BLUE_GLOW = '/Game/BombingRun/Materials/Art/MI_emissive_Blue'

# kit windows; the rule is that a window must show something interesting, so a piece placed
# with windows=False (the default) gets plain metal in place of the glass
KIT_WINDOW = '/Game/SciFi_Cliff/Materials/Tiled/MI_window'
WINDOW_FILL = '/Game/SciFi_Cliff/Materials/Tiled/MI_metal'

SIDES = (('B', 1), ('R', -1))

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
log = []
_area = {'prefix': 'ART_', 'folder': 'Art'}
_cache = {}


def begin(area):
    """Open the art level for editing and clear the earlier run of this area"""
    _area['prefix'] = 'ART_%s_' % area
    _area['folder'] = 'Art/%s' % area
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    linked = any(s.get_outer() and ART_MAP in s.get_outer().get_path_name()
                 for s in unreal.EditorLevelUtils.get_levels(world))
    if not linked:
        if unreal.EditorAssetLibrary.does_asset_exist(ART_MAP):
            unreal.EditorLevelUtils.add_level_to_world(world, ART_MAP, unreal.LevelStreamingAlwaysLoaded)
            log.append('linked the art level')
        else:
            unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, ART_MAP, False)
            log.append('created the art level')
    les.set_current_level_by_name(ART_MAP.split('/')[-1])
    gone = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(_area['prefix']):
            eas.destroy_actor(a)
            gone += 1
    log.append('%s: cleared %d' % (area, gone))


def finish():
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log.append('saved')
    print('; '.join(log))


def asset(path):
    if path not in _cache:
        _cache[path] = unreal.load_asset(path)
        if not _cache[path]:
            raise RuntimeError('missing ' + path)
    return _cache[path]


def _name(a, side, name):
    a.set_actor_label('%s%s_%s' % (_area['prefix'], side, name))
    a.set_folder_path(_area['folder'])


def place(name, path, loc, yaw=0.0, scale=(1, 1, 1), collide=True, pitch=0.0, roll=0.0, windows=False):
    """One piece at loc (blue base), plus its turned copy at the red base.
    windows=True keeps the kit glass: only when there is something worth seeing behind it."""
    m = asset(path)
    kit_glow = asset(KIT_GLOW).get_path_name()
    kit_window = asset(KIT_WINDOW).get_path_name()
    for side, sign in SIDES:
        l = unreal.Vector(loc[0] * sign, loc[1] * sign, loc[2])
        a = eas.spawn_actor_from_object(m, l, unreal.Rotator(roll, pitch, yaw + (0 if sign > 0 else 180)))
        _name(a, side, name)
        a.set_actor_scale3d(unreal.Vector(*scale))
        smc = a.static_mesh_component
        smc.set_mobility(unreal.ComponentMobility.STATIC)
        if not collide:
            smc.set_collision_profile_name('NoCollision')
        for i, sm in enumerate(m.static_materials):
            mi = sm.material_interface
            if not mi:
                continue
            if side == 'B' and mi.get_path_name() == kit_glow:
                smc.set_material(i, asset(BLUE_GLOW))
            elif not windows and mi.get_path_name() == kit_window:
                smc.set_material(i, asset(WINDOW_FILL))


def light(name, loc, intensity=5000.0, radius=1000.0, color=(1.0, 0.62, 0.32), team=False):
    """A point light; team=True makes it blue at the blue base and red at the red base"""
    for side, sign in SIDES:
        c3 = color
        if team:
            c3 = (0.25, 0.5, 1.0) if side == 'B' else (1.0, 0.2, 0.15)
        a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(loc[0] * sign, loc[1] * sign, loc[2]))
        _name(a, side, name)
        c = a.point_light_component
        c.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
        c.set_editor_property('intensity', intensity)
        c.set_editor_property('attenuation_radius', radius)
        c.set_editor_property('light_color', unreal.Color(int(c3[2] * 255), int(c3[1] * 255), int(c3[0] * 255), 255))
        c.set_editor_property('cast_shadows', False)


TEAM_COLOR = {'B': (0.05, 0.35, 1.0), 'R': (1.0, 0.06, 0.04)}


def glow(name, center, size, color=(1.0, 0.32, 0.04), team=False):
    """A glowing box (molten channel, light strip) centred on center, size in cm.
    team=True glows blue at the blue base and red at the red base."""
    cls = unreal.load_class(None, '/Script/BombingRun.BRGlowBox')
    for side, sign in SIDES:
        if team:
            color = TEAM_COLOR[side]
        a = eas.spawn_actor_from_class(cls, unreal.Vector(center[0] * sign, center[1] * sign, center[2]))
        _name(a, side, name)
        a.set_editor_property('color', unreal.LinearColor(*color, 1.0))
        a.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
        # moving it reruns its construction, which applies the colour
        a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, 0.01), False, False)


# a wall face to clad: which way it faces, and how a piece placed on it is turned.
# Pieces like SM_wall_01 have their pivot at one end of the back, run along local +X, and face local +Y.
_FACING = {
    '+Y': (0, (1, 0)),     # yaw, direction local X runs in world (x, y)
    '-Y': (180, (-1, 0)),
    '+X': (-90, (0, -1)),
    '-X': (90, (0, 1)),
}


def clad(name, facing, plane, u0, u1, z0, z1, pieces, module=480.0, row=400.0, collide=True):
    """Cover a rectangle of wall with rows of wall pieces, back flush on the wall face.
    facing: '+X', '-X', '+Y' or '-Y' (the way the face looks); plane: the face's X or Y;
    u0..u1: the face's extent along the other axis; z0..z1: bottom and top.
    pieces: list of mesh paths, used in turn (offset each row so the joints stagger in look)."""
    yaw, (dx, dy) = _FACING[facing]
    n = max(1, round((u1 - u0) / module))
    rows = max(1, round((z1 - z0) / row))
    w = (u1 - u0) / n
    h = (z1 - z0) / rows
    for r in range(rows):
        for i in range(n):
            # the piece's pivot sits at the end where its local X starts
            start = u0 + i * w if (dx + dy) > 0 else u0 + (i + 1) * w
            path = pieces[(i + r * 2) % len(pieces)]
            back = -asset(path).get_bounding_box().min.y     # push double-sided pieces out so the back sits on the wall
            nx, ny = (-dy, dx)                                # the way the face looks
            loc = (plane + nx * back, start) if facing in ('+X', '-X') else (start, plane + ny * back)
            place('%s_%d_%d' % (name, r, i), path, (loc[0], loc[1], z0 + r * h), yaw,
                  (w / 479.0, 1, h / 400.0), collide)
