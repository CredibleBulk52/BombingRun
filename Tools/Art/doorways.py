"""Doorway polish pass on the blue base front (Induction, Lvl_BRInduction_BlueFidelity).

Gate 01 is the 10 m x 8 m upper gate at the top of the blue ramp (face x 5300, y 900..1900, floor z 400,
collision lintel z 1200). Its old dressing stacked three octagonal frames at different depths, stood two
kit door-frame pieces up as loose pillars and floated a lamp and the "GATE 01" sign in mid-air in front
of the wall. This pass replaces that with one deep portal frame that sits on the wall, a parked door
leaf and sill so the opening reads as a working gate, and whole kit pieces mounted on the frame.

Gameplay collision is never touched: every new piece is NoCollision and stays outside the opening.

    runpy.run_path('Tools/Art/doorways.py', init_globals={'STAGES': ['backup', 'gate01']})

Stages
  backup         copy the working level to Induction_Milestones/Lvl_BRInduction_Milestone_MaterialPass2 (once)
  gate01         build Gate 01 (re-runnable: clears its own previous build first)
  revert_gate01  remove everything gate01 added and restore what it hid or moved
"""
import json
import os
import traceback
import runpy
from pathlib import Path

import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
BACKUP = '/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_MaterialPass2'
MESH_DIR = '/Game/BombingRun/Induction/Doorways'
OUT = 'C:/Dev/BombingRun/Saved/proto_probe.txt'
RECORD = 'C:/Dev/BombingRun/Tools/Art/doorways_record.json'
KIT = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
SURF = '/Game/BombingRun/Induction/Surfaces2/'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
ProfileAssembly = runpy.run_path(str(Path(__file__).with_name('induction_geometry.py')))['ProfileAssembly']

# Gate 01 opening (world cm). The frame and all dressing stay outside these limits.
FACE_X, Y0, Y1, FLOOR, TOP = 5300.0, 900.0, 1900.0, 400.0, 1200.0
GB1_DX = 1300.0  # SM_GateB1 was authored at x 4000 for the face; the level has it at 5300


def ensure_level():
    if not les.get_current_level().get_outermost().get_name().endswith(LEVEL.split('/')[-1]):
        assert les.load_level(LEVEL)
    assert les.get_current_level().get_outermost().get_name() == LEVEL


def own():
    lvl = les.get_current_level()
    return {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_level() == lvl}


def materials():
    lamp = ue.load_asset('/Game/BombingRun/Induction/Materials/MI_Lamp')
    m = {k: ue.load_asset(SURF + v) for k, v in dict(
        Stone='MI_S2_CastLight', Steel='MI_S2_SteelDark', Light='MI_S2_SteelLight', Rib='MI_S2_Cladding',
        Ink='MI_S2_Ink', Cobalt='MI_S2_Cobalt', Bone='MI_S2_Bone', Struct='MI_S2_Structural').items()}
    m['Lamp'] = lamp
    m['Lens'] = ue.load_asset('/Game/BombingRun/Materials/Art/MI_emissive_Blue')
    assert all(m.values()), [k for k, v in m.items() if not v]
    return m


def bake(asm, mats, rec):
    path = MESH_DIR + '/SM_' + asm.name
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    mesh = ue.DynamicMesh()
    slots = []
    for index, (name, (verts, norms, uvs, tris)) in enumerate(asm.parts.items()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs, triangles=tris), index)
        slots.append(ue.StaticMaterial(material_interface=mats[name], material_slot_name=name))
    opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                            enable_recompute_normals=False, enable_recompute_tangents=True)
    sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm, str(outcome)
    sm.set_editor_property('static_materials', slots)
    assert db.save_loaded_asset(sm)
    a = eas.spawn_actor_from_object(sm, ue.Vector(*asm.origin))
    nocollide(a, 'Door_' + asm.name)
    rec['spawned'].append(a.get_actor_label())
    rec['assets'].append(path)
    return a


def nocollide(a, label):
    a.set_actor_label(label)
    a.set_folder_path('Induction/Doorways')
    a.set_actor_enable_collision(False)
    for c in a.get_components_by_class(ue.StaticMeshComponent):
        c.set_collision_profile_name('NoCollision')
    return a


