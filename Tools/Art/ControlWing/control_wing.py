"""Z3 control wing: L4-D upper hall, L4-E operations hall, the L9 hatch and the L4-F pad shaft (blue base, Induction).

Works in /Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity. Never touches the Lvl_BRInduction_SpatialArt sublevel,
the goal chamber (Z1_), the coolant exchange (CX_) or the lower level.
Milestone before this pass: Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreControlWing2.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/control_wing.py', init_globals={'STAGES': ['carve', 'build']})

Stages
  carve    the approved layout changes, as split collision blocks (every original block is hidden, not deleted):
             B  wall stub Block_161 removed below the old ceiling (its lintel above z 1200 stays, so the roof is intact)
             C  two ceiling bays raised 1200 -> 1500 (L4-D x 5500..6700, L4-E x 6950..8150, both y -1500..-950)
             D  glazed screen in front of the pocket under the L9 landing (collision box, no access)
             plus three shallow equipment recesses (north wall R1, R2, east wall R3) sealed by invisible guards at the
             old wall plane, so for players the walls stay where they were
  build    bake the architecture, equipment, server room, glazed divider (A(a): the divider keeps its collision and is
           only drawn as a glazed frame) and shaft dressing; place kit pieces, the D4 door, signage and lights.
           Re-runnable: clears its own previous build first. The bay ceiling panels, the two frame beams and the
           shaft cable risers are placed solid (Tools/Art/Collision/solid.py), lifted into slots cut in the ceiling
           slab (collision pass, decision a1); the rest of the new art has no collision.
           NOTE: Codex's Operations pass (operations.py, place) hides most CW_ art and replaces it with Z3_ art. A
           rebuild here must be followed by that pass, or the replaced CW_ art reappears.
  revert   undo build and carve, restoring every block, actor and light to its recorded state

Pad shaft rule: no new collision in the shaft, nothing on the east wall top, east wall art kept out of the flight band
(y -2780..-2420), all shaft wall art within 10 cm of the wall.
"""
import json
import math
import os
import runpy
import traceback
from pathlib import Path

import unreal as ue

HERE = Path(__file__).parent
TH_DIR = HERE.parent / 'TransformerHall'
LEVEL = '/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity'
MESH_DIR = '/Game/BombingRun/Induction/ControlWing'
RECORD = str(HERE / 'record.json')
OUT = 'C:/Dev/BombingRun/Saved/control_wing_out.txt'
FOLDER = 'Induction/ControlWing'
P = 'CW_'
KIT = '/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/'
DOOR_BP = '/Game/BombingRun/Induction/Architecture/BP_InductionSlideDoor'

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
db = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
MEL = ue.MaterialEditingLibrary
TH = runpy.run_path(str(TH_DIR / 'transformer_hall.py'), init_globals={'STAGES': []})
SOLID = TH['SOLID']                        # Tools/Art/Collision/solid.py: collision that rebuilds with the art
BEAM_LIFT, BAY_LIFT = 90.0, 54.0           # decision a1 (collision pass): ceiling steel lifted into slots in the slab
FD = runpy.run_path(str(TH_DIR / 'fidelity.py'))
Asm, subtract, MATS = TH['Asm'], TH['subtract'], TH['MATS']
lathe, tube, ring, disk, obox, quad, screen = (FD[k] for k in ('lathe', 'tube', 'ring', 'disk', 'obox', 'quad', 'screen'))

# ---- the envelope (world cm) ----------------------------------------------------------------------------
F, CEIL, BAYZ = 400.0, 1200.0, 1500.0
YN = -900.0                                   # north wall plane of L4-D and L4-E
HEAD = 1100.0                                 # recess head
BAYS = {'D': (5500.0, 6700.0, -1500.0, -950.0), 'E': (6950.0, 8150.0, -1500.0, -950.0)}
REC = {'R1': (5550.0, 6650.0), 'R2': (6950.0, 8150.0)}    # north wall recesses, back wall at y RB
RB = -720.0
R3 = (-1440.0, -960.0, 8440.0)                # east wall recess: y range and back wall x (wall plane x 8300)
XE = 8300.0
SERVER = (5300.0, 6060.0, -1900.0, -1600.0, 876.0)       # x0, x1, y back wall, y glass, landing underside
DIV = (4200.0, 5200.0, -1700.0, -1400.0, 800.0)          # switchback divider and the corridor ceiling height
SHAFT = (6800.0, 7800.0, -3100.0, -2100.0, 2000.0)
PAD = (7300.0, -2600.0)
FLIGHT_Y = (-2780.0, -2420.0)
CXWIN = (7380.0, 7720.0, -2610.0, -2290.0)                # Codex's floor slot beside the pad: no floor art over it
PORTAL_X = 8700.0
JOG = (7800.0, 8700.0, -2500.0, -1500.0)

CARVES = [('bayD', (5500, 6700, -1500, -950, CEIL, BAYZ)), ('bayE', (6950, 8150, -1500, -950, CEIL, BAYZ)),
          ('R1', (5550, 6650, YN, RB, 420, HEAD)), ('R2', (6950, 8150, YN, RB, 420, HEAD)),
          ('R3', (XE, R3[2], R3[0], R3[1], 420, HEAD)), ('B', (7800, 7900, -2500, -1900, F, CEIL))]
CARVE_BLOCKS = ['Block_257', 'Block_254', 'Block_258', 'Block_259', 'Block_170', 'Block_166', 'Block_161']
GUARDS = {'Guard_R1': (5550, 6650, YN, YN + 10, F, HEAD), 'Guard_R2': (6950, 8150, YN, YN + 10, F, HEAD),
          'Guard_R3': (XE, XE + 10, R3[0], R3[1], F, HEAD)}
GLASS_D = (SERVER[0], SERVER[1], SERVER[3] - 6, SERVER[3] + 4, F, SERVER[4])    # the server room glazing (BlockAll)
DIVIDER = 'Block_165'


# ---- helpers ---------------------------------------------------------------------------------------------
def ensure_level():
    if les.get_current_level().get_outermost().get_name() != LEVEL:
        assert les.load_level(LEVEL)
    assert les.get_current_level().get_outermost().get_name() == LEVEL


def own():
    lvl = les.get_current_level()
    return {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_level() == lvl}


def load_record():
    return json.load(open(RECORD)) if os.path.exists(RECORD) else {}


def save_record(r):
    json.dump(r, open(RECORD, 'w'), indent=1)


def block_box(a):
    l, s = a.get_actor_location(), a.get_actor_scale3d()
    return [l.x - 50 * s.x, l.x + 50 * s.x, l.y - 50 * s.y, l.y + 50 * s.y, l.z - 50 * s.z, l.z + 50 * s.z]


def spawn_box(mesh, box, label, mat=None, visible=True, profile='BlockAll'):
    loc = ue.Vector((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, (box[4] + box[5]) / 2)
    a = eas.spawn_actor_from_object(mesh, loc)
    a.set_actor_scale3d(ue.Vector((box[1] - box[0]) / 100, (box[3] - box[2]) / 100, (box[5] - box[4]) / 100))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + '/Blocks')
    c = a.static_mesh_component
    if mat:
        c.set_material(0, mat)
    c.set_collision_profile_name(profile)
    if not visible:
        c.set_visibility(False, True)
        a.set_actor_hidden_in_game(True)
    return a


def hide(rec, a, keep_collision=True):
    l = a.get_actor_label()
    if l in rec['hidden']:
        return
    rec['hidden'][l] = dict(hidden_in_game=a.hidden, visible=a.root_component.is_visible(),
                            collision=a.get_actor_enable_collision())
    a.modify()
    a.root_component.set_visibility(False, True)
    a.set_actor_hidden_in_game(True)
    if not keep_collision:
        a.set_actor_enable_collision(False)


