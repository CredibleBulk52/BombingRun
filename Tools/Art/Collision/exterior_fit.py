"""Give exterior dressing that looks solid its own collision (its own triangles, complex as simple).

    S = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/exterior_fit.py')
    S['solidify'](['BF_Recesses_BalconyBays', 'Court_ApronTall'])                   # editor world, saves

The build scripts that bake these meshes call solidify() right after the bake, so a rebuild keeps the collision.
Only our own baked meshes (/Game/BombingRun/...) that no other actor shows are changed: their asset is set to
complex-as-simple and the actor to BlockAll.

2026-12-13: the switchgear and transformer in the recessed bays under the south balcony (BF_Recesses_BalconyBays)
and the concrete piers, plinth and lintel framing them (Court_ApronTall) stood up to 150 cm proud of the old blockout
wall at x 3600 with no collision, so players walked into the cabinets.
"""
import unreal as ue

db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
sme = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)


def solidify(labels, save=True):
    assert not les.is_in_play_in_editor(), 'stop Play first'
    assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid, 'leave the Multi-User session first'
    actors = eas.get_all_level_actors()
    users = {}
    for a in actors:
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            if c.static_mesh:
                users.setdefault(c.static_mesh.get_path_name(), []).append(a.get_actor_label())
    done = []
    for label in labels:
        hits = [a for a in actors if a.get_actor_label() == label and isinstance(a, ue.StaticMeshActor)]
        assert len(hits) == 1, (label, len(hits))
        a = hits[0]
        c = a.static_mesh_component
        sm = c.static_mesh
        p = sm.get_path_name()
        assert p.startswith('/Game/BombingRun/'), p
        assert users[p] == [label], (p, users[p])
        sme.remove_collisions(sm)
        sm.get_editor_property('body_setup').set_editor_property(
            'collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert db.save_loaded_asset(sm), p
        a.set_actor_enable_collision(True)
        c.set_collision_profile_name('BlockAll')
        done.append((label, p.split('.')[0]))
    if save:
        assert les.save_current_level()
    return done
