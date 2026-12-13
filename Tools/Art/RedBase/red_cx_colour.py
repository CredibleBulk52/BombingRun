"""Red base only: re-colour the Coolant Exchange foyer and its spine hallway from teal to the red team's crimson.

The blue base keeps the shared teal materials. Red gets its own copies in /Game/BombingRun/Induction/RedTeam/,
applied as per-actor overrides on the red twins (folder RedBase/Induction/CoolantExchange/...), and its cool-tinted
lights in those rooms are warmed. Nothing on the blue side is touched.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/red_cx_colour.py')
    ns['apply']()      # creates/updates the red materials, sets overrides and light colours, returns a report
"""
import unreal as ue

SRC = '/Game/BombingRun/Induction/CoolantExchange/'
DST = '/Game/BombingRun/Induction/RedTeam/'
FOLDER = 'RedBase/Induction/CoolantExchange'
# the switchback down from the spine to the sump uses the same teal materials (user follow-up, 2026-12-13)
EXTRA_ACTORS = {'Red_Z3_Switchback', 'Red_Z5_Lift', 'Red_Z5_Header', 'Red_Z5_Outlet'}
# material: {vector param: new colour}
RECOLOUR = {
    'MI_CX_Deep': {'WallTint': (0.11, 0.016, 0.016), 'FloorTint': (0.11, 0.016, 0.016)},
    'MI_CX_Enamel': {'WallTint': (0.30, 0.035, 0.03), 'FloorTint': (0.30, 0.035, 0.03)},
    'MI_CX_Pilot': {'Col': (0.95, 0.12, 0.07)},
}
SCREEN = ('/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_ScreenCyan', 'MI_CX_Screen_Red', (1.0, 0.28, 0.2))
SIGHTGLASS = '/Game/BombingRun/Induction/RedTeam/M_CX_SightGlass_Red'
SIGHT_COLOURS = [('float3(.019,.32,.34)', 'float3(.34,.03,.02)'), ('float3(.04,.48,.41)', 'float3(.48,.06,.04)'),
                 ('float3(.18,1.5,1.18)', 'float3(1.6,.25,.12)')]
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
atools = ue.AssetToolsHelpers.get_asset_tools()
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)


def _red_material(name):
    path = DST + name + '_Red'
    if db.does_asset_exist(path):
        mi = ue.load_asset(path)
    else:
        mi = atools.duplicate_asset(name + '_Red', DST[:-1], ue.load_asset(SRC + name))
    for p, c in RECOLOUR[name].items():
        ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, p, ue.LinearColor(c[0], c[1], c[2], 1.0))
    ue.MaterialEditingLibrary.update_material_instance(mi)
    db.save_loaded_asset(mi, False)
    return mi


def _warm(c):
    """Cool white -> warm white; teal/cyan -> soft red-orange. Warm lights are left alone."""
    r, g, b = c.r, c.g, c.b
    if b <= r:
        return None
    if g > 245 and r < 200:            # teal / cyan
        return ue.Color(r=255, g=150, b=125, a=255)
    return ue.Color(r=255, g=g, b=r, a=255)       # swap the red and blue channels: 205,239,255 -> 255,239,205


def apply():
    assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
    swap = {}
    for n in RECOLOUR:
        swap[ue.load_asset(SRC + n).get_path_name()] = _red_material(n)
    # the monitor screen: a red copy of the cyan screen instance
    path = DST + SCREEN[1]
    scr = ue.load_asset(path) if db.does_asset_exist(path) else atools.duplicate_asset(SCREEN[1], DST[:-1], ue.load_asset(SCREEN[0]))
    ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(scr, 'Col', ue.LinearColor(*SCREEN[2], 1.0))
    ue.MaterialEditingLibrary.update_material_instance(scr)
    db.save_loaded_asset(scr, False)
    swap[ue.load_asset(SCREEN[0]).get_path_name()] = scr
    # the red sight-glass material already exists (it flips the flow direction); its coolant colour was still teal
    sg = ue.load_asset(SIGHTGLASS)
    node = [e for e in ue.MaterialEditingLibrary.get_material_expressions(sg) if e.get_class().get_name() == 'MaterialExpressionCustom'][0]
    code = node.get_editor_property('code')
    for a, b in SIGHT_COLOURS:
        code = code.replace(a, b)
    node.set_editor_property('code', code)
    ue.MaterialEditingLibrary.recompile_material(sg)
    db.save_loaded_asset(sg, False)
    report = {'slots': 0, 'actors': set(), 'lights': []}
    for a in eas.get_all_level_actors():
        if 'RedBase' not in [str(t) for t in a.tags]:
            continue
        if not str(a.get_folder_path()).startswith(FOLDER) and a.get_actor_label() not in EXTRA_ACTORS:
            continue
        for c in a.get_components_by_class(ue.MeshComponent):
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m and m.get_path_name() in swap:
                    c.set_material(i, swap[m.get_path_name()])
                    report['slots'] += 1
                    report['actors'].add(a.get_actor_label())
        for lc in a.get_components_by_class(ue.LightComponent):
            col = lc.get_editor_property('light_color')
            new = _warm(col)
            if new:
                lc.set_editor_property('light_color', new)
                report['lights'].append([a.get_actor_label(), [col.r, col.g, col.b], [new.r, new.g, new.b]])
    report['actors'] = sorted(report['actors'])
    return report