def restore_hidden(labels, hidden):
    for l, r in hidden.items():
        a = labels.get(l)
        if a:
            a.modify()
            a.root_component.set_visibility(r['visible'], True)
            a.set_actor_hidden_in_game(r['hidden_in_game'])
            a.set_actor_enable_collision(r['collision'])


# ---- carve -----------------------------------------------------------------------------------------------
def stage_carve():
    ensure_level()
    full = load_record()
    assert 'carve' not in full, 'already carved; run revert first'
    labels = own()
    rec = dict(spawned=[], hidden={}, pieces={})
    full['carve'] = rec
    try:
        for name in CARVE_BLOCKS:
            a = labels[name]
            c = a.static_mesh_component
            solids = [block_box(a)]
            for _, cb in CARVES:
                solids = [p for s in solids for p in subtract(s, list(cb))]
            rec['pieces'][name] = solids
            for i, s in enumerate(solids):
                p = spawn_box(c.static_mesh, s, P + '%s_%d' % (name, i), c.get_material(0))
                rec['spawned'].append(p.get_actor_label())
            hide(rec, a, keep_collision=False)
        cube = labels['Block_257'].static_mesh_component.static_mesh
        # decision b2 (collision pass): the recesses are open, so no guard planes (GUARDS kept for reference)
        p = spawn_box(cube, GLASS_D, P + 'ServerGlassCollision', visible=False, profile='BlockAll')
        rec['spawned'].append(p.get_actor_label())
    finally:
        save_record(full)
    les.save_current_level()
    return {k: len(v) for k, v in rec['pieces'].items()}


# ---- core display material and its parameter collection ---------------------------------------------------
CORE_HLSL = r"""
float t = T + Seed * 5.31;
float2 uv = UV;
float3 ink = Col.rgb;
float3 warn = float3(1.0, 0.22, 0.06);
float g = 0.0;
float bd = step(min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)), 0.02);
float hw = 0.18 + 0.3 * frac(sin(Seed * 12.7) * 91.3);
float hdr = step(0.89, uv.y) * step(uv.y, 0.94) * step(0.05, uv.x) * step(uv.x, 0.05 + hw);
float m = floor(Mode + 0.5);
if (m < 0.5) {
    float2 p = (uv - float2(0.5, 0.44)) * float2(Aspect, 1.0);
    float r = length(p);
    float a = frac(atan2(p.x, p.y) / 6.28318 + 0.5);
    g += step(0.24, r) * step(r, 0.33) * (0.15 + 0.85 * step(a, Cont));
    g += step(abs(r - 0.37), 0.005) * 0.6;
    g += step(abs(frac(a * 24.0) - 0.5), 0.07) * step(0.34, r) * step(r, 0.40) * 0.5;
    g += exp(-r * r * 70.0) * (0.6 + 0.4 * sin(t * 3.0));
} else if (m < 1.5) {
    float v = 0.15 + 0.55 * Temp + 0.06 * sin(uv.x * 19.0 + t * 1.3) + 0.03 * sin(uv.x * 53.0 - t * 2.1);
    float inside = step(uv.x, 0.8) * step(0.08, uv.y) * step(uv.y, 0.85);
    g += smoothstep(0.014, 0.0, abs(uv.y - v)) * inside;
    g += 0.22 * step(uv.y, v) * inside;
    g += step(0.86, uv.x) * step(uv.x, 0.94) * step(0.08, uv.y) * step(uv.y, 0.08 + 0.74 * Temp);
    g += 0.10 * step(0.46, max(abs(frac(uv.x * 10.0) - 0.5), abs(frac(uv.y * 6.0) - 0.5)));
} else if (m < 2.5) {
    float2 p = (uv - float2(0.5, 0.3)) * float2(Aspect, 1.0);
    float r = length(p);
    float a = atan2(p.x, p.y);
    float span = step(abs(a), 2.1);
    g += span * step(abs(r - 0.44), 0.012) * 0.7;
    g += span * step(abs(frac((a + 2.1) / 4.2 * 10.0) - 0.5), 0.06) * step(0.37, r) * step(r, 0.43) * 0.6;
    g += span * step(1.5, a) * step(abs(r - 0.49), 0.015) * 0.9;
    float na = -2.1 + 4.2 * saturate(Pres + 0.012 * sin(t * 7.0));
    float2 nd = float2(sin(na), cos(na));
    float along = dot(p, nd);
    float across = abs(p.x * nd.y - p.y * nd.x);
    g += step(across, 0.009) * step(0.0, along) * step(along, 0.40) * 1.2;
    g += step(r, 0.035);
} else if (m < 3.5) {
    for (int i = 0; i < 3; i++) {
        float y0 = 0.2 + 0.24 * i;
        float w = y0 + Outp * 0.09 * sin(uv.x * (14.0 + 5.0 * i) + t * (2.0 + i)) * sin(uv.x * 3.0 + t * 0.7 + i);
        g += smoothstep(0.012, 0.0, abs(uv.y - w)) * (0.6 + 0.2 * i);
        g += 0.15 * step(abs(uv.y - y0), 0.002);
    }
} else {
    float2 c = floor(uv * float2(8.0, 6.0));
    float2 f = frac(uv * float2(8.0, 6.0));
    float h = frac(sin(dot(c, float2(12.9898, 78.233)) + Seed) * 43758.5453);
    float on = step(0.12, f.x) * step(f.x, 0.88) * step(0.15, f.y) * step(f.y, 0.85) * step(uv.y, 0.84);
    float blink = step(0.5, frac(t * (0.3 + h) + h));
    float bad = step(0.96 - Alert * 0.35, h);
    g += on * (0.35 + 0.4 * blink * step(0.6, h));
    ink = lerp(ink, warn, bad * on);
}
g += 0.5 * (bd + hdr);
float sl = 0.9 + 0.1 * sin(uv.y * 300.0 + t * 8.0);
float flash = Alert * step(0.5, frac(t * 1.5));
float3 col = lerp(ink, warn, Alert * 0.5) * g * sl + warn * bd * flash * 2.0;
col += Col.rgb * (Pulse * exp(-pow((uv.x - frac(t * 0.8)) * 12.0, 2.0)) * 1.5 + 0.03);
return col * Gain;
"""

MPC_PATH = MESH_DIR + '/MPC_CoreState'
MPC_DEFAULTS = dict(Containment=.92, CoreTemp=.62, CoolantPressure=.55, Output=.7, Alert=0., ScorePulse=0.)
HLSL_IN = dict(Cont='Containment', Temp='CoreTemp', Pres='CoolantPressure', Outp='Output', Alert='Alert', Pulse='ScorePulse')


def core_state():
    if db.does_asset_exist(MPC_PATH):
        mpc = ue.load_asset(MPC_PATH)
    else:
        mpc = ue.AssetToolsHelpers.get_asset_tools().create_asset('MPC_CoreState', MESH_DIR, ue.MaterialParameterCollection,
                                                                  ue.MaterialParameterCollectionFactoryNew())
    params = []
    for k, v in MPC_DEFAULTS.items():
        p = ue.CollectionScalarParameter()
        p.set_editor_property('parameter_name', k)
        p.set_editor_property('default_value', v)
        params.append(p)
    mpc.set_editor_property('scalar_parameters', params)
    db.save_loaded_asset(mpc)
    return mpc


