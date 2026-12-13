"""Dump every actor of the open Induction map (label, class, folder, level, transform, bounds, visibility,
collision, materials on mesh components) to Saved/RedBase/inventory.json for planning the red copy."""
import json, os
import unreal as ue

OUT = 'C:/Dev/BombingRun/Saved/RedBase/inventory.json'


def run():
    eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    rows = []
    for a in eas.get_all_level_actors():
        try:
            lvl = a.get_level().get_outermost().get_name().split('/')[-1]
        except Exception:
            lvl = '?'
        t = a.get_actor_transform()
        o, e = a.get_actor_bounds(False)
        mats = set()
        comps = []
        for c in a.get_components_by_class(ue.PrimitiveComponent):
            n = c.get_class().get_name()
            mesh = None
            if isinstance(c, ue.StaticMeshComponent):
                m = c.get_editor_property('static_mesh')
                mesh = m.get_path_name() if m else None
                for i in range(c.get_num_materials()):
                    mi = c.get_material(i)
                    if mi:
                        mats.add(mi.get_path_name())
            comps.append([c.get_name(), n, mesh, str(c.get_collision_enabled()).split('.')[-1], c.is_visible()])
        rows.append(dict(
            label=a.get_actor_label(), name=a.get_name(), cls=a.get_class().get_path_name(),
            folder=str(a.get_folder_path()), level=lvl,
            loc=[round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
            rot=[round(t.rotation.rotator().roll, 2), round(t.rotation.rotator().pitch, 2), round(t.rotation.rotator().yaw, 2)],
            scale=[round(t.scale3d.x, 3), round(t.scale3d.y, 3), round(t.scale3d.z, 3)],
            bmin=[round(o.x - e.x), round(o.y - e.y), round(o.z - e.z)], bmax=[round(o.x + e.x), round(o.y + e.y), round(o.z + e.z)],
            hidden=bool(a.is_hidden_ed()) or bool(a.get_editor_property('hidden')),
            actor_col=bool(a.get_actor_enable_collision()), tags=[str(x) for x in a.tags],
            mats=sorted(mats), comps=comps[:40], ncomps=len(comps)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rows, open(OUT, 'w'), indent=0)
    return len(rows)
