"""Roof revision for both Induction bases (main map Lvl_BRInduction_TransferCourt).

1. Stack C (the tallest cooling stack) leaves the roof centre line. From midfield it was a backboard: a throw that hit
   it dropped onto the roof (bank_sim.py: 90 of 7,560 sampled throws). It moves to STACK_C, behind the north tower
   mass, where the same sweep finds 3. Its mesh, collider and design are unchanged; only the position moves.
2. The roof paving is rebuilt over the whole current footprint. The old paving (SM_Long_paving) was made on the
   lengthened map from the short-room cell list, so most of the front roof showed bare blockout tops. The new cells
   come from the live roof collision (every 1 m cell whose top is the 20 m roof), so paving matches what players walk.
3. The service trenches follow the stack: the two stubs to the old centre spot go, one branch runs to the new spot.
   The flanged nozzles follow the trench.
4. A steel edge angle runs wherever the new paving ends. The old rim mesh stays for its collision lips (hidden).

Red is the same build turned 180 degrees: the Red_ twins use the same mesh assets, and the moved actors are placed at
(-x, -y). New assets are written beside the old ones (nothing is overwritten), so switching back is a mesh swap.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RoofRevision/roof_rev.py')
    ns['cells']()     # read the roof footprint (no changes)
    ns['bake']()      # write the new meshes
    ns['apply']()     # move the stacks and swap meshes on both bases
"""
import ast
import json
import math
import runpy
from pathlib import Path
from types import SimpleNamespace

import unreal as ue

ART = Path('C:/Dev/BombingRun/Tools/Art')
K = SimpleNamespace(**runpy.run_path(str(ART / 'induction_kit.py')))
FIT = runpy.run_path(str(ART / 'CollisionFit/stage.py'))
DEST = '/Game/BombingRun/Induction/Roof/'
CELLS_JSON = 'C:/Dev/BombingRun/Saved/RoofRevision/roof_cells.json'

ROOF, DECK = 2000.0, 2002.0
MONITOR = (12250.0, 14050.0, -1150.0, 1150.0)   # roof hole and its frame (as in LongCore shapes.paving)
OLD_C = (7400.0, 0.0)
STACK_C = (8200.0, 4300.0)
R_C = 375.0

W = 30.0
TRENCHES = [
    (5900.0, 9250.0, -1150.0 - W, -1150.0 + W),
    (5900.0, 9250.0, 1150.0 - W, 1150.0 + W),
    (6200.0 - W, 6200.0 + W, -1380.0, -1150.0 - W),
    (6200.0 - W, 6200.0 + W, 1150.0 + W, 1480.0),
    (STACK_C[0] - W, STACK_C[0] + W, 1150.0 + W, STACK_C[1] - R_C - 10.0),   # new branch to stack C
    (9250.0 - W, 9250.0 + W, -2500.0 - W, -1150.0 + W),
    (9250.0 - W, 9250.0 + W, 1150.0 - W, 2500.0 + W),
    (9250.0 + W, 9540.0, -2500.0 - W, -2500.0 + W),
    (9250.0 + W, 9540.0, 2500.0 - W, 2500.0 + W),
]
MOVES = {   # blue label -> new (x, y); z and rotation kept
    'Roof_StackC': STACK_C,
    'Blue_Stack_C': STACK_C,
}
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)


def _fn(name, env, changes=()):
    """Pull one function out of roof_pass.py without running that file (it would rebuild the old roof)."""
    src = (ART / 'roof_pass.py').read_text(encoding='utf-8-sig')
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name)
    code = ast.get_source_segment(src, node)
    for old, new in changes:
        assert old in code, (name, old)
        code = code.replace(old, new)
    exec(compile(code, 'roof_pass.py', 'exec'), env)
    return env[name]


def _env():
    return {'K': K, 'ue': ue, 'ROOF': ROOF, 'DECK': DECK, 'MONITOR': MONITOR, 'TRENCHES': TRENCHES, 'math': math,
            'P': SimpleNamespace(bake=lambda a: a)}


