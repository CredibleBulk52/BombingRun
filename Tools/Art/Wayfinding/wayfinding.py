"""Blue base route markers: the one script that owns them (Docs/Induction/Wayfinding/Standard.md).

Run inside the editor with Lvl_BRInduction_BlueFidelity open and Play off:

    import runpy
    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Wayfinding/wayfinding.py', init_globals={'STAGES': ['kit', 'place']})

Stages
    kit      build the kit meshes in /Game/BombingRun/Induction/Wayfinding (floor chevrons, sign panel, wall arrows)
    rebake   rebuild the two baked meshes that carried wrong arrows (SM_TH_Floor, SM_PH_Finishes) from their scripts
    place    remove what this script placed before, then place every sign and floor chevron set, hide the cues the
             audit replaced and re-word the labels it renamed; saves the level
    revert   remove everything placed, un-hide and restore the old text (from record.json); saves the level
    probe    traces only: where every sign would go, without placing anything

Signs and chevrons sit on surfaces found by line traces, 0.8 cm proud of the wall or 0.5 cm above the floor, with
collision off: routes and collision do not change. Output: Saved/wayfinding_out.txt.
"""
import json
import math
import os
import runpy
import traceback

import unreal as ue

ROOT = 'C:/Dev/BombingRun'
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else ROOT + '/Tools/Art/Wayfinding'
OUT = ROOT + '/Saved/wayfinding_out.txt'
RECORD = os.path.join(HERE, 'record.json')
ASSET_DIR = '/Game/BombingRun/Induction/Wayfinding'
FOLDER = 'Induction/Wayfinding'
P = 'WF_'

db = ue.EditorAssetLibrary
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ues = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)

TH = runpy.run_path(ROOT + '/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': []})
Asm = TH['Asm']

# ---- the standard, as data ---------------------------------------------------------------------------------------
GOAL = 'CORE'                       # the only meaning of CORE on a sign
EYE = 240.0                         # sign centre above the local floor
TEXT_REF = 'CX_JunctionSign'        # font, material and colour come from Codex's junction sign

# Signs: label, trace start (x, y, floor z), trace yaw, top line (zone code + room), arrow as the reader sees it.
# The sign goes where the trace meets the wall and faces back along the trace. Arrow sides: in UE, facing +x the
# reader's right is +y; for a sign facing yaw f the reader's right is (sin f, -cos f).
SIGNS = [
    ('D1', (5800, 0, 0), 0, 'L0-B   COOLANT EXCHANGE', 'ahead'),            # inbound at D1, on the foyer pier
    ('Gate01', (5500, 1400, 400), 90, 'L4-A   TRANSFORMER HALL', 'left'),  # inbound at Gate 01, north wall
    ('THTurn', (8350, 1960, 400), 0, 'L4-B   EAST LINK', 'right'),           # east end of the hall: turn north
    ('D3', (5550, 4000, 400), 90, 'L4-C   PUMP HALL', 'left'),             # inbound at D3, north wall
    ('SideEntry', (9450, 4000, 400), -90, 'L4-C   SIDE ENTRY', 'left'),     # replaces CORE ACCESS N-2 (6.5 m up)
    ('D4', (5450, -1200, 400), 90, 'Z3   CONTROL WING', 'left'),           # inbound at D4
    ('Switchback', (3990, -1794, 400), 180, 'Z3   CONTROL WING', 'left'),   # replaces 03 / OPS > (pointed wrong)
    ('L4E', (8200, -1450, 400), 0, 'L4-E   GW-1 GALLERY', 'left'),         # beside the GW-1 portal
]
# Signs at fixed spots, where an earlier pass already chose the wall: the sump pass's two typed CORE arrows.
# label, centre on the wall face (x, y, z), facing yaw, top line, arrow.
FIXED_SIGNS = [
    ('SumpHeader', (8683, -2925, 44), 180, 'B-A   CRAWL STAIRS', 'right'),     # was Z5_Header_Sign0 'CORE   >'
    ('SumpRace', (8473, -1211, -309), -90, 'B-B   CRAWL MOUTH', 'left'),       # was Z5_Race_Sign0 '<  CORE'
]
# Floor chevron sets (amber, three chevrons): label, (x, y, floor z), yaw they point to.
CHEVRONS = [
    ('THTurn', (8400, 1620, 400), 90),       # where the hall's floor arrow pointed into the containment unit
    # The side entry and the GW-1 portal already have three-chevron sets baked into their floors (pump_hall.py
    # side_portal, amber; Codex's operations.py deck, white), pointing the right way: no second set here.
    ('L0Top', (7700, 3750, 400), 0),         # top of the ramp up from the spine: east to the side entry
    ('B1Link', (6450, 3750, 400), 0),        # arrival from the west link: east to the side entry
    ('Bridge', (13780, 0, 400), 180),        # on the walkway to the receiver: the only walking route to the goal
]
HIDE = ['PH_Mark_Core', 'Z3_ID22', 'Z5_Header_Sign0', 'Z5_Race_Sign0',
        'Z5_Race_Sign1']                                 # 'RETURN   >': an exit arrow (the standard has none)                      # replaced by the eye-height signs above
