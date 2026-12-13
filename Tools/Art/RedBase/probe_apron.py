"""Height maps (top surface z) of chosen actors' components over a grid, by component traces (complex)."""
import unreal as ue
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)


def run(labels, x0, x1, y0, y1, step=200):
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label() in labels}
    out = {}
    for lab, a in acts.items():
        comps = a.get_components_by_class(ue.StaticMeshComponent)
        rows = []
        for y in range(y1, y0 - 1, -step):
            row = []
            for x in range(x0, x1 + 1, step):
                best = None
                for c in comps:
                    r = c.line_trace_component(ue.Vector(x, y, 5000), ue.Vector(x, y, -3000), True, False, False)
                    if r and r[0]:
                        z = r[1].z
                        best = z if best is None else max(best, z)
                row.append('   .' if best is None else '%4d' % round(best / 10))
            rows.append('%6d ' % y + ''.join(row))
        out[lab] = rows
    return out