def core_display_material(mpc):
    path = MESH_DIR + '/M_CW_CoreDisplay'
    if db.does_asset_exist(path):
        m = ue.load_asset(path)
        MEL.delete_all_material_expressions(m)
    else:
        m = ue.AssetToolsHelpers.get_asset_tools().create_asset('M_CW_CoreDisplay', MESH_DIR, ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    names = ['UV', 'T', 'Mode', 'Seed', 'Gain', 'Aspect', 'Col'] + list(HLSL_IN)
    c = FD['_custom'](m, CORE_HLSL, names, ue.CustomMaterialOutputType.CMOT_FLOAT3, 0, 0)
    FD['_wire'](FD['_expr'](m, ue.MaterialExpressionTextureCoordinate, -600, -200), c, 'UV')
    FD['_wire'](FD['_expr'](m, ue.MaterialExpressionTime, -600, -140), c, 'T')
    for i, (k, v) in enumerate(dict(Mode=0., Seed=0., Gain=2.4, Aspect=1.6).items()):
        FD['_wire'](FD['_scalar'](m, k, v, -600, -80 + 60 * i), c, k)
    FD['_wire'](FD['_vector'](m, 'Col', (.3, .85, 1., 1), -600, 180), c, 'Col')
    for i, (pin, pname) in enumerate(HLSL_IN.items()):
        e = FD['_expr'](m, ue.MaterialExpressionCollectionParameter, -600, 300 + 60 * i)
        e.set_editor_property('collection', mpc)
        e.set_editor_property('parameter_name', pname)
        FD['_wire'](e, c, pin)
    MEL.connect_material_property(c, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    db.save_loaded_asset(m)
    return m


CYAN, TEAL, BLUE, WHITE, AMBERC = (.3, .85, 1., 1), (.25, 1., .8, 1), (.35, .55, 1., 1), (.8, .9, 1., 1), (1., .6, .2, 1)


def display_set(parent):
    """One instance per mode and colour, keyed 'Disp<mode><colour>'."""
    out = {}
    for mode in range(5):
        for cname, col in (('C', CYAN), ('T', TEAL), ('B', BLUE), ('W', WHITE), ('A', AMBERC)):
            out['Disp%d%s' % (mode, cname)] = FD['_mi']('MI_CW_Disp%d%s' % (mode, cname), parent,
                                                        dict(Mode=float(mode), Seed=mode * 3.7 + ord(cname) * .13), dict(Col=col))
    return out


def disp(mode, cname='C'):
    return 'Disp%d%s' % (mode, cname)


# FD['_mi'] writes into the transformer hall material folder; move our instances to ours
def _cw_mi(name, parent, scalars=None, vectors=None):
    path = MESH_DIR + '/' + name
    if db.does_asset_exist(path):
        mi = ue.load_asset(path)
    else:
        mi = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, MESH_DIR, ue.MaterialInstanceConstant,
                                                                 ue.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', parent)
    for k, v in (scalars or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, ue.LinearColor(*v))
    MEL.update_material_instance(mi)
    db.save_loaded_asset(mi)
    return mi


FD['_mi'] = _cw_mi


# ---- generic wall cladding --------------------------------------------------------------------------------
def wb(a, mat, axis, plane, s, d0, d1, u0, u1, z0, z1):
    """Box against a wall: axis 'y' = wall plane y=plane running along x; 'x' = plane x=plane running along y.
    s is the direction into the room, d0..d1 the distance out from the wall."""
    w0, w1 = sorted((plane + s * d0, plane + s * d1))
    if axis == 'y':
        a.box(mat, u0, u1, w0, w1, z0, z1)
    else:
        a.box(mat, w0, w1, u0, u1, z0, z1)


def clad(a, axis, plane, s, u0, u1, z0=F, z1=CEIL, cornice=True):
    """Graphite dado, bone upper panels with shadow joints, a teal status line between them and a steel cornice.
    5 cm proud at most."""
    if u1 - u0 < 5:
        return
    wb(a, 'Ink', axis, plane, s, 0, 1, u0, u1, z0, z1)
    wb(a, 'Graphite', axis, plane, s, 0, 5, u0, u1, z0, z0 + 22)
    wb(a, 'Steel', axis, plane, s, 0, 5.5, u0, u1, z0 + 22, z0 + 26)
    n = max(1, round((u1 - u0) / 200))
    w = (u1 - u0) / n
    top = z1 - (96 if cornice else 4)
    for i in range(n):
        ua, ub = u0 + i * w + 1.5, u0 + (i + 1) * w - 1.5
        wb(a, 'Graphite', axis, plane, s, 0, 3, ua, ub, z0 + 28, min(z0 + 250, top))
        if top > z0 + 262:
            wb(a, 'Bone', axis, plane, s, 0, 2.5, ua, ub, z0 + 262, top)
    if top > z0 + 262:
        wb(a, 'Glow', axis, plane, s, 0, 3.4, u0, u1, z0 + 254, z0 + 257)
    if cornice:
        wb(a, 'Steel', axis, plane, s, 0, 6, u0, u1, z1 - 96, z1 - 90)
        wb(a, 'Graphite', axis, plane, s, 0, 22, u0, u1, z1 - 90, z1 - 60)
        wb(a, 'Graphite', axis, plane, s, 0, 40, u0, u1, z1 - 60, z1)
        wb(a, 'Lamp', axis, plane, s, 24, 36, u0 + 20, u1 - 20, z1 - 61, z1 - 60)


# ---- architecture -----------------------------------------------------------------------------------------
def bay_lining(a, x0, x1, y0, y1):
    """Raised bay 1200 -> 1500: bulkhead frame at the old ceiling line, graphite reveal, steel lip and ribs."""
    for (bx0, bx1, by0, by1) in ((x0 - 60, x1 + 60, y0 - 60, y0), (x0 - 60, x1 + 60, y1, y1 + 60),
                                 (x0 - 60, x0, y0, y1), (x1, x1 + 60, y0, y1)):
        a.box('Graphite', bx0, bx1, by0, by1, CEIL - 40, CEIL)
    a.box('Steel', x0 - 62, x1 + 62, y0 - 62, y0 - 58, CEIL - 46, CEIL - 40)
    a.box('Steel', x0 - 62, x1 + 62, y1 + 58, y1 + 62, CEIL - 46, CEIL - 40)
    a.box('Lamp', x0 - 40, x1 + 40, y0 - 45, y0 - 30, CEIL - 41, CEIL - 40)
    a.box('Lamp', x0 - 40, x1 + 40, y1 + 30, y1 + 45, CEIL - 41, CEIL - 40)
    for (bx0, bx1, by0, by1) in ((x0, x1, y0, y0 + 3), (x0, x1, y1 - 3, y1), (x0, x0 + 3, y0, y1), (x1 - 3, x1, y0, y1)):
        a.box('Graphite', bx0, bx1, by0, by1, CEIL, BAYZ)
    a.box('Ink', x0, x1, y0, y1, BAYZ - 3, BAYZ)
    for x in [x0 + 300 * i for i in range(1, int((x1 - x0) / 300))]:
        a.box('Steel', x - 6, x + 6, y0 + 3, y1 - 3, BAYZ - 120, BAYZ - 54)
    a.box('Steel', x0 + 3, x1 - 3, y0 + 3, y0 + 12, BAYZ - 70, BAYZ - 54)
    a.box('Steel', x0 + 3, x1 - 3, y1 - 12, y1 - 3, BAYZ - 70, BAYZ - 54)


def walls(a):
    # north wall (room at -y): stretches outside the recesses
    for u0, u1 in ((5400, 5550), (6650, 6950), (8150, XE)):
        clad(a, 'y', YN, -1, u0, u1)
    # cornice runs continuous over the recess heads
    for u0, u1 in ((5550, 6650), (6950, 8150)):
        wb(a, 'Steel', 'y', YN, -1, 0, 6, u0, u1, CEIL - 96, CEIL - 90)
        wb(a, 'Graphite', 'y', YN, -1, 0, 22, u0, u1, CEIL - 90, CEIL - 60)
        wb(a, 'Graphite', 'y', YN, -1, 0, 40, u0, u1, CEIL - 60, CEIL)
        wb(a, 'Graphite', 'y', YN, -1, 0, 4, u0, u1, HEAD, CEIL - 96)
    # L4-D south wall above the landing and stair (room at +y)
    clad(a, 'y', -1900, 1, 5400, 6800, 900, CEIL)
    # jog south wall (Block_159 face) and north wall (Block_166 face), up to the portal frame
    clad(a, 'y', JOG[2], 1, JOG[0], PORTAL_X - 70)
    clad(a, 'y', JOG[3], -1, XE, PORTAL_X - 70)
    # east wall of L4-E (Block_166 west face): the two narrow returns beside R3
    for u0, u1 in ((-1500, R3[0]), (R3[1], YN)):
        clad(a, 'x', XE, -1, u0, u1)
    # bulkhead frame on the L4-D / L4-E boundary and at the shaft edge (visual, above head height)
    a.box('Graphite', 6770, 6830, -1900, YN, CEIL - 70, CEIL)
    a.box('Steel', 6766, 6834, -1900, YN, CEIL - 74, CEIL - 70)
    a.box('Lamp', 6790, 6810, -1880, YN - 20, CEIL - 75, CEIL - 74)


def portal(a):
    """Our side of the core gallery portal (x up to 8700): steel casings on the jog walls and a header with a
    chevron light bar. Codex owns everything east of x 8700."""
    x0, x1 = PORTAL_X - 70, PORTAL_X
    for y, s in ((JOG[2], 1), (JOG[3], -1)):
        wb(a, 'Steel', 'y', y, s, 0, 12, x0, x1, F, CEIL)
        wb(a, 'Graphite', 'y', y, s, 12, 14, x0 + 8, x1 - 8, F + 30, CEIL - 60)
        wb(a, 'Glow', 'y', y, s, 14, 15, x0 + 30, x0 + 36, F + 60, CEIL - 90)
        wb(a, 'Hazard', 'y', y, s, 12, 13, x0 + 4, x1 - 4, F, F + 90)
    a.box('Steel', x0, x1, JOG[2], JOG[3], CEIL - 50, CEIL)
    a.box('Ink', x0 - 1, x0, JOG[2] + 40, JOG[3] - 40, CEIL - 46, CEIL - 4)
    for k in range(5):
        cy = -2200 + k * 100
        quad(a, 'Glow', [(x0 - 1.5, cy - 20, CEIL - 34), (x0 - 1.5, cy + 20, CEIL - 34), (x0 - 1.5, cy + 20, CEIL - 26),
                         (x0 - 1.5, cy - 20, CEIL - 26)], (-1, 0, 0))
    a.box('Hazard', x0 - 60, x1, JOG[2], JOG[3], F, F + .6)


def d4_dressing(a):
    """D4 automatic door, L4-D side: actuator housings and a sensor head on the 1 m soffit above the door, status
    lamp columns on both jambs, hazard thresholds on both sides. The leaves themselves come from the door Blueprint."""
    for y0, y1 in ((-1390, -1320), (-1080, -1010)):
        a.box('PaintDark', 5306, 5346, y0, y1, 760, 800)
        a.box('Steel', 5304, 5348, y0 - 2, y1 + 2, 756, 760)
        tube(a, 'Alu', (5326, (y0 + y1) / 2, 758), (5326, (y0 + y1) / 2 + (90 if y0 < -1200 else -90), 758), 3, 8)
        disk(a, 'LampGreen', (5347, (y0 + y1) / 2, 780), (1, 0, 0), .4, 3, 10)
    a.box('Graphite', 5350, 5380, -1230, -1170, 784, 800)
    disk(a, 'LampBlue', (5365, -1200, 783.5), (0, 0, -1), .4, 5, 14)
    for y in (-1430, -970):
        wb(a, 'PaintDark', 'x', 5300, 1, 0, 6, y - 12, y + 12, 450, 770)
        for k in range(6):
            wb(a, 'LampGreen', 'x', 5300, 1, 6, 6.6, y - 5, y + 5, 470 + k * 50, 500 + k * 50)
    a.box('Hazard', 5300, 5360, -1400, -1000, F, F + .6)
    a.box('Hazard', 5140, 5200, -1400, -1000, F, F + .6)


def hatch_dressing(a):
    """L9 hatch, landing side (x 5400 face): actuator columns with lamps and a sensor eye either side of the bore."""
    for y0, y1 in ((-1890, -1856), (-1604, -1570)):
        wb(a, 'PaintDark', 'x', 5400, 1, 0, 8, y0, y1, 905, 1180)
        wb(a, 'Steel', 'x', 5400, 1, 8, 9, y0 + 4, y1 - 4, 915, 1170)
        for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampBlue')):
            disk(a, lm, (5409.2, (y0 + y1) / 2, 1120 - k * 22), (1, 0, 0), .3, 3.2, 10)


def architecture(a):
    for x0, x1, y0, y1 in BAYS.values():
        bay_lining(a, x0, x1, y0, y1)
    walls(a)
    portal(a)
    d4_dressing(a)
    hatch_dressing(a)


# ---- recesses: monitoring stations, monitoring wall, distribution cabinets ----------------------------------
def recess_lining(a, x0, x1):
    a.box('Graphite', x0, x1, RB - 3, RB, 420, HEAD)
    a.box('Ink', x0, x1, YN, RB, HEAD - 4, HEAD)
    a.box('Ink', x0, x1, YN, RB, 419, 422)
    a.box('Grille', x0 + 3, x1 - 3, YN + 12, RB - 3, 422, 423)
    for jx, s in ((x0, 1), (x1, -1)):
        a.box('Graphite', *sorted((jx, jx + 3 * s)), YN, RB, 420, HEAD)
        a.zprism('Steel', 420, HEAD, [(jx, YN), (jx + 24 * s, YN), (jx, YN + 24)] if s > 0 else
                 [(jx, YN), (jx, YN + 24), (jx - 24, YN)])
        a.box('Glow', *sorted((jx + 3 * s, jx + 4.5 * s)), YN + 40, YN + 46, 480, HEAD - 40)
    a.box('Lamp', x0 + 40, x1 - 40, YN + 24, YN + 36, HEAD - 6, HEAD - 4)
    # guard line: a low steel rail and hazard edge mark the invisible guard at the old wall plane
    a.box('Hazard', x0, x1, YN - 24, YN, F, F + .6)
    a.box('Steel', x0, x1, YN + 2, YN + 8, F, 425)
    n = max(2, round((x1 - x0 - 60) / 180))
    for i in range(n + 1):
        px = x0 + 30 + (x1 - x0 - 60) * i / n
        a.box('Steel', px - 3, px + 3, YN + 3, YN + 9, 425, 510)
    a.box('Steel', x0 + 27, x1 - 27, YN + 2, YN + 10, 504, 512)


def bezel_screen(a, mat, cx, cz, w, h, y=RB - 3):
    a.box('Graphite', cx - w / 2 - 6, cx + w / 2 + 6, y - 4, y, cz - h / 2 - 6, cz + h / 2 + 6)
    a.box('Ink', cx - w / 2, cx + w / 2, y - 4.6, y - 4, cz - h / 2, cz + h / 2)
    screen(a, mat, (cx, y - 4.8, cz), (1, 0, 0), (0, 0, 1), w, h, (0, -1, 0))


def desk(a, x0, x1, y0, y1, top=520.0):
    """Console desk facing -y: plinth, worktop with a steel nosing and a raked instrument upstand at the back."""
    a.box('PaintDark', x0 + 10, x1 - 10, y0 + 12, y1, 423, top - 6)
    a.box('Graphite', x0, x1, y0, y1, top - 6, top)
    a.box('Steel', x0, x1, y0 - 2, y0, top - 8, top + 1)
    a.xprism('PaintDark', x0, x1, [(y1 - 46, top), (y1, top), (y1, top + 60), (y1 - 20, top + 60)])
    n = int((x1 - x0) / 60)
    for i in range(n):
        lx = x0 + 30 + i * (x1 - x0 - 60) / max(1, n - 1)
        for k, lm in enumerate(('LampGreen', 'LampBlue', 'LampGreen')):
            disk(a, lm, (lx - 8 + k * 8, y1 - 34 + 0.0, top + 0.3 + 30 * 0), (0, 0, 1), .3, 1.6, 8)


def monitoring_wall(a):
    """R2: the core status wall. 5 x 3 displays on the back wall, a header strip and a supervisor desk."""
    x0, x1 = REC['R2']
    recess_lining(a, x0, x1)
    modes = [[3, 1, 0, 2, 4], [1, 2, 0, 3, 1], [4, 3, 2, 1, 4]]
    cols = [['C', 'T', 'W', 'T', 'B'], ['T', 'C', 'W', 'C', 'T'], ['B', 'C', 'T', 'C', 'A']]
    cw = (x1 - x0 - 80) / 5
    for r, cz in enumerate((960.0, 820.0, 680.0)):
        for c in range(5):
            cx = x0 + 40 + cw * (c + .5)
            bezel_screen(a, disp(modes[r][c], cols[r][c]), cx, cz, cw - 22, 120)
    # centre column: one big containment display spanning the top two rows
    a.box('Steel', x0 + 30, x1 - 30, RB - 8, RB - 3, 1036, 1040)
    a.box('Steel', x0 + 30, x1 - 30, RB - 8, RB - 3, 608, 612)
    desk(a, x0 + 80, x1 - 80, YN + 40, YN + 150)
    for x in (x0 + 260, (x0 + x1) / 2, x1 - 260):
        bezel_screen(a, disp(4, 'C'), x, 560, 70, 40, YN + 150 - 22)


def monitoring_stations(a):
    """R1: core monitoring stations. Three standing workstations (kit) between instrument panels, a trend band above."""
    x0, x1 = REC['R1']
    recess_lining(a, x0, x1)
    for cx, mode, col in ((x0 + 175, 1, 'T'), ((x0 + x1) / 2 - 165, 2, 'C'), ((x0 + x1) / 2 + 165, 2, 'W'), (x1 - 175, 0, 'C')):
        bezel_screen(a, disp(mode, col), cx, 760, 120, 90)
        a.box('PaintLight', cx - 70, cx + 70, RB - 40, RB - 3, 423, 640)
        a.box('Steel', cx - 72, cx + 72, RB - 42, RB - 40, 423, 642)
        for k in range(4):
            a.box('Ink', cx - 60, cx + 60, RB - 41, RB - 40.5, 450 + k * 46, 452 + k * 46)
            disk(a, 'LampGreen' if k != 2 else 'LampAmber', (cx + 50, RB - 41, 470 + k * 46), (0, -1, 0), .3, 2.2, 8)
    a.box('Graphite', x0 + 30, x1 - 30, RB - 6, RB - 3, 920, 1050)
    screen(a, disp(3, 'T'), ((x0 + x1) / 2, RB - 6.3, 985), (1, 0, 0), (0, 0, 1), x1 - x0 - 90, 110, (0, -1, 0))


def distribution(a):
    """R3: distribution cabinets DB-3 in the east wall recess, faces toward -x."""
    y0, y1, xb = R3
    a.box('Graphite', xb - 3, xb, y0, y1, 420, HEAD)
    a.box('Ink', XE, xb, y0, y1, HEAD - 4, HEAD)
    a.box('Ink', XE, xb, y0, y1, 419, 422)
    for jy, s in ((y0, 1), (y1, -1)):
        a.box('Graphite', XE, xb, *sorted((jy, jy + 3 * s)), 420, HEAD)
        a.zprism('Steel', 420, HEAD, [(XE, jy), (XE, jy + 24 * s), (XE + 24, jy)])
    a.box('Hazard', XE - 24, XE, y0, y1, F, F + .6)
    a.box('Steel', XE + 2, XE + 8, y0, y1, F, 425)
    n = 4
    w = (y1 - y0 - 20) / n
    for i in range(n):
        ca, cb = y0 + 10 + i * w + 3, y0 + 10 + (i + 1) * w - 3
        a.box('PaintLight', xb - 64, xb - 3, ca, cb, 423, 660)
        a.box('Steel', xb - 66, xb - 64, ca, cb, 423, 662)
        a.box('Ink', xb - 66.5, xb - 66, (ca + cb) / 2 - .5, (ca + cb) / 2 + .5, 430, 655)
        for hz in (520, 600):
            a.box('Steel', xb - 70, xb - 66, (ca + cb) / 2 - 14, (ca + cb) / 2 - 8, hz - 12, hz + 12)
            a.box('Steel', xb - 70, xb - 66, (ca + cb) / 2 + 8, (ca + cb) / 2 + 14, hz - 12, hz + 12)
        a.box('Yellow', xb - 66.4, xb - 66, ca + 10, ca + 40, 630, 645)
        for k in range(3):
            disk(a, ('LampGreen', 'LampGreen', 'LampAmber')[(i + k) % 3], (xb - 66.5, cb - 14, 630 - k * 14), (-1, 0, 0), .3, 2.6, 8)
        if i in (1, 2):
            a.box('Graphite', xb - 3 - 4, xb - 3, (ca + cb) / 2 - 50, (ca + cb) / 2 + 50, 760, 860)
            screen(a, disp(4 if i == 1 else 2, 'C'), (xb - 7.3, (ca + cb) / 2, 810), (0, -1, 0), (0, 0, 1), 86, 86 * .6,
                   (-1, 0, 0))
    # cable ladder over the cabinets, drops into each cabinet top
    a.box('Steel', xb - 50, xb - 20, y0 + 10, y1 - 10, 940, 943)
    for y in range(int(y0 + 20), int(y1 - 10), 30):
        a.box('Steel', xb - 50, xb - 20, y, y + 2, 943, 946)
    for i in range(n):
        cy = y0 + 10 + (i + .5) * w
        tube(a, 'Rubber', (xb - 35, cy, 662), (xb - 35, cy, 940), 4, 8)


def recesses(a):
    monitoring_stations(a)
    monitoring_wall(a)
    distribution(a)


# ---- server room under the L9 landing ----------------------------------------------------------------------
def server_room(a):
    x0, x1, yb, yg, zt = SERVER
    a.box('Steel', x0, x1, yb, yg, F, F + 2)                                    # raised floor tiles
    for x in range(int(x0) + 60, int(x1), 60):
        a.box('Ink', x - .5, x + .5, yb, yg, F + 2, F + 2.2)
    a.box('Graphite', x1 - 6, x1, yb, yg, F, zt)                                # partition to the under-stair void
    # racks against the back wall, doors facing the glass
    for i in range(10):
        rx = x0 + 120 + i * 64
        a.box('PaintDark', rx, rx + 60, yb + 6, yb + 112, F + 2, 612)
        a.box('Steel', rx - 1, rx + 61, yb + 112, yb + 114, F + 2, 614)
        a.box('Grille', rx + 4, rx + 56, yb + 114, yb + 115, F + 12, 604)
        for k in range(8):
            lm = ('LampGreen', 'LampBlue', 'LampGreen', 'LampGreen', 'LampBlue', 'LampAmber', 'LampGreen', 'LampBlue')[(i * 3 + k) % 8]
            a.box(lm, rx + 8 + (k % 2) * 30, rx + 12 + (k % 2) * 30, yb + 115, yb + 115.6, 440 + k * 20, 443 + k * 20)
        if i % 3 == 1:
            screen(a, disp(4, 'B'), (rx + 30, yb + 115.8, 585), (1, 0, 0), (0, 0, 1), 40, 24, (0, 1, 0))
    # cooling unit at the west end with a kit vent on its face (placed in kit_pieces)
    a.box('PaintLight', x0 + 4, x0 + 110, yb + 6, yg - 40, F + 2, 640)
    a.box('Steel', x0 + 2, x0 + 112, yb + 4, yg - 38, 640, 646)
    # overhead cable tray
    a.box('Steel', x0 + 10, x1 - 20, yb + 30, yb + 70, 660, 662)
    for y in (yb + 30, yb + 68):
        a.box('Steel', x0 + 10, x1 - 20, y, y + 2, 662, 672)
    for k, m in enumerate(('Rubber', 'Cobalt', 'Rubber', 'Ink', 'Rubber')):
        a.box(m, x0 + 10, x1 - 20, yb + 34 + k * 7, yb + 39 + k * 7, 662, 667)
    # glazing: kick rail, head rail, mullions and panes
    a.box('Steel', x0, x1, yg - 5, yg + 3, F, F + 40)
    a.box('Steel', x0, x1, yg - 5, yg + 3, zt - 16, zt)
    xs = [x0 + (x1 - x0) * i / 4 for i in range(5)]
    for x in xs:
        a.box('Steel', x - 5, x + 5, yg - 6, yg + 4, F, zt)
    for xa, xb in zip(xs, xs[1:]):
        a.box('Glass', xa + 5, xb - 5, yg - 1, yg + 1, F + 40, zt - 16)
    a.box('Glow', x0, x1, yg + 3, yg + 3.6, F + 36, F + 38)


# ---- the glazed divider in the switchback (A(a)) --------------------------------------------------------------
def divider(a):
    x0, x1, ys, yn, zt = DIV
    a.box('Ink', x0, x1, ys, yn, F, F + 2)
    a.box('Graphite', x0, x1, ys, yn, zt - 5, zt)
    for y, s in ((ys, 1), (yn, -1)):
        xs = [x0 + 200 * i for i in range(6)]
        for x in xs:
            a.box('Steel', max(x0, x - 6), min(x1, x + 6), *sorted((y, y + s * 14)), F, zt)
        a.box('Steel', x0, x1, *sorted((y, y + s * 12)), F, F + 24)
        a.box('Steel', x0, x1, *sorted((y, y + s * 12)), zt - 24, zt)
        for xa, xb in zip(xs, xs[1:]):
            a.box('Glass', xa + 6, xb - 6, *sorted((y + s * 5, y + s * 7)), F + 24, zt - 24)
        a.box('Glow', x0 + 6, x1 - 6, *sorted((y + s * 12, y + s * 12.6)), F + 20, F + 22)
    # solid end cap facing the turn, with a wing sign (placed in signage)
    a.box('Graphite', x0, x0 + 20, ys, yn, F, zt)
    a.box('Steel', x0 - 2, x0, ys + 20, yn - 20, F + 30, zt - 30)
    # inside: three cable risers and a lit tray: thin, so the corridors still see each other
    for x in (4450.0, 4700.0, 4950.0):
        tube(a, 'Steel', (x, (ys + yn) / 2, F + 2), (x, (ys + yn) / 2, zt - 5), 5, 10)
        tube(a, 'Cobalt', (x + 14, (ys + yn) / 2, F + 2), (x + 14, (ys + yn) / 2, zt - 5), 2.4, 8)
    a.box('Steel', x0 + 20, x1, (ys + yn) / 2 - 30, (ys + yn) / 2 + 30, zt - 40, zt - 37)
    a.box('Lamp', x0 + 40, x1 - 20, (ys + yn) / 2 - 4, (ys + yn) / 2 + 4, zt - 41, zt - 40)
    a.box('Glow', x0 + 20, x1, (ys + yn) / 2 - 2, (ys + yn) / 2 + 2, F + 2, F + 2.6)


# ---- the vertical transfer shaft ---------------------------------------------------------------------------
def shaft_faces():
    """(axis, plane, s, u0, u1, zmin): every shaft face that takes flush art."""
    x0, x1, y0, y1, top = SHAFT
    return [('x', x0, 1, y0, y1, F), ('y', y0, 1, x0, x1, F), ('x', x1, -1, y0, FLIGHT_Y[0], F),
            ('y', y1, -1, x0, x1, CEIL)]


def shaft(a):
    """Accelerator coil bands, corner guide rails, light strips and the field ring at the rim. Everything is within
    8 cm of a wall, nothing on the wall tops, and nothing on the east wall inside the flight band."""
    x0, x1, y0, y1, top = SHAFT
    for axis, plane, s, u0, u1, zmin in shaft_faces():
        for zc in (700.0, 1050.0, 1400.0, 1750.0):
            if zc - 40 < zmin:
                continue
            wb(a, 'Ink', axis, plane, s, 0, 1, u0, u1, zc - 44, zc + 44)
            wb(a, 'CopperDark', axis, plane, s, 0, 4, u0, u1, zc - 34, zc + 34)
            for k in range(5):
                wb(a, 'Copper', axis, plane, s, 4, 5, u0, u1, zc - 30 + k * 13, zc - 25 + k * 13)
            for u in [u0 + 50 + 100 * i for i in range(int((u1 - u0) / 100))]:
                wb(a, 'Steel', axis, plane, s, 0, 7, u - 5, u + 5, zc - 40, zc + 40)
            wb(a, 'Steel', axis, plane, s, 0, 6, u0, u1, zc - 44, zc - 38)
            wb(a, 'Steel', axis, plane, s, 0, 6, u0, u1, zc + 38, zc + 44)
            wb(a, 'Glow', axis, plane, s, 6, 6.6, u0, u1, zc - 41.5, zc - 40.5)
        # field ring under the rim
        wb(a, 'Graphite', axis, plane, s, 0, 5, u0, u1, top - 70, top - 20)
        wb(a, 'Cobalt', axis, plane, s, 5, 6, u0 + 10, u1 - 10, top - 52, top - 38)
        wb(a, 'Glow', axis, plane, s, 6, 6.5, u0 + 10, u1 - 10, top - 46, top - 44)
    # vertical light strips
    for y in (-2850.0, -2350.0):
        wb(a, 'Ink', 'x', x0, 1, 0, 1.5, y - 10, y + 10, 450, top - 70)
        wb(a, 'Glow', 'x', x0, 1, 1.5, 3, y - 3, y + 3, 450, top - 70)
    for x in (7050.0, 7550.0):
        wb(a, 'Ink', 'y', y0, 1, 0, 1.5, x - 10, x + 10, 450, top - 70)
        wb(a, 'Glow', 'y', y0, 1, 1.5, 3, x - 3, x + 3, 450, top - 70)
    # corner guide rails
    for cx, sx in ((x0, 1), (x1, -1)):
        a.box('Steel', *sorted((cx, cx + sx * 8)), y0, y0 + 40, F, top - 70)
        a.box('Steel', *sorted((cx, cx + sx * 40)), y0, y0 + 8, F, top - 70)
        a.box('Alu', *sorted((cx + sx * 8, cx + sx * 9)), y0 + 14, y0 + 26, F, top - 70)
    # control panel on the west wall by the L4-E edge
    wb(a, 'PaintDark', 'x', x0, 1, 0, 8, -2300, -2160, 540, 760)
    screen(a, disp(0, 'C'), (x0 + 8.3, -2230, 680), (0, 1, 0), (0, 0, 1), 110, 66, (1, 0, 0))
    for k, lm in enumerate(('LampGreen', 'LampGreen', 'LampBlue', 'LampAmber')):
        disk(a, lm, (x0 + 8.3, -2275 + k * 30, 590), (1, 0, 0), .3, 4, 10)
    # launch ring: flush floor inlay around the pad, broken where Codex's floor slot runs past the pad
    cx, cy = PAD
    for (ri, ro, mat, h) in ((138, 168, 'Hazard', .6), (182, 188, 'Glow', .8), (196, 200, 'Steel', .7)):
        n = 64
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            tm = (t0 + t1) / 2
            mx, my = cx + ro * math.cos(tm), cy + ro * math.sin(tm)
            if CXWIN[0] <= mx and my >= CXWIN[2]:
                continue
            pts = [(cx + ri * math.cos(t0), cy + ri * math.sin(t0)), (cx + ro * math.cos(t0), cy + ro * math.sin(t0)),
                   (cx + ro * math.cos(t1), cy + ro * math.sin(t1)), (cx + ri * math.cos(t1), cy + ri * math.sin(t1))]
            a.zprism(mat, F, F + h, pts)


# ---- materials ---------------------------------------------------------------------------------------------
def extra_materials():
    _surface = FD['_surface']
    out = {}
    out['Bone'] = _surface('MI_CW_Bone', 'MI_S2_Bone', (.46, .47, .46, 1), RoughMul=.2, RoughAdd=.4)
    out['Graphite'] = _surface('MI_CW_Graphite', 'MI_S2_Graphite_Authored', (.06, .065, .072, 1), RoughMul=.25, RoughAdd=.35)
    return out


# ---- build -------------------------------------------------------------------------------------------------
def bake(asm, mats, rec, spawn=True):
    path = MESH_DIR + '/SM_CW_' + asm.name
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
    rec['assets'].append(path)
    act = eas.spawn_actor_from_object(sm, ue.Vector(*asm.origin))
    act.set_actor_label(P + asm.name)
    act.set_folder_path(FOLDER)
    act.set_actor_enable_collision(False)
    act.static_mesh_component.set_collision_profile_name('NoCollision')
    rec['spawned'].append(act.get_actor_label())
    return act


def kit(rec, label, path, loc, rot=(0, 0, 0), scale=(1, 1, 1), solid=False):
    """Place a pack mesh. solid: it collides, through its fitted-collision copy (Collision/solid.py)."""
    m = ue.load_asset(path)
    assert m, path
    a = eas.spawn_actor_from_object(m, ue.Vector(*loc), ue.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1]))
    a.set_actor_scale3d(ue.Vector(*scale))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + '/Kit')
    if solid:
        SOLID['make_solid'](a)
    else:
        a.set_actor_enable_collision(False)
        for c in a.get_components_by_class(ue.StaticMeshComponent):
            c.set_collision_profile_name('NoCollision')
    rec['spawned'].append(a.get_actor_label())
    return a


