"""Collision that lives with the art: the build scripts (TransformerHall, PumpHall, ControlWing) call this when they
bake or place a piece, so a rebuild recreates the collision. It replaces the hidden COL_ twins that
collision_pass.py placed over our art.

    S = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/solid.py')
    S['make_solid'](actor)                    # a placed pack (kit) mesh: swap to its solid copy, BlockAll

Baked meshes (our own SM_TH_ / SM_PH_ / SM_CW_ assets) need nothing from here: the build bakes them with
collide=True, which writes complex-as-simple collision into the asset (their own triangles are the collision, since
much of the architecture is concave and a convex hull round it would be an invisible wall).

Pack meshes are shared with every other use of the pack, so their collision is never edited. Instead each pack mesh
we want solid gets one copy, /Game/BombingRun/Induction/Collision/Kit/SMK_<mesh name>, with up to KIT_MAX fitted
boxes, capsules and spheres (body, housings and supports; buttons and fasteners fall below the budget), and the
placed actor shows that copy. Same triangles, same material slots, so it looks identical.
"""
import unreal as ue

KIT_DIR = '/Game/BombingRun/Induction/Collision/Kit'
KIT_MAX = 32
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
GC = ue.GeometryScript_Collision


def _options(max_shapes=KIT_MAX):
    o = ue.GeometryScriptCollisionFromMeshOptions()
    o.method = ue.GeometryScriptCollisionGenerationMethod.MIN_VOLUME_SHAPES
    o.auto_detect_boxes = True
    o.auto_detect_capsules = True
    o.auto_detect_spheres = True
    o.max_shape_count = max_shapes
    o.min_thickness = 2.0
    o.remove_fully_contained_shapes = True
    return o


def solid_copy(src, rebuild=False):
    """The solid copy of pack mesh src (made once, shared by every placement)."""
    if src.get_path_name().startswith(KIT_DIR + '/'):
        return src
    path = KIT_DIR + '/SMK_' + src.get_name()
    if db.does_asset_exist(path) and not rebuild:
        return ue.load_asset(path)
    if db.does_asset_exist(path):
        assert db.delete_asset(path), path
    sm = db.duplicate_asset(src.get_path_name().split('.')[0], path)
    assert sm, path
    dm = ue.DynamicMesh()
    r = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, ue.GeometryScriptCopyMeshFromAssetOptions(),
                                                                 ue.GeometryScriptMeshReadLOD())
    dm = r[0] if isinstance(r, tuple) else r
    GC.set_static_mesh_collision_from_mesh(dm, sm, _options())
    sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                               ue.CollisionTraceFlag.CTF_USE_DEFAULT)
    assert db.save_loaded_asset(sm)
    return sm


def make_solid(actor):
    """A placed kit actor: show its solid copy and block everything (players, ball, disc, shots). Material overrides
    on the component (repaints, screens) are kept."""
    c = actor.static_mesh_component
    mats = [c.get_material(i) for i in range(c.get_num_materials())]
    src = c.static_mesh
    sm = solid_copy(src)
    if sm != src:
        c.set_static_mesh(sm)
        for i, m in enumerate(mats):
            c.set_material(i, m)
    actor.set_actor_enable_collision(True)
    c.set_collision_profile_name('BlockAll')
    return sm


def seat(actor, axis, value, side):
    """Move a placed piece along axis ('x', 'y' or 'z') until its bounds' low side (side=-1) or high side (side=+1)
    lies on value: a wall box seated on its lining instead of half sunk into it."""
    o, e = actor.get_actor_bounds(False)
    i = 'xyz'.index(axis)
    edge = (o.x, o.y, o.z)[i] + side * (e.x, e.y, e.z)[i]
    d = [0.0, 0.0, 0.0]
    d[i] = value - edge
    l = actor.get_actor_location()
    actor.set_actor_location(ue.Vector(l.x + d[0], l.y + d[1], l.z + d[2]), False, False)
    return d[i]


def make_baked_solid(actor):
    """In-place equivalent of baking with collide=True, for a baked mesh already in the level (used once, to bring the
    live level in line with the scripts without rebuilding areas another pass has since built over)."""
    c = actor.static_mesh_component
    sm = c.static_mesh
    ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem).remove_collisions(sm)
    sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                               ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert db.save_loaded_asset(sm)
    actor.set_actor_enable_collision(True)
    c.set_collision_profile_name('BlockAll')
    return sm
