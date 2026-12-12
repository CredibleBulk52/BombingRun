"""Asset audition workshop for Induction.

Builds a separate level, /Game/BombingRun/Maps/Induction_Studies/Lvl_BRAssetWorkshop, that the arena never loads.
It holds small architectural studies under one fixed daylight, so marketplace meshes and
materials can be judged next to Induction's own concrete and steel. Nothing in the arena levels
or the asset packs is changed: pieces are only placed, and materials are only set on the placed
copies.

Run inside the editor (not in Play):  runpy.run_path(r'C:/Dev/BombingRun/Tools/Art/audition_workshop.py')
Running it again rebuilds every study from scratch.

Layout: studies stand in a row along X, 40 m apart, each built around its own origin
(local X -1200..1200 across the front, local Y 0..+1600 going back). The front faces -Y and the sun
comes from the front left, so every study is lit the same way.
"""
import math

import unreal as ue

MAP = '/Game/BombingRun/Maps/Induction_Studies/Lvl_BRAssetWorkshop'
SPACING = 4000.0

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)

# ---- asset paths -------------------------------------------------------------------------------
IND = '/Game/BombingRun/Induction/'
MAT = {
    'Form': IND + 'Surfaces/MI_FormConcrete',          # Induction board-formed concrete
    'Graphite': IND + 'Surfaces/MI_GraphiteConcrete',  # dark concrete
    'Course': IND + 'Surfaces/MI_CourseConcrete',      # paving
    'Cast': IND + 'Surfaces/MI_RelayCast',             # cast concrete with lift joints and tie holes
    'Ink': IND + 'Materials/MI_Ink',                   # charcoal steel
    'Cobalt': IND + 'Materials/MI_Cobalt',             # blue team accent
    'Bone': IND + 'Materials/MI_Bone',
    'Brass': IND + 'Materials/MI_Brass',
    'Lamp': IND + 'Materials/MI_Lamp',
    'Heat': IND + 'Materials/MI_Heat',
    'FTrim': '/Game/BombingRun/Materials/Foundry/MI_Foundry_Trim',
    'FTread': '/Game/BombingRun/Materials/Foundry/MI_Foundry_Tread',
}
BC = '/Game/SF_Brutalist_city/'
MB = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
CL = '/Game/SciFi_Cliff/Meshes/'
GR = '/Game/Metal_Grille_Materials/'
CUBE = '/Engine/BasicShapes/Cube'

_cache = {}
log = []


def asset(path):
    if path not in _cache:
        a = ue.load_asset(path)
        if not a:
            raise RuntimeError('missing ' + path)
        _cache[path] = a
    return _cache[path]


def mat(key):
    return asset(MAT[key]) if key in MAT else asset(key)