def kit(rec, label, mesh, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    m = ue.load_asset(KIT + mesh)
    assert m, mesh
    a = eas.spawn_actor_from_object(m, ue.Vector(*loc), ue.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    a.set_actor_scale3d(ue.Vector(*scale))
    nocollide(a, 'Door_' + label)
    rec['spawned'].append(a.get_actor_label())
    return a


def hide(rec, a):
    c = a.get_component_by_class(ue.SceneComponent)
    rec['hidden'].setdefault(a.get_actor_label(), dict(hidden_in_game=a.hidden, visible=a.root_component.is_visible()))
    a.modify()
    a.root_component.modify()
    a.root_component.set_visibility(False, True)
    a.set_actor_hidden_in_game(True)


def move(rec, a, loc, yaw=None):
    t = a.get_actor_transform()
    rec['moved'].setdefault(a.get_actor_label(), dict(loc=[t.translation.x, t.translation.y, t.translation.z],
                                                      rot=[t.rotation.rotator().roll, t.rotation.rotator().pitch, t.rotation.rotator().yaw]))
    a.modify()
    a.set_actor_location(ue.Vector(*loc), False, False)
    if yaw is not None:
        a.set_actor_rotation(ue.Rotator(roll=0, pitch=0, yaw=yaw), False)


def gate_b1_v2(centre=False):
    """SM_GateB1 without its Gate 01 dressing. Same code as induction_gate.gate(), shifted to the level."""
    a = ProfileAssembly('GateB1v2', (5300, 900, 1010))

    def P(mat, axis, lo, hi, u0, u1, v0, v1, cut=0):
        if axis == 'x':
            a.panel(mat, axis, lo + GB1_DX, hi + GB1_DX, u0, u1, v0, v1, cut)
        else:
            a.panel(mat, axis, lo, hi, u0 + GB1_DX, u1 + GB1_DX, v0, v1, cut)

    def R(mat, axis, lo, hi, pts):
        if axis == 'x':
            a.prism(mat, axis, lo + GB1_DX, hi + GB1_DX, pts)
        else:
            a.prism(mat, axis, lo, hi, [(u + GB1_DX, v) for u, v in pts])

    # spandrel cladding above the apertures, and its cap
    P('Rib', 'x', 3986, 4025, -2120, 2110, 1266, 1995, 20)
    P('Steel', 'x', 3890, 4020, -2110, 2100, 1900, 2000, 25)
    for y in (-1720, -735, 240):
        P('Stone', 'x', 3955, 3986, y, y + 875, 1310, 1810, 42)
        P('Ink', 'x', 3937, 3956, y + 30, y + 845, 1380, 1500, 14)
    if not centre:
        # lower (centre) opening, as it was
        P('Stone', 'x', 3930, 4000, -364, 364, 728, 845, 28)
        for y in (-350, 350):
            P('Steel', 'x', 3930, 3998, y - 28, y + 28, 14, 740, 8)
        for side in (-1, 1):
            R('Stone', 'x', 3940, 4003, [(side * y, z) for y, z in ((308, 0), (492, 0), (485, 640), (421, 807), (308, 727))])
            R('Steel', 'x', 3856, 3996, [(side * y, z) for y, z in ((303, 696), (367, 653), (555, 846), (481, 911), (297, 785))])
        R('Stone', 'x', 3870, 4001, [(-482, 865), (-318, 745), (318, 745), (482, 865), (415, 935), (-415, 935)])
    # (with the centre portal built, the lintel, steel posts and the angled shoulder brackets go; the portal replaces them)
    # a cast panel and ink band above Gate 01 itself, in the same rhythm as the other three bays
    P('Stone', 'x', 3955, 3986, 960, 1840, 1470, 1810, 42)
    P('Ink', 'x', 3937, 3956, 990, 1810, 1520, 1600, 14)
    # dropped: the three nested octagonal Gate 01 frames, their rails and lamp strips, the floating
    # lens block, the forked shoulders and the steel header prism (the new portal replaces them)
    return a


def gate_hardware_v2():
    """SM_GateHardware without the two loose pedestals that stood on the ramp in front of Gate 01."""
    a = ProfileAssembly('GateHardwareV2', (4300, 0, 1550))
    D = GB1_DX

    def P(mat, lo, hi, u0, u1, v0, v1, cut=0):
        a.panel(mat, 'x', lo + D, hi + D, u0, u1, v0, v1, cut)
    for y, cap in ((-2650, 3650), (2700, 3320)):
        for offset in (-470, 470):
            cy = y + offset
            # top 1 cm over the north tower plinth's top (Facade_TowerPlinth, z 480), which it used to share and flicker
            # with; the south tower has no plinth, so both stay alike (2026-12-13, Claude)
            P('Ink', 2552, 2790, cy - 115, cy + 115, 6, 481, 26)
            # 1 cm narrower each side: the south tower's outer leg used to share its outer face (y -3200) with the
            # Block_62 wall and flickered there (2026-12-13, Claude)
            a.prism('Steel', 'y', cy - 79, cy + 79, [(2510 + D, 14), (2790 + D, 14), (2850 + D, 820), (2736 + D, 725)])
            for z in (190, 600, 1250, 1850, 2440):
                x = 2635 + z * .085
                P('Steel', x - 47, x, cy - 79, cy + 79, z, z + 56, 8)
                P('Brass', x - 50, x - 47, cy - 44, cy - 26, z + 16, z + 34, 3)
        for offset in (-245, 0, 245):
            P('Ink', 2702, 2770, y + offset - 94, y + offset + 94, cap - 740, cap - 649, 15)
            P('Heat', 2695, 2703, y + offset - 70, y + offset + 70, cap - 710, cap - 685, 5)
        for z in ((1040, 1304) if y < 0 else (356, 620)):
            P('Rib', 2633, 2760, y - 330, y + 330, z, z + 150, 22)
    for i in range(7):
        y = -2020 + i * 615
        P('Rib', 2933, 3035, y, y + 227, 2550, 2675, 19)
        P('Brass', 2927, 2935, y + 26, y + 54, 2590, 2634, 4)
    return a


def rebake_in_place(asm):
    """Rebuild one baked Door_ mesh into its existing asset: the placed actor, its transform, collision settings and the
    level are left alone, and slot materials come from the asset. Returns (triangles before, triangles after)."""
    sm = ue.load_asset(MESH_DIR + '/SM_' + asm.name)
    assert sm, asm.name
    slots = {str(s.material_slot_name): s.material_interface for s in sm.get_editor_property('static_materials')}
    assert list(asm.parts) == list(slots), (list(asm.parts), list(slots))
    mesh = ue.DynamicMesh()
    for index, (verts, norms, uvs, tris) in enumerate(asm.parts.values()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs, triangles=tris), index)
    before = sm.get_num_triangles(0)
    opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False, enable_recompute_tangents=True,
                                                   replace_materials=True, new_materials=[slots[k] for k in asm.parts])
    _, outcome = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD(), False)
    assert outcome == ue.GeometryScriptOutcomePins.SUCCESS, str(outcome)
    sm.set_editor_property('static_materials', [ue.StaticMaterial(material_interface=slots[k], material_slot_name=k) for k in asm.parts])
    assert db.save_loaded_asset(sm)
    return before, sm.get_num_triangles(0)


