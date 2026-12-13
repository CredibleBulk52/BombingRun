"""Red team material set for the Induction red base, in /Game/BombingRun/Induction/RedTeam.

Nothing here edits a blue (shared) asset: every red asset is a duplicate, so the blue base cannot change.

Three kinds of red asset:
1. Team colour instances: duplicates of the blue team-colour instances with crimson parameters.
2. Team colour materials: duplicates of materials whose blue is written into their shader code (core field, arcs).
3. Mirrored-space materials: the red base is the blue base turned 180 degrees about the arena centre (x, y -> -x, -y).
   Some blue materials read absolute world positions (basin wells, kiln swirl centre, launch pad centre, view
   directions). Their red twins multiply every world-space position or direction by (-1, -1, 1) before use, so they
   see exactly what the blue originals see. Instances of those materials are re-parented copies.
4. Core state: the control-wing displays read MPC_CoreState. Red gets its own MPC_CoreState_Red, so a future score or
   overload cue on one core cannot drive the other team's displays.

Run in the editor (idempotent; `rebuild=True` recreates everything):
    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/red_materials.py')['build']()
`remap()` returns {blue asset path: red asset path} for the mirror stage.
"""
import json

import unreal as ue

REMAP_FILE = 'C:/Dev/BombingRun/Tools/Art/RedBase/material_remap.json'

RT = '/Game/BombingRun/Induction/RedTeam'
eal = ue.EditorAssetLibrary
mel = ue.MaterialEditingLibrary

# Crimson identity. Deep cool reds (hue ~345-352) so the team colour separates from the orange-red volcanic light.
CRIMSON = dict(
    deep=(0.34, 0.022, 0.05),        # replaces cobalt (0.03, 0.12, 0.30)
    deep_metal=(0.36, 0.028, 0.058), # replaces MI_Cobalt (0.025, 0.135, 0.34)
    emissive=(1.0, 0.045, 0.13),     # replaces MI_emissive_Blue (0.02, 0.25, 1.0)
    cloth=(0.25, 0.012, 0.032),      # banner cloth (0.016, 0.08, 0.23)
    seam=(0.14, 0.006, 0.018),       # banner seam (0.008, 0.042, 0.13)
    pilot=(1.0, 0.04, 0.16),         # MI_Z1_Pilot (0.039, 0.21, 1.0)
    ice=(1.0, 0.30, 0.42),           # MI_Z1_Ice (0.12, 0.58, 1.0): pale crimson-white field edge
    lamp=(1.0, 0.10, 0.22),          # MI_TH_LampBlue (0.2, 0.5, 1.0)
    disp=(1.0, 0.32, 0.42),          # MI_CW_Disp4B (0.35, 0.55, 1.0): the one blue team panel in the control wing
)

# (blue instance, red name, {vector param: colour})
TEAM_MIS = [
    ('/Game/BombingRun/Induction/Surfaces2/MI_S2_Cobalt', 'MI_S2_Crimson', {'WallTint': 'deep', 'FloorTint': 'deep'}),
    ('/Game/BombingRun/Induction/Materials/MI_Cobalt', 'MI_Crimson', {'Color': 'deep_metal', 'Base Color': 'deep_metal'}),
    ('/Game/BombingRun/Materials/Art/MI_emissive_Blue', 'MI_emissive_Crimson', {'Emissive Color': 'emissive'}),
    ('/Game/BombingRun/Induction/CoreZ1/MI_Z1_Pilot', 'MI_Z1_Pilot_Red', {'Col': 'pilot'}),
    ('/Game/BombingRun/Induction/CoreZ1/MI_Z1_Ice', 'MI_Z1_Ice_Red', {'Col': 'ice'}),
    ('/Game/BombingRun/Induction/TransformerHall/Materials/MI_TH_LampBlue', 'MI_TH_LampCrimson', {'Col': 'lamp'}),
] + [('/Game/BombingRun/Induction/BlueFidelity/MI_Banner%s%s' % (b, p), 'MI_Banner%s%s_Red' % (b, p), {'Color': c})
     for b in ('North', 'South', 'Gantry') for p, c in (('Cloth', 'cloth'), ('Seam', 'seam'))]

