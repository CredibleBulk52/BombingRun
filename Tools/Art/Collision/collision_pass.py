"""Collision and physical-integrity pass for our Induction areas (Transformer Hall, L4-B links, L4-C pump hall, ramp to
L0, Z3 control wing). Works in Lvl_BRInduction_BlueFidelity only; never touches Lvl_BRInduction_SpatialArt or any
Codex actor (CX_, Z1_, Z3_, Kiln_).

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/collision_pass.py', init_globals={'STAGES': ['guards', 'proxies']})

2026-12-13: our own art (TH_, PH_, CW_) no longer uses COL_ twins. Its collision is built by the area scripts
(TransformerHall, PumpHall, ControlWing) through solid.py, and the lifted ceiling steel is built lifted by those
scripts too (migrate_to_scripts.py did the switch). This file now keeps: the COL_ twins over Codex's Z3_ art, the
guard switch-off and the ceiling slots (COL_Slot_ blockout pieces) the lifted steel sits in.

Stages (each re-runnable; 'revert' undoes everything this file did, from record.json)
  guards   open the recesses (decision b2): hide the invisible guard planes and switch their collision off
  proxies  give visible art real collision without editing the art: for each target actor, duplicate its mesh into
           /Game/BombingRun/Induction/Collision/SMC_<label> and place a hidden BlockAll copy at the same transform.
           Our baked art (/Game/BombingRun/...) collides as its own triangles (complex as simple): much of it is
           concave and a convex shape round it would be an invisible wall. Pack props (consoles, cabinets, crates)
           get up to KIT_MAX fitted boxes, capsules and spheres, so buttons and fasteners fold away.
  doors    solid door leaves: boxes inside BP_InductionSlideDoor (see stage_doors); removes the old level boxes
  raise_   lift the pump hall and control wing beams and bay panels into slots cut in the ceiling blocks
  revert   remove every proxy and restore every guard, slot and lifted piece

Milestone before this pass: Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreCollision.
"""
import json
import os
import time
import traceback

import unreal as ue

LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
COL_DIR = '/Game/BombingRun/Induction/Collision'
FOLDER = 'Induction/Collision'
RECORD = 'C:/Dev/BombingRun/Tools/Art/Collision/record.json'
OUT = 'C:/Dev/BombingRun/Saved/collision_pass_out.txt'
P = 'COL_'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
GC = ue.GeometryScript_Collision

# decision b2: every invisible guard plane in our areas goes (the server-room glass and the stair rails stay: they
# are visible glass and handrails)
GUARDS = ['TH_Guard_T1', 'TH_Guard_T2', 'TH_Guard_Switchgear', 'TH_Guard_Door',
          'PH_Guard_C1', 'PH_Guard_C2', 'PH_Guard_C3',
          'PH_Guard2_lbay_Ww0', 'PH_Guard2_lbay_Ww1', 'PH_Guard2_lbay_Ww2', 'PH_Guard2_lbay_We0', 'PH_Guard2_lbay_We1',
          'PH_Guard2_lbay_Ew0', 'PH_Guard2_lbay_Ee0', 'PH_Guard2_niche_S1', 'PH_Guard2_niche_S2', 'PH_Guard2_niche_S3']
GUARDS += globals().get('EXTRA_GUARDS', [])

# visible art that gets fitted collision. Left out on purpose: floor overlays within 6 cm of the slab (folded into
# the floor), fan rotors (inside their machinery's envelope), spark and arc effects, text labels.
TARGETS = []          # our own art: collision now comes from the build scripts (see the note at the top)
# Codex's Operations art in the control wing (its recess guards go with b2): separate COL_ actors only, the art itself
# is never edited. Cables, lamps, scanners, track lights and connection boxes are fine detail and left out.
TARGETS += ['Z3_Network', 'Z3_Coffers', 'Z3_Switchback', 'Z3_Transfer',
            'Z3_Hardware001', 'Z3_Hardware006', 'Z3_Hardware018', 'Z3_Hardware019', 'Z3_Hardware020',
            'Z3_Hardware021', 'Z3_Hardware025', 'Z3_Hardware029', 'Z3_Hardware033',
            'Z3_Hardware037', 'Z3_Hardware040', 'Z3_Hardware043',
            'Z3_Hardware075', 'Z3_Hardware077', 'Z3_Hardware081', 'Z3_Hardware082', 'Z3_Hardware083', 'Z3_Hardware084']