RETEXT = {                                              # labels that used CORE for something that is not the goal,
    'TH_Mark_Core': 'CONTAINMENT  02',                  # or a second name for the goal room
    'TH_DiagLabel': 'CONTAINMENT  02   FIELD MONITOR',
    'Z1_West': 'Z1   CORE',
    'Z5_Outlet_Sign3': 'Z1   CORE',
    'Z5_Outlet_Sign6': 'Z1   CORE',
    'Z3_ID01': 'Z1   CORE      +      SYSTEMS',          # was CORE / 02 + SYSTEMS
    'Z3_ID14': 'GW-1   GALLERY',                         # was CORE GALLERY: the gallery is not the goal
    'Z3_ID19': 'SERVICE',                                # was '<  SERVICE': only the CORE gets arrows
}


# ---- helpers -----------------------------------------------------------------------------------------------------
def labels():
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def load_record():
    return json.load(open(RECORD)) if os.path.exists(RECORD) else {}


def save_record(r):
    json.dump(r, open(RECORD, 'w'), indent=1)


def guard():
    assert not les.is_in_play_in_editor(), 'Play is running'
    w = ues.get_editor_world()
    assert w and w.get_name() == 'Lvl_BRInduction_BlueFidelity', w.get_name() if w else None


def bake_mesh(name, build, mats):
    a = Asm(name, (0, 0, 0))
    build(a)
    path = ASSET_DIR + '/' + name
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    mesh = ue.DynamicMesh()
    slots = []
    for i, (k, (verts, norms, uvs, tris)) in enumerate(a.parts.items()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs, triangles=tris), i)
        slots.append(ue.StaticMaterial(material_interface=mats[k], material_slot_name=k))
    opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                            enable_recompute_normals=False, enable_recompute_tangents=True)
    sm, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm, str(outcome)
    sm.set_editor_property('static_materials', slots)
    assert db.save_loaded_asset(sm)
    return path


CHEV = [(-18, -30), (-18, -20), (12, 0), (-18, 20), (-18, 30), (30, 0)]    # one chevron, 60 cm wide, pointing +x