def _actors():
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


FURNITURE = {'Block_290', 'Block_293', 'Block_294', 'Block_298', 'Block_299'}


def _furniture(a):
    label = a.get_actor_label()
    if label.startswith(('Blue_Stack_', 'Study_')) or label in FURNITURE:
        return True
    if not isinstance(a, ue.StaticMeshActor):
        return True
    c = a.static_mesh_component
    return not c.is_visible()          # hidden colliders and study pieces


def cells():
    """1 m cells on the blue roof whose collision top is the roof level. Roof furniture (stacks, fans, switchgear,
    plant) is looked through, so the paving runs under it as before."""
    w = ue.EditorLevelLibrary.get_editor_world()
    out = []
    for i in range(53, 146):
        for j in range(-55, 55):
            x, y = i * 100.0 + 50.0, j * 100.0 + 50.0
            if 122 <= i < 141 and -12 <= j < 12:      # roof hole and its frame, exactly as the old paving
                continue
            if i < 88 and j < -35:                     # the yard drop (railing tops only)
                continue
            ignore = []
            for _ in range(6):
                h = ue.SystemLibrary.line_trace_single(w, ue.Vector(x, y, 6000.0), ue.Vector(x, y, 1000.0),
                                                       ue.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignore,
                                                       ue.DrawDebugTrace.NONE, True)
                t = h.to_tuple() if h else None
                if not t or not t[0]:
                    break
                z = t[4].z
                if z > ROOF + 1.0:
                    if _furniture(t[9]):   # plant standing on the roof: the paving runs under it
                        ignore.append(t[9])
                        continue
                    break                  # a wall or parapet: no paving inside it
                if abs(z - ROOF) < 1.0:
                    out.append((i, j))
                break
    Path(CELLS_JSON).parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(CELLS_JSON, 'w'))
    return len(out)


def _slots(path):
    return list(ue.load_asset(path).get_editor_property('static_materials'))


def _save(asm, name, slot_src):
    path = DEST + name
    src = {str(s.material_slot_name): s.material_interface for s in _slots(slot_src)}
    names = list(asm.parts.keys())
    missing = [n for n in names if n not in src]
    assert not missing, (name, missing)
    mesh = FIT['buffers'](ue, asm)
    db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    if db.does_asset_exist(path):
        sm = ue.load_asset(path)
        opts = ue.GeometryScriptCopyMeshToAssetOptions(enable_recompute_tangents=True)
        _, st = ue.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(mesh, sm, opts, ue.GeometryScriptMeshWriteLOD())
    else:
        opts = ue.GeometryScriptCreateNewStaticMeshAssetOptions(enable_collision=False, enable_nanite=False,
                                                                enable_recompute_normals=False,
                                                                enable_recompute_tangents=True)
        sm, st = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    assert sm and st == ue.GeometryScriptOutcomePins.SUCCESS, (name, st)
    sm.set_editor_property('static_materials',
                           [ue.StaticMaterial(material_interface=src[n], material_slot_name=n) for n in names])
    assert db.save_loaded_asset(sm, False), name
    return [name, sm.get_num_triangles(0)]


def _nozzles(env):
    a = K.Asm('Nozzles', (8000.0, 0.0, ROOF))
    hcyl = _fn('hcyl', env)
    for x, y0, y1 in ((6200.0, -1380.0, -1180.0), (6200.0, 1180.0, 1480.0)):
        yy = y0 if y0 < 0 else y1
        dy = -1.0 if y0 < 0 else 1.0
        hcyl(a, 'FSteel', x, DECK + 24.0, 18.0, [(yy - dy * 40.0, 1.0), (yy + dy * 6.0, 1.0)], n=12)
        hcyl(a, 'FSteelLight', x, DECK + 24.0, 25.0, [(yy - dy * 10.0, 1.0), (yy, 1.0)], n=12)
    # the new branch meets stack C's plinth on its -y side
    y = STACK_C[1] - R_C
    hcyl(a, 'FSteel', STACK_C[0], DECK + 24.0, 18.0, [(y - 40.0, 1.0), (y + 6.0, 1.0)], n=12)
    hcyl(a, 'FSteelLight', STACK_C[0], DECK + 24.0, 25.0, [(y - 10.0, 1.0), (y, 1.0)], n=12)
    return a