def slot_materials(actor):
    c = actor.static_mesh_component
    return {str(s.material_slot_name): c.get_material(i) for i, s in enumerate(c.static_mesh.static_materials)}


def portal(name, y0, y1, floor, top, jw=170, hh=230, n=14, reveal=True):
    """One deep portal frame on the wall face around an opening (y0..y1, floor..top), with sill and hazard edge.
    Every piece sits outside the opening and is NoCollision. reveal=False leaves out the cobalt jamb reveals and the
    outer nosing, for a slim frame (small jw) whose jambs are mostly buried in the walls beside it."""
    a = ProfileAssembly(name, (FACE_X, (y0 + y1) / 2, (floor + top) / 2))
    xf, xb = FACE_X - 120, FACE_X + 6          # frame front face, back (tucked into the wall)
    yl, yr = y0 - jw, y1 + jw
    hz = top + hh                                # header top
    ch = min(110, hh - 40) if jw > 110 else jw / 2
    # jambs and header as one chamfered ring: outer corners clipped, inner edge exactly on the opening
    for side in (-1, 1) if jw > 0 else ():
        y_in = y0 if side < 0 else y1
        y_out = yl if side < 0 else yr
        pts = [(y_in, floor), (y_out, floor), (y_out, hz - ch), (y_out - side * ch, hz), (y_in, hz)]
        a.prism('Steel', 'x', xf, xb, pts)
    a.panel('Steel', 'x', xf, xb, y0, y1, top, hz, 0)
    # cobalt reveal: a team-colour band set into the frame face around the opening
    if reveal:
        for b0, b1 in ((y0 - 46, y0 - 20), (y1 + 20, y1 + 46)):
            a.panel('Cobalt', 'x', xf - 4, xf, b0, b1, floor + 40, top + 64, 0)
    a.panel('Cobalt', 'x', xf - 4, xf, y0 - (46 if reveal else 0), y1 + (46 if reveal else 0), top + 50, top + 64, 0)
    # light steel nosing on the frame's outer arris, and an ink plinth at the foot of each jamb
    for side in (-1, 1):
        y_out = yl if side < 0 else yr
        if reveal:
            a.panel('Light', 'x', xf - 6, xf, *sorted((y_out, y_out - side * 18)), floor + 140, hz - ch - 10, 0)
        if jw > 0:
            # the plinth's inner face stands 1 cm proud of the jamb's (2026-12-13: it shared the jamb's plane and the
            # foot of every jamb flickered navy/grey)
            y_in = y0 if side < 0 else y1
            a.panel('Ink', 'x', xf - 10, xb - 6, *sorted((y_out, y_in - side * 1.0)), floor, floor + 120, 6)
    # header fascia (carries the designation where there is one); a recessed lamp slot lights the threshold
    if hh >= 200:
        a.panel('Ink', 'x', xf - 8, xf, y0 + 60, y1 - 60, top + 80, top + 205, 8)
    else:
        a.panel('Lens', 'x', xf - 3, xf, y0 + 80, y1 - 80, top + 92, top + 104, 0)
    a.panel('Ink', 'z', top - 1, top + 1, xf + 10, FACE_X - 10, y0 + 40, y1 - 40, 0)
    a.panel('Lamp', 'z', top - 2, top - 1, xf + 30, xf + 60, y0 + 80, y1 - 80, 0)
    # the leaf's striped leading edge along the underside of the header front
    w = (y1 - y0) / n
    a.panel('Ink', 'x', xf - 3, xf, y0, y1, top + 4, top + 42, 0)
    for i in range(0, n, 2):
        y = y0 + i * w
        a.prism('Bone', 'x', xf - 5, xf - 3, [(y, top + 6), (y + w * .55, top + 6), (y + w, top + 40), (y + w * .45, top + 40)])
    # sill: the lower leaf's slot, flush with the deck, with a striped edge
    a.panel('Steel', 'z', floor, floor + 1.5, FACE_X - 40, FACE_X + 60, y0, y1, 0)
    a.panel('Ink', 'z', floor + 1.5, floor + 2, FACE_X - 8, FACE_X + 8, y0 + 10, y1 - 10, 0)
    for i in range(0, n, 2):
        y = y0 + i * w
        a.prism('Bone', 'z', floor + 1.5, floor + 2.2, [(FACE_X - 38, y), (FACE_X - 38, y + w * .55), (FACE_X - 12, y + w), (FACE_X - 12, y + w * .45)])
    return a