def repaint(actor, screen_mat=None):
    paint = [ue.load_asset(MATS['Struct']), ue.load_asset(MATS['Steel']), ue.load_asset(MATS['Light'])]
    c = actor.static_mesh_component
    for i, mat in enumerate(c.get_materials()):
        nm = mat.get_name().lower() if mat else ''
        if 'emis' in nm or 'screen' in nm:
            if screen_mat:
                c.set_material(i, screen_mat)
        elif not any(k in nm for k in ('light', 'glow', 'glass', 'decal')):
            c.set_material(i, paint[i % 3])


# kit yaw: COMPUTER_01 faces local +y (turned 180 to face the room), COMPUTER_02 faces local -y
YAW_C1 = globals().get('YAW_C1', 180.0)
YAW_C2 = globals().get('YAW_C2', 0.0)


def kit_pieces(rec, mats):
    # R1 standing workstations and R2 desk consoles
    for i, x in enumerate((5800.0, 6400.0)):
        k = kit(rec, 'Workstation%d' % i, KIT + 'PROP/COMPUTER/SM_COMPUTER_01', (x, -800, 423 + 78.4), (0, YAW_C1, 0))
        repaint(k, mats[disp(1 if i else 3, 'T')])
    for i, x in enumerate((7200.0, 7900.0)):
        k = kit(rec, 'Console%d' % i, KIT + 'PROP/COMPUTER/SM_COMPUTER_02', (x, -805, 520 + 40.8), (0, YAW_C2, 0), (.8, .8, .8))
        repaint(k, mats[disp(0 if i else 2, 'C')])
    # raised bay ceilings: kit ceiling modules, repainted
    for key, (x0, x1, y0, y1) in BAYS.items():
        for i in range(2):
            for j in range(3):
                cx = x0 + (x1 - x0) * (i + .5) / 2
                cy = y0 + (y1 - y0) * (j + .5) / 3
                k = kit(rec, 'Bay%s_%d%d' % (key, i, j), KIT + 'SRTUCTURE/CEILING/SM_CEILING_04', (cx, cy, BAYZ - 4 + BAY_LIFT),
                        scale=((x1 - x0) / 2 / 600, (y1 - y0) / 3 / 200, 1), solid=True)
                repaint(k)
    # frame beams: L4-D / L4-E boundary and the shaft edge
    k = kit(rec, 'BeamBoundary', KIT + 'SRTUCTURE/DOOR_FRAME/SM_FRAME_05', (6800, -1400, CEIL - 56.5 + BEAM_LIFT), (0, 90, 0), (1.25, 1, 1), solid=True)
    k = kit(rec, 'BeamShaft', KIT + 'SRTUCTURE/DOOR_FRAME/SM_FRAME_05', (7300, -2040, CEIL - 56.5 + BEAM_LIFT), (0, 0, 0), (1.25, 1, 1), solid=True)
    # cable risers in the two south corners of the shaft (well clear of the flight band)
    for x in (6880.0, 7720.0):
        for i, z in enumerate((400 + 256, 400 + 256 + 510, 400 + 256 + 1020)):
            kit(rec, 'ShaftCables%d_%d' % (x, i), KIT + 'CABLE_PIPE/SM_CABLE_MASS_01', (x, -3100 + 19.5, z), solid=True)
    # cable mass at the distribution cabinets, kit vent on the server room cooling unit
    kit(rec, 'DBCables', KIT + 'CABLE_PIPE/SM_CABLE_MASS_02', (8410, -1415, 420 + 121.4 * .6), scale=(.6, .6, .6))
    kit(rec, 'ServerVent0', '/Game/SF_Brutalist_city/Meshes/Vent/SM_vent', (SERVER[0] + 40, SERVER[3] - 40, 560))
    kit(rec, 'ServerVent1', '/Game/SF_Brutalist_city/Meshes/Vent/SM_vent', (SERVER[0] + 85, SERVER[3] - 40, 560))


