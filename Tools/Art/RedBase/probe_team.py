"""Dump vector/scalar parameters of every material used by the blue base, light colours and text of the blue
base actors, to Saved/RedBase/team_probe.json. Read-only."""
import json, colorsys, runpy
import unreal as ue

S = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/sets.py')
OUT = 'C:/Dev/BombingRun/Saved/RedBase/team_probe.json'


def cx_of(a):
    o, e = a.get_actor_bounds(False)
    return o.x


def mat_info(m):
    d = {'class': m.get_class().get_name()}
    if isinstance(m, ue.MaterialInstance):
        p = m.get_editor_property('parent')
        d['parent'] = p.get_path_name() if p else None
        d['vec'] = {str(v.parameter_info.name): [round(v.parameter_value.r, 3), round(v.parameter_value.g, 3), round(v.parameter_value.b, 3)]
                    for v in m.get_editor_property('vector_parameter_values')}
        d['sca'] = {str(v.parameter_info.name): round(v.parameter_value, 3) for v in m.get_editor_property('scalar_parameter_values')}
        d['tex'] = {str(v.parameter_info.name): (v.parameter_value.get_path_name() if v.parameter_value else None)
                    for v in m.get_editor_property('texture_parameter_values')}
    return d


def run():
    eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    mats, lights, texts, other = {}, [], [], []
    for a in eas.get_all_level_actors():
        lvl = a.get_level().get_outermost().get_name().split('/')[-1]
        if not S['is_blue_source'](lvl, str(a.get_folder_path()), a.get_actor_label(), cx_of(a)):
            continue
        for c in a.get_components_by_class(ue.MeshComponent):
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m and m.get_path_name() not in mats:
                    mats[m.get_path_name()] = mat_info(m)
        for c in a.get_components_by_class(ue.LightComponent):
            col = c.get_editor_property('light_color')
            h, s, v = colorsys.rgb_to_hsv(col.r / 255., col.g / 255., col.b / 255.)
            lights.append([a.get_actor_label(), str(a.get_folder_path()), [col.r, col.g, col.b], round(h * 360), round(s, 2),
                           round(c.get_editor_property('intensity'), 1), bool(c.is_visible())])
        for c in a.get_components_by_class(ue.TextRenderComponent):
            col = c.get_editor_property('text_render_color')
            tm = c.get_editor_property('text_material')
            texts.append([a.get_actor_label(), str(a.get_folder_path()), str(c.get_editor_property('text')), [col.r, col.g, col.b],
                          tm.get_path_name() if tm else None])
        cls = a.get_class().get_name()
        if cls.startswith('BR') or cls in ('PlayerStart', 'NiagaraActor', 'BP_InductionSlideDoor_C', 'HeterogeneousVolume'):
            props = {}
            for p in ('color', 'brightness', 'defending_team', 'route_name', 'target', 'arc_height', 'size', 'player_start_tag'):
                try:
                    v = a.get_editor_property(p)
                    props[p] = str(v)
                except Exception:
                    pass
            other.append([a.get_actor_label(), cls, str(a.get_folder_path()), props, [str(t) for t in a.tags]])
    json.dump({'mats': mats, 'lights': lights, 'texts': texts, 'other': other}, open(OUT, 'w'), indent=1)
    return [len(mats), len(lights), len(texts), len(other)]
