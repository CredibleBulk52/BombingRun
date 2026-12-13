"""Give the red half of the old greybox art (VolcanicDusk_Art sublevel, labels ART_<Area>_R_*) the same visibility and
collision state as its blue twin (ART_<Area>_B_*). The blue fidelity passes hid the old blue front art; the red copy
was still showing through the new red base front.

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/sync_art.py')['run']()
"""
import unreal as ue

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)


def run(apply=True):
    actors = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('ART_')}
    changed = []
    for label, b in actors.items():
        if '_B_' not in label:
            continue
        r = actors.get(label.replace('_B_', '_R_', 1))
        if not r:
            continue
        diffs = []
        for prop in ('hidden',):
            if b.get_editor_property(prop) != r.get_editor_property(prop):
                diffs.append(prop)
                if apply:
                    r.modify()
                    r.set_editor_property(prop, b.get_editor_property(prop))
        if b.is_temporarily_hidden_in_editor() != r.is_temporarily_hidden_in_editor():
            diffs.append('hidden_ed')
            if apply:
                r.set_is_temporarily_hidden_in_editor(b.is_temporarily_hidden_in_editor())
        if b.get_actor_enable_collision() != r.get_actor_enable_collision():
            diffs.append('actor_collision')
            if apply:
                r.set_actor_enable_collision(b.get_actor_enable_collision())
        bc = b.get_components_by_class(ue.PrimitiveComponent)
        rc = r.get_components_by_class(ue.PrimitiveComponent)
        for x, y in zip(bc, rc):
            if x.is_visible() != y.is_visible():
                diffs.append('vis:' + y.get_name())
                if apply:
                    y.set_visibility(x.is_visible())
            if x.get_collision_enabled() != y.get_collision_enabled():
                diffs.append('col:' + y.get_name())
                if apply:
                    y.set_collision_enabled(x.get_collision_enabled())
            if x.get_editor_property('hidden_in_game') != y.get_editor_property('hidden_in_game'):
                diffs.append('hig:' + y.get_name())
                if apply:
                    y.set_editor_property('hidden_in_game', x.get_editor_property('hidden_in_game'))
        if diffs:
            changed.append([r.get_actor_label(), diffs])
    return changed