# Shader-code colour swaps (blue material, red name, [(old, new) in the Custom node code]).
CODE_SWAPS = [
    ('/Game/BombingRun/Induction/CoreZ1/M_Z1_Field', 'M_Z1_Field_Red', [
        ('float3(.008,.092,.87)', 'float3(.87,.008,.085)'),
        ('float3(.14,.77,1.)', 'float3(1.,.25,.36)'),
        ('float3(.75,1.,1.)', 'float3(1.,.78,.8)')]),
    ('/Game/BombingRun/Induction/CoreZ1/M_Z1_Arc', 'M_Z1_Arc_Red', [('float3(.08,.52,1.)', 'float3(1.,.12,.26)')]),
]

# Materials that read absolute world-space positions or directions.
MIRROR = [
    '/Game/BombingRun/Induction/BasinFX/M_Basin_Air',
    '/Game/BombingRun/Induction/BasinFX/M_Basin_Oxide',
    '/Game/BombingRun/Induction/BasinFX/M_Basin_Steel',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Cinders',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Element',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Impeller',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Melt',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Oxide',
    '/Game/BombingRun/Induction/Collector/M_Kiln_Vapour',
    '/Game/BombingRun/Induction/Conduits/M_ConfinedCurrent',
    '/Game/BombingRun/Induction/CoolantExchange/M_CX_SightGlass',
    '/Game/BombingRun/Induction/CoreZ1/M_Z1_Discharge',
    '/Game/BombingRun/Induction/CoreZ1/M_Z1_Magma',
    '/Game/BombingRun/Induction/CoreZ1/M_Z1_Steam',
    '/Game/BombingRun/Induction/Z3Operations/M_Z3_Launch',
    '/Game/BombingRun/Induction/Z3Operations/M_Z3_Sweep',
]
# Team colour in the launch-shaft shaders (jump-pad team FX), applied to their mirrored twins.
MIRROR_COLOR_SWAPS = {
    '/Game/BombingRun/Induction/Z3Operations/M_Z3_Launch': [
        ('float3(.006,.038,.07)+float3(.016,.29,.66)', 'float3(.07,.006,.012)+float3(.66,.026,.09)'),
        ('float3(.33,.94,1.)*chevron', 'float3(1.,.36,.44)*chevron')],
    '/Game/BombingRun/Induction/Z3Operations/M_Z3_Sweep': [
        ('float3(.011,.125,.26)+v*float3(.18,.78,1.)', 'float3(.26,.011,.028)+v*float3(1.,.2,.3)')],
}
WORLD_KINDS = (ue.MaterialExpressionWorldPosition, ue.MaterialExpressionCameraPositionWS,
               ue.MaterialExpressionActorPositionWS, ue.MaterialExpressionObjectPositionWS,
               ue.MaterialExpressionCameraVectorWS, ue.MaterialExpressionVertexNormalWS,
               ue.MaterialExpressionPixelNormalWS, ue.MaterialExpressionReflectionVectorWS)

# Materials whose world-position offset is computed in the actor's local frame and returned as if it were world
# space (true only for unrotated actors). The red twin turns the offset through TransformVector local->world,
# which is the identity for the blue (unrotated) originals.
LOCAL_WPO = [
    '/Game/BombingRun/Induction/TransformerHall/Materials/M_TH_Rotor',
    '/Game/BombingRun/Induction/TransformerHall/Materials/M_TH_SparkShower',
]

MPC = '/Game/BombingRun/Induction/ControlWing/MPC_CoreState'
MPC_USERS = ['/Game/BombingRun/Induction/ControlWing/M_CW_CoreDisplay', '/Game/BombingRun/Induction/Z3Operations/M_Z3_Plant']


def red_path(name):
    return RT + '/' + name


def _dup(src, name, rebuild):
    dst = red_path(name)
    if eal.does_asset_exist(dst):
        if not rebuild:
            return eal.load_asset(dst), False
        assert eal.delete_asset(dst), dst
    obj = eal.duplicate_asset(src, dst)
    assert obj, (src, dst)
    return obj, True


def _set_vec(mi, param, rgb):
    assert mel.set_material_instance_vector_parameter_value(mi, param, ue.LinearColor(*rgb, 1.0)), (mi.get_name(), param)


def _customs(m):
    return [e for e in mel.get_material_expressions(m) if isinstance(e, ue.MaterialExpressionCustom)]