def door(rec):
    """D4: a second instance of the hatch's automatic slide door (10 m approach trigger, leaves without collision),
    scaled to the 4 x 4 m opening."""
    bp = ue.load_asset(DOOR_BP)
    a = eas.spawn_actor_from_class(bp.generated_class(), ue.Vector(5250, -1200, F), ue.Rotator(roll=0, pitch=0, yaw=0))
    a.set_actor_scale3d(ue.Vector(1, 1.71, 1.46))
    a.set_actor_label(P + 'D4Door')
    a.set_folder_path(FOLDER + '/Doors')
    rec['spawned'].append(a.get_actor_label())
    return a


def light(rec, cls, label, loc, rot, color, intensity, radius, shadows=False, **extra):
    a = eas.spawn_actor_from_class(cls, ue.Vector(*loc), ue.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + '/Lights')
    c = a.light_component
    c.set_editor_property('intensity_units', ue.LightUnits.CANDELAS)
    c.set_intensity(intensity)
    c.set_light_color(ue.LinearColor(*[v / 255 for v in color], 1))
    c.set_editor_property('attenuation_radius', radius)   # set_attenuation_radius() does not stick in the editor (stayed 1000)
    c.set_cast_shadows(shadows)
    for k, v in extra.items():
        c.set_editor_property(k, v)
    rec['spawned'].append(a.get_actor_label())
    return a