def text_material():
    """The lower level's text material is lit, so a sign in shadow reads black on black. Ours is the same
    material made unlit: the glyphs glow in the sign's colour."""
    path = ASSET_DIR + '/M_WF_SignText'
    if db.does_asset_exist(path):
        return ue.load_asset(path)
    mel = ue.MaterialEditingLibrary
    m = db.duplicate_asset('/Engine/EngineMaterials/DefaultTextMaterialOpaque', path)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    vc = mel.get_material_property_input_node(m, ue.MaterialProperty.MP_BASE_COLOR)   # the vertex colour
    gain = mel.create_material_expression(m, ue.MaterialExpressionMultiply, -200, 300)
    gain.set_editor_property('const_b', 1.6)
    mel.connect_material_expressions(vc, 'RGB', gain, 'A')
    mel.connect_material_property(gain, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    assert db.save_loaded_asset(m)
    return m


def stage_kit():
    mats = dict(Amber=TH['amber'](),
                Panel=ue.load_asset('/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_KitPaintDark'))
    assert all(mats.values()), mats

    def floor_set(a):                                   # three chevrons 40 cm apart, 0.5..1.0 cm above the floor
        for du in (-40, 0, 40):
            a.zprism('Amber', .5, 1.0, [(u + du, v) for u, v in CHEV])

    def panel(a):                                       # 130 x 56 cm, face at local x 4, back 0.8 cm off the wall
        a.box('Panel', .8, 4, -65, 65, -28, 28)
        a.box('Amber', 4, 4.3, -63, 63, 23.5, 25)       # amber rule along the top edge

    def arrow(axis_pts):
        def f(a):
            a.prism('Amber', 'x', 4.3, 5.1, axis_pts)
        return f
    s = .55                                             # wall arrow: 33 cm wide chevron
    left = [(u * s, v * s) for u, v in CHEV]            # (y, z): points +y, the reader's left
    right = [(-u * s, v * s) for u, v in CHEV]
    up = [(v * s, u * s) for u, v in CHEV]
    out = [bake_mesh('SM_WF_FloorChevrons', floor_set, mats), bake_mesh('SM_WF_SignPanel', panel, mats),
           bake_mesh('SM_WF_ArrowLeft', arrow(left), mats), bake_mesh('SM_WF_ArrowRight', arrow(right), mats),
           bake_mesh('SM_WF_ArrowAhead', arrow(up), mats)]
    return out


def trace(world, s, e, ignore):
    r = ue.SystemLibrary.line_trace_single(world, ue.Vector(*s), ue.Vector(*e), ue.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                           True, ignore, ue.DrawDebugTrace.NONE, True)
    t = r.to_tuple() if r else None
    if not t or not t[0]:
        return None
    return t[4], t[6], t[9]                             # location, impact normal, actor


_MESHES = {}


def visual_hit(start, end):
    """Nearest render-triangle hit on start->end among visible static meshes, collision or not (cladding,
    pilasters and blockout shells have none, so a line trace walks straight through them)."""
    lo = [min(start[i], end[i]) - 5 for i in range(3)]
    hi = [max(start[i], end[i]) + 5 for i in range(3)]
    best = None
    for a in eas.get_all_level_actors():
        if not isinstance(a, ue.StaticMeshActor) or a.get_actor_label().startswith(P) or a.is_hidden_ed() \
                or a.get_editor_property('hidden'):
            continue
        o, e = a.get_actor_bounds(False)
        if any(o.to_tuple()[i] + e.to_tuple()[i] < lo[i] or o.to_tuple()[i] - e.to_tuple()[i] > hi[i] for i in range(3)):
            continue
        sm = a.static_mesh_component.static_mesh
        if not sm:
            continue
        key = sm.get_path_name()
        if key not in _MESHES:
            m = ue.DynamicMesh()
            ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, m, ue.GeometryScriptCopyMeshFromAssetOptions(),
                                                                    ue.GeometryScriptMeshReadLOD())
            bvh = ue.GeometryScript_MeshSpatial.build_bvh_for_mesh(m)
            _MESHES[key] = (m, next(b for b in (bvh if isinstance(bvh, tuple) else (bvh,)) if isinstance(b, ue.GeometryScriptDynamicMeshBVH)))
        m, bvh = _MESHES[key]
        t = a.get_actor_transform()
        ls, le = t.inverse_transform_location(ue.Vector(*start)), t.inverse_transform_location(ue.Vector(*end))
        d = le - ls
        r = ue.GeometryScript_MeshSpatial.find_nearest_ray_intersection_with_mesh(
            m, bvh, ls, d.normal(), ue.GeometryScriptSpatialQueryOptions())
        hit = next(x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, ue.GeometryScriptRayHitResult))
        if not hit.get_editor_property('hit'):
            continue
        wp = t.transform_location(hit.get_editor_property('hit_position'))
        dist = math.dist(start, (wp.x, wp.y, wp.z))
        if dist <= math.dist(start, end) and (best is None or dist < best[0]):
            best = (dist, wp, a.get_actor_label())
    return best


def wall_hit(world, s, e, ignore):
    """Collision trace, then pulled forward to any visible surface in front of it."""
    h = trace(world, s, e, ignore)
    if not h:
        return None
    loc = h[0]
    v = visual_hit(s, (loc.x, loc.y, loc.z))
    if v and math.dist(s, (loc.x, loc.y, loc.z)) - v[0] > .5:
        return v[1], h[1], None, v[2]
    return loc, h[1], h[2], None


