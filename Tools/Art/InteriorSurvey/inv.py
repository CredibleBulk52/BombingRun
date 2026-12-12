import unreal as ue, json
w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
out = dict(map=w.get_name(), levels=[], actors=[])
for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor):
    lv = a.get_level().get_outer().get_name()
    o, e = a.get_actor_bounds(False)
    if o.x + e.x < 5000:
        continue
    cls = a.get_class().get_name()
    rec = dict(l=a.get_actor_label(), c=cls, lv=lv[-14:], f=str(a.get_folder_path()),
               lo=[round(o.x-e.x), round(o.y-e.y), round(o.z-e.z)], hi=[round(o.x+e.x), round(o.y+e.y), round(o.z+e.z)])
    sm = a.get_component_by_class(ue.StaticMeshComponent)
    if sm and sm.static_mesh:
        rec['m'] = sm.static_mesh.get_name()
        rec['col'] = str(sm.get_collision_enabled()).split('.')[-1][:5]
        rec['vis'] = sm.is_visible()
    t = a.get_actor_transform(); r = t.rotation.rotator()
    if abs(r.pitch) + abs(r.roll) > .5 or abs(r.yaw) % 90 > .5:
        rec['rot'] = [round(r.roll), round(r.pitch), round(r.yaw)]
    out['actors'].append(rec)
open(r'C:/Dev/BombingRun/Saved/interior_inv.json', 'w').write(json.dumps(out))
