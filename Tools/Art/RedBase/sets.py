"""Which actors make up the blue base (copied to red) and which red actors are the obsolete base (removed).
Shared by plan (offline) and build (in editor). Works on the inventory rows or live actors via (label, folder, bounds)."""
BASE_PREFIXES = ('Blockout/', 'Gameplay', 'Induction/', 'Prototype/BlueFidelity', 'Prototype/Facade', 'Prototype/Roof',
                 'Spatial Study/', 'Lighting')
NOT_BASE = ('Induction/Dusk', 'Induction/Transfer', 'Induction/Skyline', 'Induction/Red')
X_LIMIT = 2000  # cm; midfield straddlers (|centre x| below this) are left alone
LEVEL = 'Lvl_BRInduction_TransferCourt'
LIGHTING_KEEP = ('Sun', 'SkyAtmosphere', 'SkyLight', 'HeightFog', 'PostProcess')


def is_base_folder(folder, label):
    if folder.startswith(NOT_BASE):
        return False
    if folder == 'Lighting' and label in LIGHTING_KEEP:
        return False
    return folder.startswith(BASE_PREFIXES)


def is_blue_source(level, folder, label, cx):
    return level == LEVEL and cx > X_LIMIT and is_base_folder(folder, label)


def is_red_obsolete(level, folder, label, cx):
    return level == LEVEL and cx < -X_LIMIT and is_base_folder(folder, label)