def bake():
    cs = {tuple(c) for c in json.load(open(CELLS_JSON))}
    env = _env()
    out = []
    deck = _fn('deck', env, [('P.bake(a)', 'return a')])
    out.append(_save(deck(cs), 'SM_RoofRev_Paving', '/Game/BombingRun/Induction/LongCore/SM_Long_paving'))
    edges = _fn('edges', env, [('P.bake(a)', 'return a')])
    out.append(_save(edges(cs), 'SM_RoofRev_Edges', '/Game/BombingRun/Induction/LongCore/SM_Long_rim'))
    trenches = _fn('trenches', env, [('P.bake(a)', 'return a')])
    out.append(_save(trenches(), 'SM_RoofRev_Trenches', DEST + 'SM_Trenches'))
    out.append(_save(_nozzles(env), 'SM_RoofRev_Nozzles', DEST + 'SM_Nozzles'))
    return out


SWAPS = {'Roof_Deck': 'SM_RoofRev_Paving', 'Roof_Trenches': 'SM_RoofRev_Trenches', 'Roof_Nozzles': 'SM_RoofRev_Nozzles'}


def _red(A, blue):
    hits = [a for a in A.values() if ('RedOf=' + blue) in [str(t) for t in a.tags]]
    assert len(hits) == 1, (blue, len(hits))
    return hits[0]


def _set_mesh(a, path):
    c = a.static_mesh_component
    mats = [c.get_material(i) for i in range(c.get_num_materials())]   # keep per-actor overrides (red colours)
    a.modify()
    c.modify()
    c.set_static_mesh(ue.load_asset(path))
    for i, m in enumerate(mats):
        c.set_material(i, m)


def _edges_actor(A, blue_rim, label, folder, tags):
    if label in A:
        a = A[label]
    else:
        a = eas.spawn_actor_from_object(ue.load_asset(DEST + 'SM_RoofRev_Edges'), blue_rim.get_actor_location(),
                                        blue_rim.get_actor_rotation())
        a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_editor_property('tags', tags)
    c = a.static_mesh_component
    c.set_static_mesh(ue.load_asset(DEST + 'SM_RoofRev_Edges'))
    c.set_material(0, blue_rim.static_mesh_component.get_material(0))
    c.set_collision_profile_name('NoCollision')
    a.set_actor_enable_collision(False)
    c.set_mobility(ue.ComponentMobility.STATIC)
    return a


def apply():
    A = _actors()
    done = []
    for blue, (x, y) in MOVES.items():
        b, r = A[blue], _red(A, blue)
        for act, (px, py) in ((b, (x, y)), (r, (-x, -y))):
            z = act.get_actor_location().z
            act.modify()
            act.set_actor_location(ue.Vector(px, py, z), False, False)
        done.append(blue)
    for blue, mesh in SWAPS.items():
        for act in (A[blue], _red(A, blue)):
            _set_mesh(act, DEST + mesh)
        done.append(blue)
    # new edge angle; the old rim keeps its collision lips but is no longer drawn
    rim_b, rim_r = A['Roof_DeckEdges'], _red(A, 'Roof_DeckEdges')
    _edges_actor(A, rim_b, 'Roof_RevEdges', 'Prototype/Roof', [ue.Name('RoofRevision')])
    _edges_actor(A, rim_r, 'Red_Roof_RevEdges', 'RedBase/Prototype/Roof',
                 [ue.Name('RedBase'), ue.Name('RedOf=Roof_RevEdges'), ue.Name('RoofRevision')])
    for rim in (rim_b, rim_r):
        rim.modify()
        c = rim.static_mesh_component
        c.set_visibility(False, False)
        c.set_hidden_in_game(True, False)
    return done