def stage_backup():
    if db.does_asset_exist(BACKUP):
        return 'exists'
    ensure_level()
    les.save_current_level()
    assert db.duplicate_asset(LEVEL, BACKUP), 'duplicate failed'
    db.save_asset(BACKUP, only_if_is_dirty=False)
    return 'made'


def load_record():
    if os.path.exists(RECORD):
        return json.load(open(RECORD))
    return {}


def clear_gate01(rec):
    g = rec.get('gate01')
    if not g:
        return
    labels = own()
    for l in g['spawned']:
        if l in labels:
            eas.destroy_actor(labels[l])
    for p in g['assets']:
        if db.does_asset_exist(p):
            db.delete_asset(p)
    for l, r in g['hidden'].items():
        a = labels.get(l)
        if a:
            a.modify()
            a.root_component.set_visibility(r['visible'], True)
            a.set_actor_hidden_in_game(r['hidden_in_game'])
    for l, r in g['moved'].items():
        a = labels.get(l)
        if a:
            a.modify()
            a.set_actor_location(ue.Vector(*r['loc']), False, False)
            a.set_actor_rotation(ue.Rotator(roll=r['rot'][0], pitch=r['rot'][1], yaw=r['rot'][2]), False)
    rec.pop('gate01')


def centre_portal():
    # 2026-12-13: header and sill only. The canyon walls (SpatialArt) already flank this opening at y +-300 and its
    # door posts frame it, so the old 150 cm jambs were buried in the louvred walls, showed through their recesses and
    # flickered against the wall and post faces at the foot of each side. The header, sill and hazard edge are
    # unchanged. The opening is the blockout's, so its size for players and the ball is unchanged. The header's soffit
    # sits at 695, 2 cm below the SpatialArt door lintel (underside 697..700) that it used to share a plane with.
    return portal('CentrePortal', -298.5, 298.5, 0, 695, jw=0, hh=175, n=8, reveal=False)


def gate01_portal():
    # 2026-12-13: jambs 1.5 cm inside the opening, clear of the blockout faces either side (Block_177 at y 900, the PH
    # block at y 1900) that they used to sit flush with. No collision of its own, so the opening is unchanged.
    return portal('Gate01Portal', Y0 + 1.5, Y1 - 1.5, FLOOR, TOP)