def sign_spots(world, ignore):
    spots = []
    for name, (x, y, fz), yaw, top, arrow in SIGNS:
        z = fz + EYE
        d = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
        h = wall_hit(world, (x, y, z), (x + d[0] * 1500, y + d[1] * 1500, z), ignore)
        assert h, 'no wall for ' + name
        loc, n, act, vis = h
        face = math.degrees(math.atan2(n.y, n.x))
        spots.append(dict(name=name, loc=(loc.x, loc.y, loc.z), face=round(face, 1), nz=round(n.z, 2), top=top,
                          arrow=arrow, hit=vis or (act.get_actor_label() if act else None),
                          dist=round(math.hypot(loc.x - x, loc.y - y))))
    for name, (x, y, z), face, top, arrow in FIXED_SIGNS:
        n = (math.cos(math.radians(face)), math.sin(math.radians(face)))
        h = wall_hit(world, (x + n[0] * 30, y + n[1] * 30, z), (x - n[0] * 30, y - n[1] * 30, z), ignore)
        assert h, 'no wall for ' + name
        spots.append(dict(name=name, loc=(h[0].x, h[0].y, z), face=face, nz=round(h[1].z, 2), top=top, arrow=arrow,
                          hit=h[3] or (h[2].get_actor_label() if h[2] else None), dist=round(math.hypot(h[0].x - x, h[0].y - y), 1)))
    return spots


def floor_spots(world, ignore):
    spots = []
    for name, (x, y, fz), yaw in CHEVRONS:
        h = trace(world, (x, y, fz + 120), (x, y, fz - 120), ignore)
        assert h, 'no floor for ' + name
        loc, n, act = h
        # the traces find the collision floor; the visible plates and lane strips of the halls sit up to 4.4 cm above
        # it (they have no collision of their own), so lift the chevrons clear of them
        lift = 4.4 if act and act.get_actor_label().startswith('Block_') else 0.0
        spots.append(dict(name=name, loc=(x, y, loc.z + lift), yaw=yaw, hit=act.get_actor_label() if act else None,
                          nz=round(n.z, 2)))
    return spots


def stage_probe():
    guard()
    w = ues.get_editor_world()
    ign = [a for l, a in labels().items() if l.startswith(P)]
    return dict(signs=sign_spots(w, ign), floors=floor_spots(w, ign))


def spawn_mesh(rec, label, path, loc, yaw, folder, scale=(1, 1, 1)):
    a = eas.spawn_actor_from_object(ue.load_asset(path), ue.Vector(*loc), ue.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_actor_scale3d(ue.Vector(*scale))
    a.set_actor_enable_collision(False)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.static_mesh_component.set_editor_property('cast_shadow', False)
    rec['spawned'].append(label)
    return a


def spawn_text(rec, label, text, loc, yaw, size, ref, folder):
    a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(*loc), ue.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    t = a.text_render
    t.set_text(text)
    t.set_world_size(size)
    t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
    t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
    t.set_text_material(text_material())
    t.set_font(ref.font)
    t.set_text_render_color(ref.text_render_color)
    a.set_actor_enable_collision(False)
    rec['spawned'].append(label)
    return a


def width(text, size):
    return len(text) * size * .62


def place_sign(rec, s, ref):
    """Panel on the wall, the zone/room line on top, CORE below with the amber chevron on the side it points."""
    yaw = s['face']
    fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ly = (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))       # panel +y (the reader's left)
    base = s['loc']
    folder = FOLDER + '/Signs/' + s['name']

    def at(dx, dy, dz):
        return (base[0] + fx * dx + ly[0] * dy, base[1] + fy * dx + ly[1] * dy, base[2] + dz)
    wtop, wgoal = width(s['top'], 12), width(GOAL, 24)
    half = max(wtop / 2, wgoal / 2 + 48) + 18
    spawn_mesh(rec, P + s['name'] + '_Panel', ASSET_DIR + '/SM_WF_SignPanel', at(0, 0, 0), yaw, folder,
               (1, half / 65, 1))
    spawn_text(rec, P + s['name'] + '_Room', s['top'], at(4.6, 0, 12), yaw, 12, ref, folder)
    gy = {'left': -14, 'right': 14, 'ahead': 14}[s['arrow']]                # CORE shifts away from its arrow
    spawn_text(rec, P + s['name'] + '_Goal', GOAL, at(4.6, gy, -10), yaw, 24, ref, folder)
    ay = {'left': gy + wgoal / 2 + 24, 'right': gy - wgoal / 2 - 24, 'ahead': gy - wgoal / 2 - 24}[s['arrow']]
    path = ASSET_DIR + '/SM_WF_Arrow' + {'left': 'Left', 'right': 'Right', 'ahead': 'Ahead'}[s['arrow']]
    spawn_mesh(rec, P + s['name'] + '_Arrow', path, at(0, ay, -10), yaw, folder)