GUARDS += ['CW_Guard_R1', 'CW_Guard_R2', 'CW_Guard_R3']
# a1: ceiling steel raised into slots (stage raise_) and then made solid like the rest
# (PH_Beams, PH_Rack, CW beams and bay panels: solid and lifted by their build scripts now)
TARGETS += globals().get('EXTRA_TARGETS', [])
ONLY = globals().get('ONLY')            # optional subset of TARGETS for a test run
MAX_SHAPES = globals().get('MAX_SHAPES', 400)
METHOD = globals().get('METHOD', 'MIN_VOLUME_SHAPES')
KIT_MAX = globals().get('KIT_MAX', 32)     # pack meshes (consoles, cabinets): body, housings and supports, not buttons

DOORS = ['CW_D4Door', 'Blue_ServiceHatch']


def log(*a):
    with open(OUT, 'a') as f:
        f.write(' '.join(str(x) for x in a) + '\n')


def ensure_level():
    assert les.get_current_level().get_outermost().get_name() == LEVEL, 'open ' + LEVEL
    assert not les.is_in_play_in_editor()


def own():
    lvl = les.get_current_level()
    out = {}
    for a in eas.get_all_level_actors():
        if a.get_level() == lvl and (a.get_actor_label() not in out or isinstance(a, ue.StaticMeshActor)):
            out[a.get_actor_label()] = a
    return out


def load_record():
    return json.load(open(RECORD)) if os.path.exists(RECORD) else {}


def save_record(r):
    json.dump(r, open(RECORD, 'w'), indent=1)


# ---- guards ---------------------------------------------------------------------------------------------------
def stage_guards():
    full = load_record()
    rec = full.setdefault('guards', {})
    labels = own()
    for g in GUARDS:
        a = labels.get(g)
        if not a or g in rec:
            continue
        rec[g] = dict(collision=a.get_actor_enable_collision())
        a.modify()
        a.set_actor_enable_collision(False)
    save_record(full)
    return len(rec)


# ---- proxies --------------------------------------------------------------------------------------------------
def options(max_shapes=None):
    o = ue.GeometryScriptCollisionFromMeshOptions()
    o.method = getattr(ue.GeometryScriptCollisionGenerationMethod, METHOD)
    o.auto_detect_boxes = True
    o.auto_detect_capsules = True
    o.auto_detect_spheres = True
    o.max_shape_count = max_shapes or MAX_SHAPES
    o.min_thickness = 2.0
    o.remove_fully_contained_shapes = True
    return o


def make_asset(label, src):
    path = COL_DIR + '/SMC_' + label
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    sm = db.duplicate_asset(src.get_path_name().split('.')[0], path)
    assert sm, path
    dm = ue.DynamicMesh()
    r = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, ue.GeometryScriptCopyMeshFromAssetOptions(),
                                                                 ue.GeometryScriptMeshReadLOD())
    dm = r[0] if isinstance(r, tuple) else r
    own_art = src.get_path_name().startswith('/Game/BombingRun/')
    bs = sm.get_editor_property('body_setup')
    if own_art:
        # baked architecture and machinery: many parts are concave (ribs with haunched ends, bent pipe runs, raking
        # walls), and a convex shape around one of those would be an invisible barrier. Their own triangles are the
        # collision instead, for players, the ball and shots alike.
        ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem).remove_collisions(sm)
        bs.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        n = 'complex'
    else:
        # pack props (consoles, cabinets, crates): fitted boxes, capsules and spheres for the body, housings and
        # supports; buttons and fasteners fall below the shape budget and are folded away
        GC.set_static_mesh_collision_from_mesh(dm, sm, options(KIT_MAX))
        bs.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_DEFAULT)
        n = GC.get_simple_collision_shape_count(GC.get_simple_collision_from_static_mesh(sm))
    sm.post_edit_change() if hasattr(sm, 'post_edit_change') else None
    assert db.save_loaded_asset(sm)
    return sm, n


def spawn_proxy(label, sm, art):
    c = art.get_component_by_class(ue.StaticMeshComponent)
    t = c.get_world_transform()
    p = eas.spawn_actor_from_object(sm, t.translation, t.rotation.rotator())
    p.set_actor_scale3d(t.scale3d)
    p.set_actor_label(P + label)
    p.set_folder_path(FOLDER)
    pc = p.static_mesh_component
    pc.set_collision_profile_name('BlockAll')
    pc.set_visibility(False, True)
    p.set_actor_hidden_in_game(True)
    pc.set_editor_property('cast_shadow', False)
    return p