def stage_gate01_portal():
    """Rebuild only the Gate 01 frame (same label and asset as stage_gate01 makes)."""
    ensure_level()
    labels = own()
    if 'Door_Gate01Portal' in labels:
        eas.destroy_actor(labels['Door_Gate01Portal'])
    rec = dict(spawned=[], assets=[])
    bake(gate01_portal(), materials(), rec)
    les.save_current_level()
    return rec


def stage_centre_portal():
    """Rebuild only the centre door frame (same label and asset as stage_gate01 makes)."""
    ensure_level()
    labels = own()
    if 'Door_CentrePortal' in labels:
        eas.destroy_actor(labels['Door_CentrePortal'])
    rec = dict(spawned=[], assets=[])
    bake(centre_portal(), materials(), rec)
    les.save_current_level()
    return rec


def stage_gate01():
    ensure_level()
    full = load_record()
    clear_gate01(full)
    rec = dict(spawned=[], assets=[], hidden={}, moved={})
    full['gate01'] = rec
    try:
        mats = materials()
        labels = own()
        # 1. old dressing out
        old_b1 = slot_materials(labels['Induction_GateB1'])
        old_hw = slot_materials(labels['Induction_GateHardware'])
        for l in ('Induction_GateB1', 'Induction_GateHardware', 'Induction_GateActuatorL', 'Induction_GateActuatorR', 'Induction_GateLuminaire0'):
            hide(rec, labels[l])
        bake(gate_b1_v2(centre=True), dict(mats, **old_b1), rec)
        bake(gate_hardware_v2(), dict(mats, **old_hw), rec)
        bake(gate01_portal(), mats, rec)
        # the spandrel cladding over the gates and the tower-front hardware stand up to 1 m proud of the blockout:
        # they collide as their own triangles; neither reaches into a gate's clear opening (2026-12-13, Claude)
        runpy.run_path(str(Path(__file__).parent / 'Collision' / 'exterior_fit.py'))['solidify'](
            ['Door_GateB1v2', 'Door_GateHardwareV2'], save=False)
        # 2. the designation moves onto the header fascia
        move(rec, labels['Induction_UpperGateMark'], (FACE_X - 130, 1400, TOP + 142), 180)
        # 3. whole kit pieces, mounted on the frame (all outside the opening)
        xf = FACE_X - 120
        for side, y in (('L', Y0 - 85), ('R', Y1 + 85)):
            # hydraulic rams that drive the leaves, standing on the jamb plinths
            kit(rec, 'Gate01Ram' + side, 'SRTUCTURE/DOOR_FRAME/SM_DOOR_03_BRACKET_01', (xf - 26, y, FLOOR + 120), (0, 0, 0), (1.3, 1.3, 1.6))
            # work lamps on the header, angled down at the threshold
            kit(rec, 'Gate01Lamp' + side, 'PROP/LAMP/SM_LAMP_03', (xf - 12, Y0 + 170 if side == 'L' else Y1 - 170, TOP + 40), (0, 0, 90), (1.2, 1.2, 1.2))
        # 4. the centre door gets the same frame, sized to its 6 m x 7 m opening (header carries a lit blue line)
        bake(centre_portal(), mats, rec)
        for side, y in (('L', -170), ('R', 170)):
            kit(rec, 'CentreLamp' + side, 'PROP/LAMP/SM_LAMP_03', (xf - 12, y, 740), (0, 0, 90), (1.1, 1.1, 1.1))
        # door control beside the left jamb, at hand height
        kit(rec, 'Gate01Panel', 'PROP/OTHERS/SM_PANEL_01', (xf - 2, Y0 - 120, FLOOR + 150), (0, 0, -90), (1.0, 1.0, 1.0))
        kit(rec, 'Gate01Scanner', 'PROP/LAMP/SM_SCANNER_01', (xf - 4, Y0 - 120, FLOOR + 235), (0, 0, -90), (1.0, 1.0, 1.0))
    finally:
        json.dump(full, open(RECORD, 'w'), indent=1)
    les.save_current_level()
    return dict(spawned=rec['spawned'], hidden=list(rec['hidden']), moved=list(rec['moved']))


def stage_revert_gate01():
    ensure_level()
    full = load_record()
    clear_gate01(full)
    json.dump(full, open(RECORD, 'w'), indent=1)
    les.save_current_level()
    return 'reverted'


if __name__ == '__main__' or True:
    result = {}
    try:
        for s in globals().get('STAGES', []):
            result[s] = globals()['stage_' + s]()
        open(OUT, 'w').write('ok ' + json.dumps(result))
    except Exception:
        open(OUT, 'w').write(traceback.format_exc())