def clear(rec, by_label):
    for l in rec.get('spawned', []):
        a = by_label.get(l)
        if a:
            eas.destroy_actor(a)
    for l, was in rec.get('hidden', {}).items():
        a = by_label.get(l)
        if a:
            a.set_actor_hidden_in_game(was)
    for l, old in rec.get('text', {}).items():
        a = by_label.get(l)
        if a:
            a.text_render.set_text(old)
    return dict(spawned=[], hidden={}, text={})


def stage_place():
    guard()
    rec = load_record()
    lab = labels()
    rec = clear(rec, lab)
    save_record(rec)
    lab = labels()
    w = ues.get_editor_world()
    ref = lab[TEXT_REF].text_render
    signs = sign_spots(w, [])
    floors = floor_spots(w, [])
    try:
        for s in signs:
            place_sign(rec, s, ref)
        for f in floors:
            spawn_mesh(rec, P + 'Chevrons_' + f['name'], ASSET_DIR + '/SM_WF_FloorChevrons', f['loc'], f['yaw'],
                       FOLDER + '/Floor')
        for l in HIDE:
            a = lab[l]
            rec['hidden'][l] = bool(a.get_editor_property('hidden'))
            a.set_actor_hidden_in_game(True)
        for l, text in RETEXT.items():
            a = lab[l]
            old = str(a.text_render.get_editor_property('text'))
            assert 'CORE' in old or '<' in old, (l, old)    # only labels that misuse CORE or carry a stray arrow
            rec['text'][l] = old
            a.text_render.set_text(text)
    finally:
        save_record(rec)
    les.save_current_level()
    return dict(signs=signs, floors=floors, spawned=len(rec['spawned']))


def sign_cameras(dist=330, drop=70):
    """A screenshot camera square-on to every placed sign, pulled back along its normal until clear."""
    w = ues.get_editor_world()
    cams = {}
    for l, a in labels().items():
        if not (l.startswith(P) and l.endswith('_Panel')):
            continue
        p, yaw = a.get_actor_location(), a.get_actor_rotation().yaw
        n = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
        s = (p.x + n[0] * 10, p.y + n[1] * 10, p.z - drop)
        h = trace(w, s, (s[0] + n[0] * dist, s[1] + n[1] * dist, s[2]), [a])
        d = min(dist, math.hypot(h[0].x - s[0], h[0].y - s[1]) - 30) if h else dist
        cams[l[len(P):-6]] = ((s[0] + n[0] * d, s[1] + n[1] * d, s[2]),
                              (round(math.degrees(math.atan2(drop, d + 10)), 1), (yaw + 180) % 360))
    return cams