def stage_proxies():
    full = load_record()
    rec = full.setdefault('proxies', {})
    labels = own()
    res = {}
    for label in TARGETS:
        if ONLY and label not in ONLY:
            continue
        art = labels.get(label)
        if not art:
            res[label] = 'missing'
            continue
        smc = art.get_component_by_class(ue.StaticMeshComponent)
        if not smc or not smc.static_mesh:
            res[label] = 'no mesh (%s)' % art.get_class().get_name()
            continue
        old = labels.get(P + label)
        if old:
            eas.destroy_actor(old)
        t0 = time.time()
        src = smc.static_mesh
        sm, n = make_asset(label, src)
        spawn_proxy(label, sm, art)
        rec[label] = dict(asset=COL_DIR + '/SMC_' + label, shapes=n)
        res[label] = [n, round(time.time() - t0, 1)]
        log('proxy', label, n, res[label][1])
        save_record(full)
    return res


# ---- doors ----------------------------------------------------------------------------------------------------
def stage_doors():
    """Solid door leaves (decision d). The collision lives in BP_InductionSlideDoor itself: LeafACollision and
    LeafBCollision are hidden BlockAll boxes fitted to each leaf panel and parented to the leaf, so they slide with it.
    (A level actor cannot stay attached to a component inside a Blueprint instance: it falls back to the door's root and
    does not move, which is why the earlier COL_<door>_Leaf boxes are removed here.) The leaves themselves keep
    NoCollision. The same Blueprint's tick now opens for the ball and the teleport disc as well as pawns. Revert the
    Blueprint with git: git checkout -- Content/BombingRun/Induction/Architecture/BP_InductionSlideDoor.uasset"""
    full = load_record()
    labels = own()
    gone = []
    for name in list(full.get('doors', [])) + [P + d + '_Leaf' + k for d in DOORS for k in 'AB']:
        a = labels.get(name)
        if a:
            eas.destroy_actor(a)
            gone.append(name)
    full['doors'] = []
    save_record(full)
    return dict(removed=gone)


# ---- raise: ceiling steel lifted into slots cut in the ceiling slab, so it can be solid and keep the headroom ----
# actor label: (dz, slot boxes   -- dz is 0 now: the build scripts make the steel at its lifted height (x0, x1, y0, y1, z0, z1) cut out of the ceiling blocks above it)
RAISE = {
    'PH_Beams': (0.0, [(5715, 5805, 3570, 4430, 1200, 1292), (7205, 7295, 3570, 4430, 1200, 1292),
                        (8825, 8915, 3570, 4430, 1200, 1292)]),
    'CW_BeamBoundary': (0.0, [(6735, 6861, -1903, -900, 1200, 1292)]),
    'CW_BeamShaft': (0.0, [(6797, 7803, -2101, -1975, 1200, 1292)]),
}
for _k in ('00', '01', '02', '10', '11', '12'):
    RAISE['CW_BayD_' + _k] = (0.0, [])
    RAISE['CW_BayE_' + _k] = (0.0, [])
RAISE['CW_BayD_00'] = (0.0, [(5500, 6700, -1500, -950, 1500, 1556)])
RAISE['CW_BayE_00'] = (0.0, [(6950, 8150, -1500, -950, 1500, 1556)])


def subtract(s, c):
    """Box s minus box c, as up to six boxes (x0, x1, y0, y1, z0, z1)."""
    if not (s[0] < c[1] and c[0] < s[1] and s[2] < c[3] and c[2] < s[3] and s[4] < c[5] and c[4] < s[5]):
        return [s]
    out, r = [], list(s)
    for ax in range(3):
        lo, hi = 2 * ax, 2 * ax + 1
        if r[lo] < c[lo]:
            p = list(r); p[hi] = c[lo]; out.append(p); r[lo] = c[lo]
        if r[hi] > c[hi]:
            p = list(r); p[lo] = c[hi]; out.append(p); r[hi] = c[hi]
    return [o for o in out if min(o[1] - o[0], o[3] - o[2], o[5] - o[4]) > 0.5]


