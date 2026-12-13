"""Editor state probe: open world, PIE, levels, dirty packages."""
import collections
import unreal as ue

def run():
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    acts = eas.get_all_level_actors()
    lv = collections.Counter()
    for a in acts:
        try:
            lv[a.get_level().get_outermost().get_name()] += 1
        except Exception:
            lv['?'] += 1
    pie = ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
    dirty = [p.get_name() for p in ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    return {'world': w.get_path_name(), 'pie': pie, 'levels': dict(lv), 'dirty': dirty, 'n': len(acts)}