def _mirror_graph(m):
    """Feed every world-space position/direction node through (-1,-1,1) (or (-1,-1) for an XY output)."""
    exprs = list(mel.get_material_expressions(m))
    worlds = [e for e in exprs if isinstance(e, WORLD_KINDS)]
    changed = 0
    for w in worlds:
        uses = []
        for c in exprs:
            if c is w:
                continue
            names = mel.get_material_expression_input_names(c)
            ins = mel.get_inputs_for_material_expression(m, c)
            outs = mel.get_input_node_output_names_for_material_expression(c)
            for name, src, out in zip(names, ins, outs):
                if src == w:
                    uses.append((c, name, out))
        if not uses:
            continue
        x, y = mel.get_material_expression_node_position(w)
        flips = {}
        for c, name, out in uses:
            if out in ('Z', 'B', 'z'):
                continue
            key = 'XY' if out in ('XY', 'RG') else (out or '')
            if key not in flips:
                k = mel.create_material_expression(m, ue.MaterialExpressionConstant3Vector if key != 'XY'
                                                   else ue.MaterialExpressionConstant2Vector, x + 60, y + 120)
                if key == 'XY':
                    k.set_editor_property('r', -1.0)
                    k.set_editor_property('g', -1.0)
                else:
                    k.set_editor_property('constant', ue.LinearColor(-1, -1, 1, 0))
                mul = mel.create_material_expression(m, ue.MaterialExpressionMultiply, x + 160, y)
                assert mel.connect_material_expressions(w, out, mul, 'A')
                assert mel.connect_material_expressions(k, '', mul, 'B')
                flips[key] = mul
            assert mel.connect_material_expressions(flips[key], '', c, name), (m.get_name(), name)
            changed += 1
    # Outputs wired straight to a world node (not expected in these materials) would be missed: check.
    for prop in (ue.MaterialProperty.MP_EMISSIVE_COLOR, ue.MaterialProperty.MP_BASE_COLOR, ue.MaterialProperty.MP_OPACITY,
                 ue.MaterialProperty.MP_NORMAL, ue.MaterialProperty.MP_WORLD_POSITION_OFFSET):
        n = mel.get_material_property_input_node(m, prop)
        assert not isinstance(n, WORLD_KINDS), (m.get_name(), prop)
    return changed


WPO_TAG = 'RedBase WPO'