def cube_box(a):
    l, sc = a.get_actor_location(), a.get_actor_scale3d()
    return [l.x - 50 * sc.x, l.x + 50 * sc.x, l.y - 50 * sc.y, l.y + 50 * sc.y, l.z - 50 * sc.z, l.z + 50 * sc.z]


def stage_raise():
    full = load_record()
    rec = full.setdefault('raise', dict(moved={}, carved={}, pieces=[]))
    labels = own()
    slots = [b for _, (_, bs) in RAISE.items() for b in bs]
    for a in list(labels.values()):
        c = a.get_component_by_class(ue.StaticMeshComponent) if isinstance(a, ue.StaticMeshActor) else None
        l = a.get_actor_label()
        if not c or not c.static_mesh or c.static_mesh.get_name() != 'Cube' or l in rec['carved'] or l.startswith(P):
            continue
        if not a.get_actor_enable_collision() or abs(a.get_actor_rotation().yaw) > .01:
            continue
        box = cube_box(a)
        solids = [box]
        for sb in slots:
            solids = [q for sl in solids for q in subtract(sl, sb)]
        if solids == [box]:
            continue
        rec['carved'][l] = dict(visible=c.is_visible(), hidden=a.hidden, collision=True)
        for i, q in enumerate(solids):
            p = eas.spawn_actor_from_object(c.static_mesh, ue.Vector((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[4] + q[5]) / 2))
            p.set_actor_scale3d(ue.Vector((q[1] - q[0]) / 100, (q[3] - q[2]) / 100, (q[5] - q[4]) / 100))
            p.set_actor_label(P + 'Slot_' + l + '_' + str(i))
            p.set_folder_path(FOLDER + '/Slots')
            p.static_mesh_component.set_material(0, c.get_material(0))
            p.static_mesh_component.set_collision_profile_name(c.get_collision_profile_name())
            # the pieces stand in for the block, so they keep its look: a visible block was a real wall or ceiling
            # (2026-12-13: all pieces had ended up hidden, which opened see-through holes; slot_visibility.py repairs)
            p.static_mesh_component.set_visibility(c.is_visible(), True)
            p.set_actor_hidden_in_game(a.hidden)
            rec['pieces'].append(p.get_actor_label())
        a.modify()
        c.set_visibility(False, True)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(False)
        save_record(full)
    for l, (dz, _) in RAISE.items():
        a = labels.get(l)
        if not a or l in rec['moved']:
            continue
        loc = a.get_actor_location()
        rec['moved'][l] = [loc.x, loc.y, loc.z]
        a.modify()
        a.set_actor_location(ue.Vector(loc.x, loc.y, loc.z + dz), False, False)
    save_record(full)
    return dict(carved=list(rec['carved']), moved=len(rec['moved']))


# ---- revert ---------------------------------------------------------------------------------------------------
def stage_revert():
    full = load_record()
    labels = own()
    for g, r in full.get('guards', {}).items():
        a = labels.get(g)
        if a:
            a.modify()
            a.set_actor_enable_collision(r['collision'])
    for label in list(full.get('proxies', {})) + [n[len(P):] for n in full.get('doors', [])]:
        a = labels.get(P + label)
        if a:
            eas.destroy_actor(a)
    for label, r in full.get('proxies', {}).items():
        if db.does_asset_exist(r['asset']):
            db.delete_asset(r['asset'])
    rz = full.get('raise', {})
    for l in rz.get('pieces', []):
        a = labels.get(l)
        if a:
            eas.destroy_actor(a)
    for l, r in rz.get('carved', {}).items():
        a = labels.get(l)
        if a:
            a.modify()
            a.get_component_by_class(ue.StaticMeshComponent).set_visibility(r['visible'], True)
            a.set_actor_hidden_in_game(r['hidden'])
            a.set_actor_enable_collision(True)
    for l, xyz in rz.get('moved', {}).items():
        a = labels.get(l)
        if a:
            a.modify()
            a.set_actor_location(ue.Vector(*xyz), False, False)
    save_record({})
    return 'reverted'


STAGES = globals().get('STAGES', [])
if STAGES:
    ensure_level()
    result = {}
    try:
        for s in STAGES:
            result[s] = dict(guards=stage_guards, proxies=stage_proxies, doors=stage_doors, raise_=stage_raise, revert=stage_revert)[s]()
        les.save_current_level()
    except Exception:
        result['error'] = traceback.format_exc()[-1500:]
    log('result', json.dumps(result))
