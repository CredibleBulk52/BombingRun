"""Hand-placed art for the entrance canyon (both bases).

Run inside the Unreal editor with Lvl_BRGreybox open. It puts everything into the art level
Lvl_BRGreybox_Art (made on first run), which the layout builder links but never rewrites.
Running it again replaces only the actors labelled ART_Canyon_*.

Coordinates are the BLUE base as built in the world (already stretched). The red base gets the
same pieces turned 180 degrees around the centre.

Canyon facts (from Saved/BRArenaLayout.csv): floor Z 0, open corridor X 2300..4000, Y -300..300.
South wall face Y -300, 9 m tall. North wall face Y +300, 4 m tall (a walkable platform on top).
Central door at X 4000: opening Y -300..300, Z 0..700. The builder hides the blocks in
X 2300..4000, Y -500..500, Z 0..900, so the art here IS the visible wall.
"""
import unreal

ART_MAP = '/Game/BombingRun/Maps/Lvl_BRGreybox_Art'
PREFIX = 'ART_Canyon_'
FOLDER = 'Art/Canyon'

CLIFF = '/Game/SciFi_Cliff/Meshes/'
MECH = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
log = []


def art_level():
    """The art level, made and linked on first use; returns its streaming entry"""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for s in unreal.EditorLevelUtils.get_levels(world):
        if s.get_outer() and ART_MAP in s.get_outer().get_path_name():
            return s
    if unreal.EditorAssetLibrary.does_asset_exist(ART_MAP):
        streaming = unreal.EditorLevelUtils.add_level_to_world(world, ART_MAP, unreal.LevelStreamingAlwaysLoaded)
        log.append('linked existing art level')
        return streaming.get_loaded_level()
    streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, ART_MAP, False)
    log.append('created art level')
    return streaming.get_loaded_level()


def mesh(path):
    m = unreal.load_asset(path)
    if not m:
        raise RuntimeError('missing ' + path)
    return m


def place(name, m, loc, yaw=0.0, scale=(1, 1, 1), collide=True):
    """One piece on the blue side and its turned copy on the red side"""
    for side, sign in (('B', 1), ('R', -1)):
        l = unreal.Vector(loc[0] * sign, loc[1] * sign, loc[2])
        a = eas.spawn_actor_from_object(m, l, unreal.Rotator(0, 0, yaw + (0 if sign > 0 else 180)))
        a.set_actor_label('%s%s_%s' % (PREFIX, side, name))
        a.set_folder_path(FOLDER)
        a.set_actor_scale3d(unreal.Vector(*scale))
        smc = a.static_mesh_component
        smc.set_mobility(unreal.ComponentMobility.STATIC)
        if not collide:
            smc.set_collision_profile_name('NoCollision')


def light(name, loc, intensity=6000.0, radius=1000.0, color=(1.0, 0.62, 0.32)):
    for side, sign in (('B', 1), ('R', -1)):
        a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(loc[0] * sign, loc[1] * sign, loc[2]))
        a.set_actor_label('%s%s_%s' % (PREFIX, side, name))
        a.set_folder_path(FOLDER)
        c = a.point_light_component
        c.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
        c.set_editor_property('intensity', intensity)
        c.set_editor_property('attenuation_radius', radius)
        c.set_editor_property('light_color', unreal.Color(int(color[2] * 255), int(color[1] * 255), int(color[0] * 255), 255))
        c.set_editor_property('cast_shadows', False)


def glow(name, center, size, color=(1.0, 0.32, 0.04)):
    cls = unreal.load_class(None, '/Script/BombingRun.BRGlowBox')
    for side, sign in (('B', 1), ('R', -1)):
        a = eas.spawn_actor_from_class(cls, unreal.Vector(center[0] * sign, center[1] * sign, center[2]))
        a.set_actor_label('%s%s_%s' % (PREFIX, side, name))
        a.set_folder_path(FOLDER)
        a.set_editor_property('color', unreal.LinearColor(*color, 1.0))
        a.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
        a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, 0.01), False, False)  # moving it reruns its construction, which applies the colour


level = art_level()
les.set_current_level_by_name('Lvl_BRGreybox_Art')

# clear the previous run
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(PREFIX):
        eas.destroy_actor(a)

X0, X1 = 2300.0, 4000.0
RUN = X1 - X0
MOD = RUN / 4.0                 # four wall modules along the canyon
SX = MOD / 479.0

# --- south wall: two rows of chunky Cliff Base wall blocks, 9 m in all ---
lower = ['SM_wall_02', 'SM_wall_04', 'SM_wall_02', 'SM_wall_04']
upper = ['SM_wall_04', 'SM_wall_03', 'SM_wall_04', 'SM_wall_02']
for i in range(4):
    x = X0 + i * MOD
    place('SouthLow_%d' % i, mesh(CLIFF + 'Walls/' + lower[i]), (x, -400, 0), 0, (SX, 1, 1.125))
    place('SouthHigh_%d' % i, mesh(CLIFF + 'Walls/' + upper[i]), (x, -400, 450), 0, (SX, 1, 1.125))

# --- north wall: one row, 4 m, turned to face the canyon ---
north = ['SM_wall_04', 'SM_wall_02', 'SM_wall_03', 'SM_wall_04']
for i in range(4):
    x = X0 + (i + 1) * MOD      # turned 180, the pivot end is on the far side
    place('North_%d' % i, mesh(CLIFF + 'Walls/' + north[i]), (x, 400, 0), 180, (SX, 1, 1.0))

# --- tall columns where the wall modules meet break up the long run ---
for i, x in enumerate([X0 + MOD, X0 + 3 * MOD]):
    place('Column_%d' % i, mesh(CLIFF + 'Details/SM_detail_02'), (x, -300, 0), 0, (1, 1, 1.38))

# --- a big pipe run along the top of the south wall, against the sky ---
place('TopPipe', mesh(CLIFF + 'Pipes/SM_pipe_10'), ((X0 + X1) / 2, -440, 900), 0, (RUN / 1570.0, 1, 1), collide=False)

# --- a crane arm hanging off the upper south wall ---
place('CraneArm', mesh(MECH + 'PROP/MACHINE/SM_MECHA_ARM_01'), (X0 + 2.5 * MOD, -300, 880), 0, (1.6, 1.6, 1.6), collide=False)

# --- the central door: posts and a heavy lintel ---
for i, y in enumerate([-280, 280]):
    place('DoorPost_%d' % i, mesh(MECH + 'SRTUCTURE/DOOR_FRAME/SM_FEAME_03'), (3970, y, 0), 90 if y < 0 else -90, (1.2, 1, 1.8), collide=False)
place('DoorLintel', mesh(MECH + 'SRTUCTURE/DOOR_FRAME/SM_FRAME_05'), (3960, 0, 735), 90, (0.8, 1, 1.2), collide=False)

# --- floor: detailed plates down the middle ---
for ix in range(6):
    for iy in range(2):
        place('Floor_%d_%d' % (ix, iy), mesh(MECH + 'SRTUCTURE/FLOOR/SM_FLOOR_09'),
              (X0 + 150 + ix * 300, -150 + iy * 300, -22), 0, (1, 1, 1), collide=False)

# --- molten glow channels along both wall bases, and warm light ---
glow('ChannelS', ((X0 + X1) / 2, -285, 3), (RUN, 18, 6))
glow('ChannelN', ((X0 + X1) / 2, 285, 3), (RUN, 18, 6))
for i, x in enumerate([2650, 3150, 3700]):
    light('Warm_%d' % i, (x, 0, 300), 5000.0, 900.0)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
log.append('placed canyon art and saved')
print('; '.join(log))
