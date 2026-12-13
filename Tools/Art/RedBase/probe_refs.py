"""Attachments and actor references held by blue base actors; level blueprint node count; door BP properties."""
import runpy
import unreal as ue
S = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/sets.py')


def run():
    eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    src = []
    for a in eas.get_all_level_actors():
        lvl = a.get_level().get_outermost().get_name().split('/')[-1]
        o, e = a.get_actor_bounds(False)
        if S['is_blue_source'](lvl, str(a.get_folder_path()), a.get_actor_label(), o.x):
            src.append(a)
    att = []
    for a in src:
        p = a.get_attach_parent_actor()
        if p:
            att.append([a.get_actor_label(), p.get_actor_label()])
    doors = []
    for a in src:
        if 'SlideDoor' in a.get_class().get_name():
            props = {}
            for c in a.get_components_by_class(ue.SceneComponent):
                props[c.get_name()] = [c.get_class().get_name(), str(c.get_editor_property('relative_location'))]
            doors.append([a.get_actor_label(), props])
    # Niagara and heterogeneous volume details
    fx = []
    for a in src:
        for c in a.get_components_by_class(ue.NiagaraComponent):
            asset = c.get_asset()
            fx.append([a.get_actor_label(), asset.get_path_name() if asset else None])
        if a.get_class().get_name() == 'HeterogeneousVolume':
            for c in a.get_components_by_class(ue.PrimitiveComponent):
                fx.append([a.get_actor_label(), c.get_class().get_name(), [m.get_path_name() if m else None for m in [c.get_material(i) for i in range(c.get_num_materials())]]])
    # child-actor / other components on blue base (non static mesh)
    kinds = {}
    for a in src:
        for c in a.get_components_by_class(ue.ActorComponent):
            kinds[c.get_class().get_name()] = kinds.get(c.get_class().get_name(), 0) + 1
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    return {'n': len(src), 'attach': att, 'doors': doors, 'fx': fx, 'components': kinds}
