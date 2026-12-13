"""Red base for Induction: the completed blue base turned 180 degrees about the arena centre.

The blue base is the source of truth. Each run deletes the previous red copy (actors tagged RedBase) and copies every
blue base actor again, so improvements made to the blue base reach red by re-running this script:

    import runpy; ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/red_base.py')
    ns['clear']()            # removes the old red base (first run) and any earlier red copy
    await ns['mirror']()     # copies the blue base (yields to the editor between batches)

Why a rotation: Induction is point-symmetric (blue at +X, red at -X, gates at x = +-52.6 m). A 180-degree turn about
z keeps every mesh, normal, collision body, light and effect the right way round; no negative scale is used. Left and
right swap exactly as they do for the midfield, so both teams get the same routes.

What changes on the copy (everything else is an exact duplicate, collision included):
- label 'Blue_x' -> 'Red_x', other labels get a 'Red_' prefix (blue rebuild scripts select their own prefixes, so they
  never touch red); outliner folder 'RedBase/<blue folder>'; tags RedBase and RedOf=<blue label>.
- materials: blue team colours and world-space shaders swap to /Game/BombingRun/Induction/RedTeam (red_materials.py).
- team lights, team signage, player-start tags, goal team, team banners.
Which actors count as the base is in sets.py.
"""
import asyncio
import colorsys
import json
import os
import runpy

import unreal as ue

HERE = 'C:/Dev/BombingRun/Tools/Art/RedBase/'
S = runpy.run_path(HERE + 'sets.py')
MATS = runpy.run_path(HERE + 'red_materials.py')
REMOVED = 'C:/Dev/BombingRun/Saved/RedBase/removed_red_actors.json'
TAG = 'RedBase'
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)

CRIMSON_HUE = 348.0
# Team accent lights that are pale (low saturation) but documented as the team glow (Transformer Hall recesses/links).
TEAM_PALE_LIGHTS = {'TH_T1Glow', 'TH_T2Glow', 'TH_Link6300', 'TH_Link8400'}
# Saturated blue lights that belong to equipment rather than the team: the contained energy ball in the hall.
KEEP_LIGHTS = {'TH_CoreLight', 'TH_CoreLightHall'}
TEAM_MARKER = ue.LinearColor(1.0, 0.06, 0.16, 1.0)

TEXT_EXACT = {
    'INDUCTION    /    BLUE': 'INDUCTION    /    RED',
    'B   /   02': 'R   /   01',
    'C - 0 2': 'C - 0 1',
    'C A T C H E R    /    0 2': 'C A T C H E R    /    0 1',
    'B1   /   INDUCTION': 'R1   /   INDUCTION',
    'TRANSFORMER HALL  B': 'TRANSFORMER HALL  R',
    'B-02  SWITCHROOM': 'R-01  SWITCHROOM',
    'CONTAINMENT  02': 'CONTAINMENT  01',
    'CONTAINMENT  02   FIELD MONITOR': 'CONTAINMENT  01   FIELD MONITOR',
    # base number 02 -> 01 on equipment tags
    'R  /  02': 'R  /  01',
    'HX   02': 'HX   01',
    'R   02': 'R   01',
    'RETURN   02': 'RETURN   01',
    'N  02': 'N  01',
}
TEXT_BY_LABEL = {'Induction_PierNumber': ('B1', 'R1'), 'Z1_Zone-1': ('02', '01'), 'Z1_Zone1': ('02', '01'),
                 'Induction_BayMark': ('02', '01')}


def world():
    return ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()


def level_name(a):
    return a.get_level().get_outermost().get_name().split('/')[-1]


def centre_x(a):
    o, _ = a.get_actor_bounds(False)
    return o.x


def blue_sources():
    return [a for a in eas.get_all_level_actors()
            if S['is_blue_source'](level_name(a), str(a.get_folder_path()), a.get_actor_label(), centre_x(a))]


def red_label(label):
    return 'Red_' + label[5:] if label.startswith('Blue_') else 'Red_' + label


def turned(t):
    """The transform turned 180 degrees about the world z axis through the arena centre."""
    turn = ue.Transform(location=ue.Vector(0, 0, 0), rotation=ue.Rotator(roll=0, pitch=0, yaw=180), scale=ue.Vector(1, 1, 1))
    return t * turn


def clear():
    """Delete earlier red copies, and (first run) the obsolete red base, recording what the latter was."""
    gone_copy, gone_old, record = 0, 0, []
    for a in list(eas.get_all_level_actors()):
        if TAG in [str(t) for t in a.tags]:
            eas.destroy_actor(a)
            gone_copy += 1
            continue
        if S['is_red_obsolete'](level_name(a), str(a.get_folder_path()), a.get_actor_label(), centre_x(a)):
            t = a.get_actor_transform()
            row = dict(label=a.get_actor_label(), cls=a.get_class().get_path_name(), folder=str(a.get_folder_path()),
                       loc=list(t.translation.to_tuple()), rot=[t.rotation.rotator().roll, t.rotation.rotator().pitch,
                                                               t.rotation.rotator().yaw], scale=list(t.scale3d.to_tuple()))
            for p in ('route_name', 'player_start_tag'):
                try:
                    row[p] = str(a.get_editor_property(p))
                except Exception:
                    pass
            record.append(row)
            eas.destroy_actor(a)
            gone_old += 1
    if record:
        os.makedirs(os.path.dirname(REMOVED), exist_ok=True)
        old = json.load(open(REMOVED)) if os.path.exists(REMOVED) else []
        json.dump(old + record, open(REMOVED, 'w'), indent=0)
    return dict(removed_copies=gone_copy, removed_old_red=gone_old)