def _wrap_wpo(m, mode):
    """Pass the world-position offset through a frame change: mode 'mirror' multiplies by (-1,-1,1) (graphs whose
    world inputs were mirrored compute the offset in the blue frame); 'local' transforms local->world.
    Returns 'wrapped', 'already' or 'none'."""
    prop = ue.MaterialProperty.MP_WORLD_POSITION_OFFSET
    n = mel.get_material_property_input_node(m, prop)
    if not n:
        return 'none'
    if n.get_editor_property('desc') == WPO_TAG:
        return 'already'
    out = mel.get_material_property_input_node_output_name(m, prop) or ''
    x, y = mel.get_material_expression_node_position(n)
    if mode == 'mirror':
        k = mel.create_material_expression(m, ue.MaterialExpressionConstant3Vector, x + 120, y + 160)
        k.set_editor_property('constant', ue.LinearColor(-1, -1, 1, 0))
        w = mel.create_material_expression(m, ue.MaterialExpressionMultiply, x + 260, y)
        assert mel.connect_material_expressions(n, out, w, 'A')
        assert mel.connect_material_expressions(k, '', w, 'B')
    else:
        w = mel.create_material_expression(m, ue.MaterialExpressionTransform, x + 260, y)
        w.set_editor_property('transform_source_type', ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
        w.set_editor_property('transform_type', ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        assert mel.connect_material_expressions(n, out, w, '')
    w.set_editor_property('desc', WPO_TAG)
    assert mel.connect_material_property(w, '', prop)
    return 'wrapped'


def _code_swap(m, swaps):
    """Replace snippets in the material's custom nodes; returns how many were replaced (0 if already done)."""
    hits = 0
    for c in _customs(m):
        code = c.get_editor_property('code')
        for old, rep in swaps:
            if old in code:
                code = code.replace(old, rep)
                hits += 1
        c.set_editor_property('code', code)
    if hits:
        mel.recompile_material(m)
        eal.save_loaded_asset(m, False)
    return hits


def recolour_mirrors():
    remap_ = remap()
    return {src.split('/')[-1]: _code_swap(eal.load_asset(remap_[src]), sw) for src, sw in MIRROR_COLOR_SWAPS.items()}


def fix_wpo():
    """Bring existing red materials up to date (mirror twins' offsets; local-frame offset twins), re-parent their
    instances, and record the remap. Safe to run again."""
    remap_ = remap()
    log = {}
    for src in MIRROR:
        m = eal.load_asset(remap_[src])
        r = _wrap_wpo(m, 'mirror')
        if r == 'wrapped':
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
        log[m.get_name()] = r
    for src in LOCAL_WPO:
        name = src.split('/')[-1] + '_Red'
        m, new = _dup(src, name, False)
        r = _wrap_wpo(m, 'local')
        if r == 'wrapped':
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
        log[name] = r
        remap_[src] = red_path(name)
    _reparent(remap_, False, log, only=LOCAL_WPO)
    json.dump(remap_, open(REMAP_FILE, 'w'), indent=1, sort_keys=True)
    return log


def _reparent(remap_, rebuild, log, only=None):
    """Instances whose parent got a red twin get a red copy re-parented to it (one level is enough for this set)."""
    reg = ue.AssetRegistryHelpers.get_asset_registry()
    for parent in list(only or remap_):
        if not parent.split('/')[-1].startswith('M_'):
            continue
        for ref in reg.get_referencers(parent.rsplit('.', 1)[0], ue.AssetRegistryDependencyOptions()) or []:
            ref = str(ref)
            if ref.startswith(RT):
                continue
            child = eal.load_asset(ref)
            if not isinstance(child, ue.MaterialInstanceConstant):
                continue
            if child.get_editor_property('parent').get_path_name().split('.')[0] != parent:
                continue
            name = ref.split('/')[-1] + '_Red'
            mi, new = _dup(ref, name, rebuild)
            if new:
                mi.set_editor_property('parent', eal.load_asset(remap_[parent]))
                mel.update_material_instance(mi)
                eal.save_loaded_asset(mi, False)
            remap_[ref] = red_path(name)
            log[name] = 'reparented' if new else 'kept'


def build(rebuild=False):
    if not eal.does_directory_exist(RT):
        eal.make_directory(RT)
    log = {}
    remap = {}
    for src, name, params in TEAM_MIS:
        mi, new = _dup(src, name, rebuild)
        if new:
            for p, key in params.items():
                _set_vec(mi, p, CRIMSON[key])
            eal.save_loaded_asset(mi, False)
        remap[src] = red_path(name)
        log[name] = 'new' if new else 'kept'
    for src, name, swaps in CODE_SWAPS:
        m, new = _dup(src, name, rebuild)
        if new:
            hits = 0
            for c in _customs(m):
                code = c.get_editor_property('code')
                for old, rep in swaps:
                    if old in code:
                        code = code.replace(old, rep)
                        hits += 1
                c.set_editor_property('code', code)
            assert hits == len(swaps), (name, hits)
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
        remap[src] = red_path(name)
        log[name] = 'new' if new else 'kept'
    for src in MIRROR:
        name = src.split('/')[-1] + '_Red'
        m, new = _dup(src, name, rebuild)
        if new:
            n = _mirror_graph(m)
            assert n > 0, name
            _wrap_wpo(m, 'mirror')
            if src in MIRROR_COLOR_SWAPS:
                for c in _customs(m):
                    code = c.get_editor_property('code')
                    for old, rep in MIRROR_COLOR_SWAPS[src]:
                        code = code.replace(old, rep)
                    c.set_editor_property('code', code)
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
            log[name] = 'mirrored %d inputs' % n
        else:
            log[name] = 'kept'
        remap[src] = red_path(name)
    # Independent core state.
    mpc, new = _dup(MPC, 'MPC_CoreState_Red', rebuild)
    if new:
        eal.save_loaded_asset(mpc, False)
    for src in MPC_USERS:
        name = src.split('/')[-1] + '_Red'
        m, new = _dup(src, name, rebuild)
        if new:
            k = 0
            for e in mel.get_material_expressions(m):
                if isinstance(e, ue.MaterialExpressionCollectionParameter):
                    e.set_editor_property('collection', mpc)
                    k += 1
            assert k, name
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
        remap[src] = red_path(name)
        log[name] = 'new' if new else 'kept'
    for src in LOCAL_WPO:
        name = src.split('/')[-1] + '_Red'
        m, new = _dup(src, name, rebuild)
        if new:
            _wrap_wpo(m, 'local')
            mel.recompile_material(m)
            eal.save_loaded_asset(m, False)
        remap[src] = red_path(name)
        log[name] = 'new' if new else 'kept'
    _reparent(remap, rebuild, log)
    json.dump(remap, open(REMAP_FILE, 'w'), indent=1, sort_keys=True)
    return log


def remap():
    """{blue asset path (no object suffix): red asset path}, as recorded by the last build()."""
    return json.load(open(REMAP_FILE))