def stage_verify():
    """The audit re-run: every visible text that says CORE, every sign's parts and its gap to the wall, every
    chevron set's height above the floor, and the hidden / re-worded cues."""
    w = ues.get_editor_world()
    lab = labels()
    rec = load_record()
    out = dict(core_texts=[], other_arrows=[], signs={}, floors={}, hidden={}, text={})
    for l, a in lab.items():
        if not isinstance(a, ue.TextRenderActor) or a.is_hidden_ed() or a.get_editor_property('hidden'):
            continue
        t = str(a.text_render.get_editor_property('text'))
        p = a.get_actor_location()
        row = (l, t, round(p.x), round(p.y), round(p.z), round(a.get_actor_rotation().yaw))
        if 'CORE' in t.upper():
            out['core_texts'].append(row)
        elif '<' in t or '>' in t:
            out['other_arrows'].append(row)
    for name, *_ in SIGNS + FIXED_SIGNS:
        parts = [k for k in ('Panel', 'Room', 'Goal', 'Arrow') if P + name + '_' + k in lab]
        pan = lab.get(P + name + '_Panel')
        gap = None
        if pan:
            q, yaw = pan.get_actor_location(), pan.get_actor_rotation().yaw
            n = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
            h = trace(w, (q.x + n[0] * 40, q.y + n[1] * 40, q.z), (q.x - n[0] * 40, q.y - n[1] * 40, q.z), [pan])
            if h:
                gap = round((q.x - h[0].x) * n[0] + (q.y - h[0].y) * n[1] + .8, 2)  # panel back to the wall
        out['signs'][name] = dict(parts=parts, back_gap_cm=gap)
    for name, (x, y, fz), yaw in CHEVRONS:
        c = lab.get(P + 'Chevrons_' + name)
        h = trace(w, (x, y, fz + 120), (x, y, fz - 120), [c] if c else [])
        out['floors'][name] = dict(present=bool(c), above_collision_cm=round(c.get_actor_location().z + .5 - h[0].z, 2)
                                   if c and h else None)
    for l in HIDE:
        a = lab.get(l)
        out['hidden'][l] = bool(a and a.get_editor_property('hidden'))
    for l, t in RETEXT.items():
        a = lab.get(l)
        out['text'][l] = str(a.text_render.get_editor_property('text')) == t if a else None
    out['recorded'] = len(rec.get('spawned', []))
    return out


def stage_concourse():
    """Codex's concourse deck carries three chevron sets (operations.py deck()); they are amber now. Rebuilds
    SM_Z3_Concourse in place the way operations.py bake() does, without its study-map check: only the one
    mesh, materials loaded rather than rebuilt, no collision."""
    guard()
    ops = runpy.run_path(ROOT + '/Tools/Art/ControlWing/operations.py', init_globals={})
    mats = ops['materials'](False)
    name, pos, func = next(g for g in ops['groups'] if g[0] == 'Concourse')
    sm = ue.load_asset(ops['targets'][name])
    before = sm.get_num_triangles(0)
    a = ops['A'](name, pos)
    func(a)
    mesh = ue.DynamicMesh()
    slots = []
    for i, (key, (verts, norms, uvs, tris)) in enumerate(a.parts.items()):
        mesh.append_buffers_to_mesh(ue.GeometryScriptSimpleMeshBuffers(vertices=verts, normals=norms, uv0=uvs,
                                                                       triangles=tris), i)
        slots.append(ue.StaticMaterial(material_interface=mats[key], material_slot_name=key))
    opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False, enable_recompute_tangents=True,
                                                   replace_materials=True,
                                                   new_materials=[s.material_interface for s in slots])
    _, status = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD(),
                                                                      False)
    assert status == ue.GeometryScriptOutcomePins.SUCCESS, status
    sm.set_editor_property('static_materials', slots)
    assert db.save_loaded_asset(sm)
    return dict(before=before, after=sm.get_num_triangles(0), slots=[str(s.material_slot_name) for s in slots])


def stage_revert():
    guard()
    rec = clear(load_record(), labels())
    save_record(rec)
    les.save_current_level()
    return 'reverted'


def stage_rebake():
    """The transformer hall floor (its arrow into the containment unit) and the pump hall finishes (the end-wall
    chevrons): rebuilt in place by their own scripts, which no longer draw those arrows."""
    th = runpy.run_path(ROOT + '/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': ['rebake'], 'REBAKE': ['Floor']})
    ph = runpy.run_path(ROOT + '/Tools/Art/PumpHall/pump_hall.py', init_globals={'STAGES': []})
    return dict(th=open(ROOT + '/Saved/transformer_hall_out.txt').read()[:200], ph=ph['rebake_in_place']('Finishes'))


result = {}
try:
    for st in globals().get('STAGES', []):
        result[st] = globals()['stage_' + st]()
    open(OUT, 'w').write('ok ' + json.dumps(result, default=str))
except Exception:
    open(OUT, 'w').write(traceback.format_exc())
    raise