def _swap_materials(a, remap, stats):
    for c in a.get_components_by_class(ue.MeshComponent):
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if not m:
                continue
            key = m.get_path_name().split('.')[0]
            if key in remap:
                c.set_material(i, ue.load_asset(remap[key]))
                stats['materials'] += 1


def _team_lights(a, label, stats):
    if label in KEEP_LIGHTS:
        return
    for c in a.get_components_by_class(ue.LightComponent):
        col = c.get_editor_property('light_color')
        h, s, v = colorsys.rgb_to_hsv(col.r / 255., col.g / 255., col.b / 255.)
        h *= 360
        if (195 <= h <= 235 and s >= .5) or (label in TEAM_PALE_LIGHTS):
            r, g, b = colorsys.hsv_to_rgb(CRIMSON_HUE / 360., min(1., s * 1.05), v)
            c.set_editor_property('light_color', ue.Color(r=int(r * 255 + .5), g=int(g * 255 + .5), b=int(b * 255 + .5), a=255))
            stats['lights'] += 1


def _team_text(a, label, stats):
    for c in a.get_components_by_class(ue.TextRenderComponent):
        txt = str(c.get_editor_property('text'))
        new = TEXT_EXACT.get(txt)
        if label in TEXT_BY_LABEL and txt == TEXT_BY_LABEL[label][0]:
            new = TEXT_BY_LABEL[label][1]
        if new:
            c.set_editor_property('text', new)
            stats['texts'] += 1


def _gameplay(a, blue_label, stats):
    cls = a.get_class().get_name()
    if cls == 'PlayerStart':
        a.set_editor_property('player_start_tag', 'Red')
        stats['starts'] += 1
    elif cls == 'BRGoal':
        a.set_editor_property('defending_team', 0)
        stats['goals'] += 1
    elif cls == 'BRGlowBox' and blue_label.startswith('Blue_Banner'):
        a.set_editor_property('color', TEAM_MARKER)
        stats['banners'] += 1


async def mirror(batch=60):
    remap = MATS['remap']()
    src = blue_sources()
    stats = dict(copied=0, materials=0, lights=0, texts=0, starts=0, goals=0, banners=0)
    w = world()
    for i, a in enumerate(src):
        blue_label = a.get_actor_label()
        d = eas.duplicate_actor(a, w, ue.Vector(0, 0, 0))
        assert d, blue_label
        d.set_actor_transform(turned(a.get_actor_transform()), False, False)
        label = red_label(blue_label)
        d.set_actor_label(label)
        d.set_folder_path('RedBase/' + str(a.get_folder_path()))
        d.tags = [t for t in a.tags] + [ue.Name(TAG), ue.Name('RedOf=' + blue_label)]
        _swap_materials(d, remap, stats)
        _team_lights(d, blue_label, stats)
        _team_text(d, blue_label, stats)
        _gameplay(d, blue_label, stats)
        stats['copied'] += 1
        if i % batch == batch - 1:
            await asyncio.sleep(0)
    return stats


# Blue-side front pieces that sit in shared midfield folders (so blue_sources() skips them) but belong to the
# blue gate apron. Red gets turned twins. (Induction_ApronAndServiceDeck and Mid_ApronKept are not rendered and
# have no collision, so they need no twin.)
SEAM = {'Court_ApronTall': dict(visible=True)}
# Block_15 (hidden pavement collider) runs x -4600..5300; red needs the missing x -5300..-4600 strip.
SEAM_STRIP = ('Block_15', ue.Vector(-4950, 0, -650), ue.Vector(7, 70, 13))


def seam():
    remap = MATS['remap']()
    stats = dict(copied=0, materials=0)
    w = world()
    by = {a.get_actor_label(): a for a in eas.get_all_level_actors() if level_name(a) == S['LEVEL']}
    for blue_label, opt in SEAM.items():
        a = by[blue_label]
        d = eas.duplicate_actor(a, w, ue.Vector(0, 0, 0))
        d.set_actor_transform(turned(a.get_actor_transform()), False, False)
        d.set_actor_label('Red_' + blue_label)
        d.set_folder_path('RedBase/Seam')
        d.tags = [ue.Name(TAG), ue.Name('RedOf=' + blue_label)]
        _swap_materials(d, remap, stats)
        if not opt['visible']:
            d.set_editor_property('hidden', True)
        stats['copied'] += 1
    src, loc, scale = SEAM_STRIP
    d = eas.duplicate_actor(by[src], w, ue.Vector(0, 0, 0))
    d.set_actor_transform(ue.Transform(location=loc, rotation=ue.Rotator(0, 0, 0), scale=scale), False, False)
    d.set_actor_label('Red_Seam_PavementCollider')
    d.set_folder_path('RedBase/Seam')
    d.tags = [ue.Name(TAG), ue.Name('RedOf=' + src)]
    stats['copied'] += 1
    return stats


def reswap():
    """Re-apply the material remap to every red copy (after red_materials gains twins)."""
    remap = MATS['remap']()
    stats = dict(materials=0)
    for a in eas.get_all_level_actors():
        if TAG in [str(t) for t in a.tags]:
            _swap_materials(a, remap, stats)
    return stats


def retext():
    """Re-apply the text table to every red copy."""
    stats = dict(texts=0)
    for a in eas.get_all_level_actors():
        tags = [str(t) for t in a.tags]
        if TAG in tags:
            blue = next((t[6:] for t in tags if t.startswith('RedOf=')), '')
            _team_text(a, blue, stats)
    return stats
