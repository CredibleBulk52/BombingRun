# Places the base effects on Blue and their Red twins (turned 180 degrees about the arena centre).
#
#   fp = {}; exec(open(r'C:/Dev/BombingRun/Tools/Art/Effects/fx_place.py').read(), fp)
#   fp['place_arcs']()
import unreal

DIR = '/Game/BombingRun/Induction/Effects'
FOLDER = 'Prototype/Effects'
TAG = 'BaseFX'

# Antenna tips found by vertical traces on Induction_WestReceiver / Induction_EastReceiver.
WEST_TIP = (4780, -2615, 6432)
EAST_TIP = (4812, 2700, 5169)
ARC_BLUE = (0.10, 0.32, 1.0, 1.0)
ARC_RED = (1.0, 0.10, 0.04, 1.0)


def _mirror(p):
    return (-p[0], -p[1], p[2])


def _sub():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def clear(prefix):
    n = 0
    for a in _sub().get_all_level_actors():
        l = a.get_actor_label()
        if l.startswith(prefix) or l.startswith('Red_' + prefix):
            a.destroy_actor()
            n += 1
    return n


def _spawn(asset, label, loc, yaw, red, blue_label=None):
    ns = unreal.load_asset(DIR + '/' + asset)
    a = _sub().spawn_actor_from_object(ns, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    tags = [TAG]
    if red:
        tags += ['RedBase', 'RedOf=' + blue_label]
        a.set_folder_path('RedBase/' + FOLDER)
    else:
        a.set_folder_path(FOLDER)
    a.tags = tags
    return a


def place_arcs():
    clear('FX_AntennaArc')
    out = []
    for red in (False, True):
        start = _mirror(WEST_TIP) if red else WEST_TIP
        end = _mirror(EAST_TIP) if red else EAST_TIP
        label = ('Red_' if red else '') + 'FX_AntennaArc'
        a = _spawn('NS_BR_AntennaArc', label, start, 180 if red else 0, red, 'FX_AntennaArc')
        c = a.niagara_component
        c.set_variable_vec3('PositionTarget', unreal.Vector(*end))   # world space
        c.set_variable_linear_color('ArcColor', unreal.LinearColor(*(ARC_RED if red else ARC_BLUE)))
        out.append((label, start, end))
    return out


# Smoke stacks (Roof_StackA/B/C): centre and top of each visual stack, from its bounds. The source sits
# just inside the mouth. The whole gas sim scales with the actor (Engine.Owner.Scale), so the wider
# stack C gets a bigger plume without a second asset.
STACKS = [
    ('A', (6200, -1700), 3600, 1.35),
    ('B', (6200, 1800), 3300, 1.35),
    ('C', (8200, 4300), 3900, 1.6),
]
MOUTH_DROP = 320   # grid floor and source sit 3 m down inside the stack, so smoke wells up out of the mouth


def place_smoke():
    clear('FX_StackSmoke')
    out = []
    for red in (False, True):
        for name, (x, y), top, scale in STACKS:
            loc = (x, y, top - MOUTH_DROP)
            if red:
                loc = _mirror(loc)
            blue_label = 'FX_StackSmoke_' + name
            label = ('Red_' if red else '') + blue_label
            a = _spawn('NS_BR_StackSmoke', label, loc, 180 if red else 0, red, blue_label)
            a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
            out.append((label, loc, scale))
    return out
