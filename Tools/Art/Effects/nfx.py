# Small helpers for authoring Niagara systems through the NiagaraToolsets MCP toolset.
# Load inside execute_python:  nf = {}; exec(open(r'C:/Dev/BombingRun/Tools/Art/Effects/nfx.py').read(), nf)
# then  await nf['setin'](call_tool, SYS, 'Arc', 'EmitterUpdateScript', 'EmitterState', ['Life Cycle Mode'], ('enum', 'Self'))
import json

T = 'NiagaraToolsets.NiagaraToolset_System.'


def _j(r):
    return json.loads(r) if isinstance(r, str) else r


def ref(sys_path, emitter=None, script=None, module=None, inputs=None, renderer=-1):
    d = {'system': {'refPath': sys_path}}
    if emitter: d['emitterName'] = emitter
    if script: d['scriptName'] = script
    if module: d['moduleName'] = module
    if inputs: d['inputNameStack'] = list(inputs)
    if renderer >= 0: d['rendererIndex'] = renderer
    return d


TYPES = {
    'float': '/Script/Niagara.NiagaraFloat',
    'int': '/Script/Niagara.NiagaraInt32',
    'bool': '/Script/Niagara.NiagaraBool',
    'vec': '/Script/CoreUObject.Vector3f',
    'pos': '/Script/Niagara.NiagaraPosition',
    'col': '/Script/CoreUObject.LinearColor',
    'vec2': '/Script/CoreUObject.Vector2f',
}
# Niagara type definitions for SetParameters entries / linked inputs
TYPEDEF = {
    'float': '/Script/Niagara.NiagaraFloat',
    'int': '/Script/Niagara.NiagaraInt32',
    'bool': '/Script/Niagara.NiagaraBool',
    'vec': '/Script/CoreUObject.Vector3f',
    'pos': '/Script/Niagara.NiagaraPosition',
    'col': '/Script/CoreUObject.LinearColor',
    'vec2': '/Script/CoreUObject.Vector2f',
    'vec4': '/Script/CoreUObject.Vector4f',
}


def tdef(t):
    return {'classStructOrEnum': {'refPath': TYPEDEF[t]}, 'bIsStatic': False}


async def setin(call_tool, sys_path, emitter, script, module, inputs, val):
    r = ref(sys_path, emitter, script, module, inputs)
    kind = val[0]
    if kind == 'enum':
        sch = _j(await call_tool(T + 'GetStackInputSchema', stackInputRef=r))
        ent = [e for e in sch['enumEntries'] if e['displayName'] == val[1] or e['name'].endswith(val[1])]
        if not ent:
            raise RuntimeError('enum %s not in %s' % (val[1], [e['displayName'] for e in sch['enumEntries']]))
        data = {'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum'},
                'value': {'enum': sch['type']['classStructOrEnum'], 'enumName': ent[0]['name']}}
    elif kind == 'expr':
        data = {'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression'},
                'value': {'hlslExpression': val[1]}}
    elif kind == 'link':
        data = {'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_Linked'},
                'value': {'linkedVariable': {'name': val[1], 'type': tdef(val[2])}}}
    elif kind == 'dyn':
        data = {'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_DynamicInput'},
                'value': {'dynamicInputAsset': {'refPath': val[1]}}}
    elif kind in ('float', 'int'):
        data = {'struct': {'refPath': TYPES[kind]}, 'value': {'value': val[1]}}
    elif kind == 'bool':
        data = {'struct': {'refPath': TYPES[kind]}, 'value': {'value': -1 if val[1] else 0}}
    elif kind in ('vec', 'pos'):
        x, y, z = val[1]
        data = {'struct': {'refPath': TYPES[kind]}, 'value': {'x': x, 'y': y, 'z': z}}
    elif kind == 'col':
        r_, g, b, a = val[1]
        data = {'struct': {'refPath': TYPES[kind]}, 'value': {'r': r_, 'g': g, 'b': b, 'a': a}}
    elif kind == 'vec2':
        x, y = val[1]
        data = {'struct': {'refPath': TYPES[kind]}, 'value': {'x': x, 'y': y}}
    else:
        raise RuntimeError('unknown kind ' + kind)
    return _j(await call_tool(T + 'SetStackInputData', stackInputRef=r, inputData=data))


async def inputs(call_tool, sys_path, emitter, script, module, visible_only=True):
    t = _j(await call_tool(T + 'GetModuleTopology', moduleRef=ref(sys_path, emitter, script, module)))
    return [(i['name'], i['type']['classStructOrEnum']['refPath'].split('.')[-1] if i['type'].get('classStructOrEnum') else None)
            for i in t['inputs'] if (i['bIsVisible'] or not visible_only)]


async def add_module(call_tool, sys_path, emitter, script, asset):
    t = _j(await call_tool(T + 'AddModule', moduleLocationRef=ref(sys_path, emitter, script), moduleAsset={'refPath': asset}))
    return t['moduleName']


async def add_setparams(call_tool, sys_path, emitter, script, params):
    """params: list of (name, type). Values are set afterwards with setin(..., [name], ('expr', ...))."""
    entries = [{'variable': {'name': n, 'type': tdef(t)}} for n, t in params]
    t = _j(await call_tool(T + 'AddSetParametersModule', moduleLocationRef=ref(sys_path, emitter, script), parameters=entries))
    return t['moduleName'], [i['name'] for i in t['inputs']]


async def renderer_data(call_tool, sys_path, emitter, idx):
    d = _j(await call_tool(T + 'GetRendererData', rendererRef=ref(sys_path, emitter, renderer=idx)))
    return d


async def set_renderer(call_tool, sys_path, emitter, idx, props):
    return _j(await call_tool(T + 'SetRendererData', rendererRef=ref(sys_path, emitter, renderer=idx),
                              rendererData={'propertyValues': json.dumps(props)}))


async def add_renderer(call_tool, sys_path, emitter, cls):
    d = _j(await call_tool(T + 'AddRenderer', newRendererLocation=ref(sys_path, emitter),
                           rendererClass={'refPath': '/Script/Niagara.' + cls}))
    return d['rendererIndex']


async def issues(call_tool, sys_path):
    c = _j(await call_tool(T + 'GetSystemCompileState', system={'refPath': sys_path}))
    s = _j(await call_tool(T + 'GetStackIssues', system={'refPath': sys_path}))
    return c, s