# ---- follow-up: the pump hall ramp down to the coolant exchange (Red_PH_Shaft and what hangs in it) --------
PH = '/Game/BombingRun/Induction/TransformerHall/Materials/'
RAMP_MATS = {   # source -> (red copy name, {param: colour})
    PH + 'MI_PH_TealSignal': ('MI_PH_TealSignal_Red', {'Col': (0.95, 0.12, 0.07)}),
    PH + 'MI_PH_PipeCool': ('MI_PH_PipeCool_Red', {'BASE_COLOR': (0.17, 0.035, 0.03), 'SECOND_COLOR': (0.19, 0.045, 0.035)}),
    PH + 'MI_PH_PumpPaint': ('MI_PH_PumpPaint_Red', {'BASE_COLOR': (0.14, 0.03, 0.025), 'SECOND_COLOR': (0.16, 0.04, 0.03)}),
}
# Red_PH_Finishes carries the cyan strips on the portal frame at the top of the ramp
RAMP_ACTORS = {'Red_PH_Shaft', 'Red_PH_Finishes'}
PIPE_ACTORS = {'Red_CX_ServiceFeed0_-1', 'Red_CX_ServiceFeed0_1', 'Red_CX_ServiceFeed1_-1', 'Red_CX_ServiceFeed1_1'}   # teal-textured kit pipe -> red pipe paint
RAMP_LIGHTS = {'Red_PH_Shaft0', 'Red_PH_Shaft1', 'Red_PH_Shaft2', 'Red_PH_ShaftFoot', 'Red_PH_PortalST'}
RAMP_LABELS = {'Red_PH_Mark_L0', 'Red_PH_Mark_L0Foot'}


def _copy(src, name, params):
    path = DST + name
    mi = ue.load_asset(path) if db.does_asset_exist(path) else atools.duplicate_asset(name, DST[:-1], ue.load_asset(src))
    for p, c in params.items():
        ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, p, ue.LinearColor(c[0], c[1], c[2], 1.0))
    ue.MaterialEditingLibrary.update_material_instance(mi)
    db.save_loaded_asset(mi, False)
    return mi


def apply_ramp():
    assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
    swap = {ue.load_asset(s).get_path_name(): _copy(s, n, p) for s, (n, p) in RAMP_MATS.items()}
    pipe = swap[ue.load_asset(PH + 'MI_PH_PipeCool').get_path_name()]
    rep = {'slots': [], 'lights': [], 'labels': []}
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if 'RedBase' not in [str(t) for t in a.tags]:
            continue
        if lab in RAMP_ACTORS or lab in PIPE_ACTORS:
            for c in a.get_components_by_class(ue.MeshComponent):
                for i in range(c.get_num_materials()):
                    m = c.get_material(i)
                    if not m:
                        continue
                    if m.get_path_name() in swap:
                        c.set_material(i, swap[m.get_path_name()]); rep['slots'].append([lab, m.get_name()])
                    elif lab in PIPE_ACTORS and m.get_name() == 'MI_pipe':
                        c.set_material(i, pipe); rep['slots'].append([lab, m.get_name()])
        if lab in RAMP_LIGHTS:
            for lc in a.get_components_by_class(ue.LightComponent):
                new = _warm(lc.get_editor_property('light_color'))
                if new:
                    lc.set_editor_property('light_color', new); rep['lights'].append(lab)
        if lab in RAMP_LABELS:
            for t in a.get_components_by_class(ue.TextRenderComponent):
                t.set_editor_property('text_render_color', ue.Color(r=255, g=150, b=125, a=255)); rep['labels'].append(lab)
    return rep