TASK = (228, 236, 255)
SCREEN = (150, 205, 255)


def lights(rec):
    for k, (x0, x1, y0, y1) in BAYS.items():
        light(rec, ue.RectLight, 'Bay' + k, ((x0 + x1) / 2, (y0 + y1) / 2, BAYZ - 60), (-90, 0), TASK, 55, 1500, True,
              source_width=x1 - x0 - 100, source_height=y1 - y0 - 100, barn_door_angle=70, barn_door_length=20)
    for k, (x0, x1) in REC.items():
        light(rec, ue.RectLight, 'Recess' + k, ((x0 + x1) / 2, YN + 37, HEAD - 12), (-75, 90), SCREEN, 30, 650, True,
              source_width=x1 - x0 - 100, source_height=12)
    light(rec, ue.RectLight, 'RecessR3', (XE + 37, (R3[0] + R3[1]) / 2, HEAD - 12), (-75, 0), SCREEN, 25, 600, True,
          source_width=R3[1] - R3[0] - 80, source_height=12)
    light(rec, ue.PointLight, 'Server', (5680, -1760, 800), (0, 0), (110, 200, 255), 10, 600)
    light(rec, ue.PointLight, 'Divider', (4700, -1550, 700), (0, 0), (120, 180, 255), 3, 450)
    light(rec, ue.PointLight, 'ShaftWest', (6880, -2600, 1300), (0, 0), (120, 170, 255), 14, 950)
    light(rec, ue.PointLight, 'ShaftSouth', (7300, -3020, 700), (0, 0), (120, 170, 255), 8, 700)
    light(rec, ue.PointLight, 'D4', (5360, -1200, 740), (0, 0), (150, 255, 190), 3, 320)
    light(rec, ue.PointLight, 'Portal', (8560, -2000, 1080), (0, 0), (200, 215, 255), 10, 800)