# ---- placing -----------------------------------------------------------------------------------
class Study:
    """A study's local frame: X across, Y back from the front line, Z up from the ground"""

    def __init__(self, index, title, folder):
        self.ox = index * SPACING
        self.title = title
        self.folder = 'Workshop/' + folder
        self.n = 0

    def _tag(self, a, name):
        self.n += 1
        a.set_actor_label('%s_%02d_%s' % (self.folder.split('/')[-1], self.n, name))
        a.set_folder_path(self.folder)

    def box(self, name, m, x0, y0, z0, x1, y1, z1):
        """A plain block of our own geometry, in local coordinates"""
        c = ue.Vector(self.ox + (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        a = eas.spawn_actor_from_object(asset(CUBE), c, ue.Rotator(0, 0, 0))
        a.set_actor_scale3d(ue.Vector(abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))
        a.static_mesh_component.set_material(0, mat(m))
        self._tag(a, name)
        return a

    def piece(self, name, path, x, y, z, yaw=0.0, scale=(1, 1, 1), mats=None, anchor='base',
              pitch=0.0, roll=0.0):
        """A kit mesh. anchor='base': its footprint centre at (x, y) and its underside on z.
        anchor='back': for wall pieces whose detail faces local +Y; turned by yaw, the back (local
        min Y) lies on the plane y, centred on x, underside at z. anchor='pivot': the mesh's own pivot.
        mats: {slot index: material key} set on this copy only."""
        m = asset(path)
        b = m.get_bounding_box()
        sx, sy, sz = scale
        r = math.radians(yaw)
        cx, cy = (b.min.x + b.max.x) / 2 * sx, (b.min.y + b.max.y) / 2 * sy

        def turn(px, py):
            return px * math.cos(r) - py * math.sin(r), px * math.sin(r) + py * math.cos(r)

        if anchor == 'pivot':
            loc = ue.Vector(self.ox + x, y, z)
        elif anchor == 'back':
            # the piece's local -Y face goes to the plane; its X centre to x
            ux, uy = turn(cx, b.min.y * sy)
            loc = ue.Vector(self.ox + x - ux, y - uy, z - b.min.z * sz)
        else:
            ux, uy = turn(cx, cy)
            loc = ue.Vector(self.ox + x - ux, y - uy, z - b.min.z * sz)
        a = eas.spawn_actor_from_object(m, loc, ue.Rotator(roll, pitch, yaw))
        a.set_actor_scale3d(ue.Vector(sx, sy, sz))
        smc = a.static_mesh_component
        smc.set_mobility(ue.ComponentMobility.STATIC)
        for slot, key in (mats or {}).items():
            smc.set_material(slot, mat(key))
        self._tag(a, name)
        return a

    def light(self, name, x, y, z, intensity=3000.0, radius=900.0, color=(255, 214, 170)):
        a = eas.spawn_actor_from_class(ue.PointLight, ue.Vector(self.ox + x, y, z))
        c = a.point_light_component
        c.set_editor_property('intensity_units', ue.LightUnits.UNITLESS)
        c.set_editor_property('intensity', intensity)
        c.set_editor_property('attenuation_radius', radius)
        c.set_editor_property('light_color', ue.Color(color[2], color[1], color[0], 255))
        c.set_editor_property('cast_shadows', False)
        self._tag(a, name)

    def label(self, text, x=1150, y=-300, z=20, size=45):
        """An upright caption in front of the study, reading left to right from the front (from +X towards -X)"""
        a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(self.ox + x, y, z), ue.Rotator(0, 0, -90))
        t = a.text_render
        t.set_editor_property('text', text)
        t.set_editor_property('world_size', size)
        t.set_editor_property('horizontal_alignment', ue.HorizTextAligment.EHTA_LEFT)
        t.set_editor_property('text_render_color', ue.Color(40, 40, 40, 255))
        self._tag(a, 'Label')


# ---- level and lighting ------------------------------------------------------------------------
def open_workshop():
    if ue.EditorAssetLibrary.does_asset_exist(MAP):
        les.load_level(MAP)
        for a in eas.get_all_level_actors():
            eas.destroy_actor(a)
        log.append('reopened and cleared the workshop')
    else:
        les.new_level(MAP)
        log.append('created the workshop level')


def daylight():
    """One fixed daylight for every study: low enough to rake across relief, from the front left"""
    sun = eas.spawn_actor_from_class(ue.DirectionalLight, ue.Vector(0, 0, 3000), ue.Rotator(0, -34, 122))
    c = sun.light_component
    c.set_editor_property('intensity', 7.5)
    c.set_editor_property('light_color', ue.Color(238, 246, 255, 255))
    c.set_editor_property('atmosphere_sun_light', True)
    sun.set_actor_label('Workshop_Sun'); sun.set_folder_path('Workshop/Lighting')

    atmo = eas.spawn_actor_from_class(ue.SkyAtmosphere, ue.Vector(0, 0, 0))
    atmo.set_actor_label('Workshop_Atmosphere'); atmo.set_folder_path('Workshop/Lighting')

    sky = eas.spawn_actor_from_class(ue.SkyLight, ue.Vector(0, 0, 500))
    s = sky.get_component_by_class(ue.SkyLightComponent)
    s.set_editor_property('real_time_capture', True)
    s.set_editor_property('intensity', 0.8)
    sky.set_actor_label('Workshop_SkyLight'); sky.set_folder_path('Workshop/Lighting')

    fog = eas.spawn_actor_from_class(ue.ExponentialHeightFog, ue.Vector(0, 0, -500))
    f = fog.get_component_by_class(ue.ExponentialHeightFogComponent)
    f.set_editor_property('fog_density', 0.008)
    f.set_editor_property('fog_height_falloff', 0.05)
    fog.set_actor_label('Workshop_Haze'); fog.set_folder_path('Workshop/Lighting')

    pp = eas.spawn_actor_from_class(ue.PostProcessVolume, ue.Vector(0, 0, 0))
    pp.set_editor_property('unbound', True)
    pp.set_actor_label('Workshop_PostProcess'); pp.set_folder_path('Workshop/Lighting')

    dome = ue.load_asset(IND + 'Sky/SM_OrbitalSky')
    if dome:
        d = eas.spawn_actor_from_object(dome, ue.Vector(0, 0, 0))
        d.static_mesh_component.set_collision_profile_name('NoCollision')
        d.static_mesh_component.set_cast_shadow(False)
        d.set_actor_label('Workshop_OrbitalSky'); d.set_folder_path('Workshop/Lighting')

    # one long paved ground under everything, and a human-height reference post at each study
    g = eas.spawn_actor_from_object(asset(CUBE), ue.Vector(SPACING * 3.5, 500, -50), ue.Rotator(0, 0, 0))
    g.set_actor_scale3d(ue.Vector(SPACING * 9 / 100, 60, 1))
    g.static_mesh_component.set_material(0, mat('Course'))
    g.set_actor_label('Workshop_Ground'); g.set_folder_path('Workshop/Lighting')


# ---- the studies -------------------------------------------------------------------------------
def study_wall(s):
    """Mechanical wall assembly: a deep concrete frame with a recessed bay of machine panels"""
    s.label('01  MECHANICAL WALL ASSEMBLY   concrete frame + MB WALL_07 / 08 / 09 panels + steel header')
    # the frame: piers, lintel, sill and back wall, 60 cm recess
    s.box('PierL', 'Cast', -1150, 0, 0, -520, 900, 1050)
    s.box('PierR', 'Cast', 520, 0, 0, 1150, 900, 1050)
    s.box('Lintel', 'Cast', -520, 0, 820, 520, 900, 1050)
    s.box('Sill', 'Graphite', -520, 0, 0, 520, 600, 40)
    s.box('Back', 'Graphite', -520, 640, 40, 520, 900, 820)
    s.box('Cornice', 'Ink', -1200, -40, 1050, 1200, 940, 1090)
    # machine panels inside the recess, backs on the back wall (y 640), detail facing out
    panels = [MB + 'SRTUCTURE/WALL/SM_WALL_07', MB + 'SRTUCTURE/WALL/SM_WALL_08_DISPLAY',
              MB + 'SRTUCTURE/WALL/SM_WALL_09', MB + 'SRTUCTURE/WALL/SM_WALL_07']
    for i, p in enumerate(panels):
        col, row = i % 2, i // 2
        s.piece('Panel_%d' % i, p, -260 + col * 520, 640, 40 + row * 390, 180, (1.3, 1.0, 0.975), anchor='back')
    # steel header under the lintel and a drop of conduit
    s.piece('Header', MB + 'PROP/OTHERS/SM_STEEL_01', 0, 40, 750, 0, (2.1, 1.4, 1.4))
    s.piece('Conduit', CL + 'Pipes/SM_pipe_02', -470, 120, 0, 90, (0.7, 1.7, 0.7), anchor='base')
    s.piece('Box', MB + 'PROP/MACHINE/SM_ELECTRIC_BOX_01_CLOSE', -830, 0, 420, 180, (1.4, 1.4, 1.4), anchor='back')
    s.piece('LampL', MB + 'PROP/LAMP/SM_LAMP_03', -400, 80, 780, 0, (1, 1, 1))
    s.light('Bay', 0, 250, 700, 2500, 700, (190, 220, 255))
    # comparison: the Brutalist City high wall as it comes, to the right
    s.piece('BrutalistHighWall', BC + 'Meshes/High_wall/SM_wall_03', 1750, 0, 0, 180, (1, 1, 1), anchor='back')


def study_supports(s):
    """Structural supports and trims: a concrete deck on columns, steel beams, edge trims"""
    s.label('02  SUPPORTS + TRIMS   BC pillars, MB steel beams + FRAME_05 edge, CL detail ribs')
    s.box('Deck', 'Graphite', -1150, 0, 520, 1150, 900, 620)
    s.box('DeckLip', 'Ink', -1150, -10, 600, 1150, 20, 640)
    for i, x in enumerate([-900, 0, 900]):
        s.piece('Column_%d' % i, BC + 'Meshes/Pilars/SM_pillar_01', x, 450, 0, 0, (1.4, 1.4, 1.37))
    for j, y in enumerate([150, 750]):
        s.piece('Beam_%d' % j, MB + 'PROP/OTHERS/SM_STEEL_01', 0, y, 470, 0, (4.6, 1.5, 1.0))
    for i, x in enumerate([-600, 600]):
        s.piece('EdgeTrim_%d' % i, MB + 'SRTUCTURE/DOOR_FRAME/SM_FRAME_05', x, 30, 640, 0, (0.72, 0.6, 0.7))
    for i, x in enumerate([-450, 450]):
        s.piece('Bracket_%d' % i, MB + 'PROP/BRACKET/SM_CEILING_BRACKET', x, 450, 470, 0, (1.5, 1.5, 1.5))
    s.piece('LampPost', BC + 'Meshes/Lamp/SM_vertical_lamp_01', -1050, 80, 0, 0, (1, 1, 1))
    # comparison row beside it: other columns as they come
    s.piece('PillarB', BC + 'Meshes/Pilars/SM_pillar_02', 1550, 300, 0)
    s.piece('PillarC', BC + 'Meshes/Pilars/SM_pillar_03', 1900, 300, 0)
    s.piece('PostMB', MB + 'SRTUCTURE/DOOR_FRAME/SM_FEAME_03', 2200, 300, 0)
    s.piece('RibCL', CL + 'Details/SM_detail_02', 1550, 900, 0, 180, (1, 1, 1))


def study_machinery(s):
    """Industrial machinery and cover at player height"""
    s.label('03  MACHINERY + COVER   MB generator, jack, console, barrels; CL crates; concrete cover blocks')
    s.box('Pad', 'Graphite', -1150, 0, 0, 1150, 1400, 15)
    s.box('CoverBlock', 'Form', 250, 900, 15, 950, 1150, 135)
    s.box('CoverCap', 'FTrim', 240, 890, 135, 960, 1160, 150)
    s.piece('Generator', MB + 'PROP/MACHINE/SM_POWER_GENERATOR_01', -650, 500, 15, 90)
    s.piece('Jack', MB + 'PROP/MACHINE/SM_JACK_BODY', 0, 1100, 15, 0)
    s.piece('Console', MB + 'PROP/COMPUTER/SM_COMPUTER_01', -650, 1100, 15, 0)
    s.piece('Crates', CL + 'Crates/SM_crate_group_01', 400, 350, 15, 20)
    s.piece('Crate', CL + 'Crates/SM_crate_01', 850, 450, 15, -10)
    for i, (x, p) in enumerate([(-150, 'SM_BARREL_01'), (-40, 'SM_BARREL_02'), (-110, 'SM_BARREL_03')]):
        s.piece('Barrel_%d' % i, MB + 'PROP/BARREL/' + p, x, 250 + i * 90, 15)
    s.piece('Stand', MB + 'PROP/MACHINE/SM_MECHE_STAND_01', -1000, 1300, 15, 0)


def study_cooling(s):
    """Cooling and ventilation: a concrete plant plinth with drums, louvres and pipe runs"""
    s.label('04  COOLING + VENTILATION   CL circular modules + pipes, BC vents + pipes, on a concrete plinth')
    s.box('Plinth', 'Cast', -1150, 400, 0, 1150, 1500, 450)
    s.box('PlinthCap', 'Ink', -1170, 380, 450, 1170, 1520, 480)
    # louvre band across the plinth front: BC vents in a recessed strip
    s.box('LouvreRecess', 'Ink', -900, 380, 120, 900, 420, 330)
    for i in range(6):
        s.piece('Vent_%d' % i, BC + 'Meshes/Vent/SM_vent', -750 + i * 300, 380, 130, 180, (4.2, 2, 4.2), anchor='back')
    # two cooling drums on top
    s.piece('DrumL', CL + 'Circular_module/SM_circular_module_04', -550, 950, 480, 0, (0.8, 1.4, 0.75))
    s.piece('DrumR', CL + 'Circular_module/SM_circular_module_04', 450, 950, 480, 0, (0.8, 1.4, 0.75))
    # pipe run across the top front and a drop to the ground
    s.piece('PipeRun', CL + 'Pipes/SM_pipe_10', 0, 330, 380, 0, (1.4, 1, 0.6))
    s.piece('Elbow', CL + 'Pipes/SM_pipe_angle', 1050, 300, 0, 0)
    s.piece('Stack', BC + 'Meshes/Pilars/SM_ciruclar_decoration', 1450, 900, 0, 0)
    s.piece('BCPipe', BC + 'Meshes/Pipe/SM_pipe_07', -1350, 700, 0, 0)


def study_doors(s):
    """Doors and bulkheads set into one concrete wall"""
    s.label('05  DOORS + BULKHEADS   MB door frame + leaves, BC door frame, MB bulkhead FRAME_03')
    t = 300.0          # wall thickness
    y0 = 300.0         # wall front face
    # wall segments around three openings (A at x -800, 300 wide; B at x 0, 500; C at x 850, 500)
    segs = [(-1300, -950), (-650, -250), (250, 600), (1100, 1300)]
    for i, (a, b) in enumerate(segs):
        s.box('Wall_%d' % i, 'Form', a, y0, 0, b, y0 + t, 900)
    for i, (a, b, top) in enumerate([(-950, -650, 300), (-250, 250, 350), (600, 1100, 450)]):
        s.box('Over_%d' % i, 'Form', a, y0, top, b, y0 + t, 900)
    s.box('Coping', 'Ink', -1320, y0 - 20, 900, 1320, y0 + t + 20, 940)
    # dim rooms behind each opening, with a lamp, so the openings read as real passages
    for i, x in enumerate([-800, 0, 850]):
        s.box('Room_%d' % i, 'Graphite', x - 400, y0 + t, 0, x + 400, y0 + t + 600, 10)
        s.box('RoomBack_%d' % i, 'Ink', x - 400, y0 + t + 600, 0, x + 400, y0 + t + 620, 600)
        s.light('Room_%d' % i, x, y0 + t + 300, 280, 1500, 600, (180, 210, 255))
    # A: MB double door in its outside frame
    s.piece('FrameA', MB + 'SRTUCTURE/DOOR_FRAME/SM_DOOR_FRAME_01_OUTSIDE', -800, y0, 0, 180, (1, 1, 1), anchor='back')
    s.piece('LeafA_L', MB + 'SRTUCTURE/DOOR_FRAME/SM_DOOR_01_LEFT', -875, y0 + 30, 0, 180)
    s.piece('LeafA_R', MB + 'SRTUCTURE/DOOR_FRAME/SM_DOOR_01_RIGHT', -725, y0 + 30, 0, 180)
    # B: Brutalist City door frame, door left open
    s.piece('FrameB', BC + 'Meshes/Door/SM_door_frame', 0, y0, 0, 180, (0.8, 1, 1), anchor='back')
    # C: MB heavy bulkhead frame with its sliding door
    s.piece('FrameC', MB + 'SRTUCTURE/DOOR_FRAME/SM_DOOR_FRAME_03', 850, y0, 0, 180, (0.8, 1, 1), anchor='back')


def study_walkways(s):
    """Flooring and elevated walkways"""
    s.label('06  FLOORS + WALKWAYS   CL bridge deck on steel + concrete piers, grille, MB floor plates, CL stairs')
    # piers and beams holding a 4 m high walkway
    for i, x in enumerate([-1000, 0, 1000]):
        s.box('Pier_%d' % i, 'Cast', x - 60, 500, 0, x + 60, 900, 400)
    for j, y in enumerate([520, 880]):
        s.piece('Beam_%d' % j, MB + 'PROP/OTHERS/SM_STEEL_01', 0, y, 350, 0, (4.6, 1.2, 1.0))
    for i, x in enumerate([-690, 0, 690]):
        s.piece('Deck_%d' % i, CL + 'Floors/SM_bridge_01', x, 700, 400, 0, (1, 0.72, 1))
    for i in range(14):
        s.piece('Rail_%d' % i, CL + 'Fence/SM_fence', -1080 + i * 155, 500, 549, 0, (1, 1, 1.15), anchor='pivot')
    s.piece('Stairs', CL + 'Stairs/SM_stairs_01', 1400, 700, 0, 0, (1, 1, 549 / 680.0))
    # ground: a grille over a dark trench, MB floor plates, a BC paving strip
    s.box('Trench', 'Ink', -1150, 0, -60, -350, 400, -59)
    for i in range(4):
        for j in range(2):
            s.piece('Grille_%d_%d' % (i, j), GR + 'Mesh/SM_Metal_Grille_3', -1050 + i * 200, 100 + j * 200, 0, 0, (1, 1, 1), anchor='pivot')
    for i, x in enumerate([-150, 150]):
        s.piece('Plate_%d' % i, MB + 'SRTUCTURE/FLOOR/SM_FLOOR_05', x, 200, 0)
    # floor_600_180 imports at city-block scale (600 x 180 m) and shadowed the whole workshop - left out
    #    s.piece('Paving', BC + 'Meshes/Floor/SM_floor_600_180', 750, 200, 0)


def study_materials(s):
    """Material board: the same block in each candidate surface"""
    s.label('07  MATERIALS   Induction | BC walls | MB metals | CL kit | grille | MetalMat')
    board = [
        ('IND Form', 'Form'), ('IND Cast', 'Cast'), ('IND Graphite', 'Graphite'), ('IND Ink', 'Ink'),
        ('BC wall_01', BC + 'Materials/MI_wall_01'), ('BC wall_02', BC + 'Materials/MI_wall_02'),
        ('BC wall_03', BC + 'Materials/MI_wall_03'), ('BC wall_04', BC + 'Materials/MI_wall_04'),
        ('BC trim_01', BC + 'Materials/MI_trim_01'), ('MB Metal_01', '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_01'),
        ('MB Metal_05', '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_05'), ('MB Metal_09', '/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_09'),
        ('CL metal', '/Game/SciFi_Cliff/Materials/Tiled/MI_metal'), ('CL trim', '/Game/SciFi_Cliff/Materials/Tiled/MI_trim'),
        ('CL floor', '/Game/SciFi_Cliff/Materials/Tiled/MI_floor'), ('Grille 3', GR + 'Materials/M_Metal_Grille_3'),
        ('MetalMat 2', '/Game/MetalMat/Materials/MI_MetallMat_Inst2'), ('MetalMat 6', '/Game/MetalMat/Materials/MI_MetallMat_Inst6'),
    ]
    for i, (name, key) in enumerate(board):
        col, row = i % 9, i // 9
        x = -1200 + col * 300
        y = 200 + row * 450
        MAT.setdefault(key, key)
        s.box('Swatch_' + name.replace(' ', '_'), key, x - 110, y, 0, x + 110, y + 220, 220)
        s.label(name, x + 110, y - 10, 225, 22)


STUDIES = [
    (study_wall, 'MechanicalWall'),
    (study_supports, 'Supports'),
    (study_machinery, 'Machinery'),
    (study_cooling, 'Cooling'),
    (study_doors, 'Doors'),
    (study_walkways, 'Walkways'),
    (study_materials, 'Materials'),
]


def build():
    open_workshop()
    daylight()
    for i, (fn, folder) in enumerate(STUDIES):
        s = Study(i, folder, folder)
        try:
            fn(s)
            log.append('%s: %d actors' % (folder, s.n))
        except Exception as e:  # keep going: one missing asset should not lose the other studies
            log.append('%s: FAILED %s' % (folder, e))
    les.save_current_level()
    log.append('saved ' + MAP)
    return '; '.join(log)


RESULT = build()
print(RESULT)