def signage(rec):
    labels = own()
    ref = labels.get('Induction_UpperGateMark')
    rc = ref.text_render if ref else None
    DARK = (18, 18, 20)
    items = [
        ('Mark_Wing', 'Z3   CONTROL WING', (5401.5, -1250, 1010), 0, 26, None),
        ('Mark_Wing2', 'CORE MONITORING  /  OPERATIONS', (5401.5, -1250, 978), 0, 11, (200, 210, 215)),
        ('Mark_R1', 'CORE MONITORING', ((REC['R1'][0] + REC['R1'][1]) / 2, RB - 7, 1072), -90, 20, None),
        ('Mark_R2', 'CORE STATUS   INDUCTION Z1', ((REC['R2'][0] + REC['R2'][1]) / 2, RB - 7, 1068), -90, 24, None),
        ('Mark_R3', 'DB-3   DISTRIBUTION', (R3[2] - 7, (R3[0] + R3[1]) / 2, 1060), 180, 16, None),
        ('Mark_Server', 'S-3   SERVER ROOM   NO ACCESS', (5700, -1585.5, 887), 90, 11, None),
        ('Mark_Shaft', 'VT-1   VERTICAL TRANSFER', (SHAFT[0] + 1.5, -2600, 1250), 0, 40, None),
        ('Mark_Shaft2', 'ROOF ACCESS   KEEP CLEAR OF THE LAUNCH RING', (SHAFT[0] + 1.5, -2600, 1205), 0, 13, (200, 210, 215)),
        ('Mark_Portal', 'GW-1   CORE GALLERY   >', (PORTAL_X - 71.5, -2000, 1175), 180, 16, None),
        ('Mark_Divider', 'Z3   CONTROL WING   >', (DIV[0] - 3, (DIV[2] + DIV[3]) / 2, 620), 180, 18, None),
        ('Mark_DB3', 'DANGER   400 V', (R3[2] - 66.6, R3[0] + 10 + 25, 637.5), 180, 4.4, DARK),
    ]
    for name, text, loc, yaw, size, col in items:
        a = eas.spawn_actor_from_class(ue.TextRenderActor, ue.Vector(*loc), ue.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label(P + name)
        a.set_folder_path(FOLDER + '/Labels')
        t = a.text_render
        t.set_text(text)
        t.set_world_size(size)
        t.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(ue.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if rc:
            t.set_text_material(rc.text_material)
            t.set_font(rc.font)
            if col is None:
                t.set_text_render_color(rc.text_render_color)
        if col is not None:
            t.set_text_render_color(ue.Color(r=col[0], g=col[1], b=col[2], a=255))
        t.set_collision_profile_name('NoCollision')
        t.set_cast_shadow(False)
        rec['spawned'].append(P + name)


def clear_build(full):
    b = full.get('build')
    if not b:
        return
    labels = own()
    spawned = set(b['spawned'])
    for act in eas.get_all_level_actors():
        if act.get_actor_label() in spawned and str(act.get_folder_path()).startswith(FOLDER):
            eas.destroy_actor(act)
    for p in b['assets']:
        if p.startswith(MESH_DIR + '/SM_CW_') and db.does_asset_exist(p):
            db.delete_asset(p)
    restore_hidden(labels, b['hidden'])
    full.pop('build')


def stage_build():
    ensure_level()
    full = load_record()
    assert 'carve' in full, 'carve first'
    clear_build(full)
    rec = dict(spawned=[], assets=[], hidden={})
    full['build'] = rec
    try:
        labels = own()
        hide(rec, labels[DIVIDER], keep_collision=True)            # A(a): drawn as a glazed frame, collision kept
        mats = {k: ue.load_asset(p) for k, p in MATS.items()}
        mats.update(FD['materials'](False))
        mats.update(extra_materials())
        mpc = core_state()
        mats.update(display_set(core_display_material(mpc)))
        assert all(mats.values()), [k for k, v in mats.items() if not v]
        for name, fn, o in (('Architecture', architecture, (7000, -1400, 900)), ('Recesses', recesses, (7000, -800, 700)),
                            ('ServerRoom', server_room, (5680, -1750, 600)), ('Divider', divider, (4700, -1550, 600)),
                            ('Shaft', shaft, (7300, -2600, 1200))):
            a = Asm(name, o)
            fn(a)
            if a.parts:
                bake(a, mats, rec)
        kit_pieces(rec, mats)
        door(rec)
        signage(rec)
        lights(rec)
    finally:
        save_record(full)
    les.save_current_level()
    return dict(spawned=len(rec['spawned']), assets=len(rec['assets']), hidden=list(rec['hidden']))


def stage_revert():
    ensure_level()
    full = load_record()
    clear_build(full)
    c = full.get('carve')
    if c:
        labels = own()
        for l in c['spawned']:
            if l in labels:
                eas.destroy_actor(labels[l])
        restore_hidden(labels, c['hidden'])
        full.pop('carve')
    save_record(full)
    les.save_current_level()
    return 'reverted'


result = {}
try:
    for s in globals().get('STAGES', []):
        result[s] = globals()['stage_' + s]()
    open(OUT, 'w').write('ok ' + json.dumps(result))
except Exception:
    open(OUT, 'w').write(traceback.format_exc())
    raise
