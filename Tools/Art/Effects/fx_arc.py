# Antenna lightning: NS_BR_AntennaArc, a tuned copy of Epic's NS_TeslaCoil (Niagara Examples Pack,
# /Game/NiagaraExamples/FX_Ribbons). The Tesla coil already does what we want: a fresh curl-noise
# ribbon path every strike, random branches, a flash light, sparks and a puff of smoke at the ends.
# We scale it up for a 53 m span between two masts, make the strikes intermittent, and take the
# colour from a user parameter so the Red base gets red bolts.
#
#   fa = {}; exec(open(r'C:/Dev/BombingRun/Tools/Art/Effects/fx_arc.py').read(), fa)
#   await fa['build'](call_tool)
import json
import unreal

SRC = '/Game/NiagaraExamples/FX_Ribbons/NS_TeslaCoil'
DIR = '/Game/BombingRun/Induction/Effects'
NAME = 'NS_BR_AntennaArc'
SYS = DIR + '/' + NAME + '.' + NAME
NF = r'C:/Dev/BombingRun/Tools/Art/Effects/nfx.py'

BLUE = (0.10, 0.32, 1.0, 1.0)
RED = (1.0, 0.10, 0.04, 1.0)

# (emitter, script, module, input) -> value, see nfx.setin for the value forms
TUNE = [
    ('Arc_Main', 'ParticleSpawnScript', 'Arc_Spawn', 'Lead Width', ('float', 70.0)),
    ('Arc_Main', 'ParticleSpawnScript', 'Arc_Spawn', 'Branch Width', ('float', 32.0)),
    ('Arc_Main', 'ParticleSpawnScript', 'Arc_Spawn', 'Branch Length Min', ('float', 450.0)),
    ('Arc_Main', 'ParticleSpawnScript', 'Arc_Spawn', 'Branch Length Max', ('float', 1400.0)),
    ('Arc_Main', 'EmitterUpdateScript', 'Arc_Setup', 'Lead Particle Count', ('int', 48)),
    ('Arc_Main', 'ParticleUpdateScript', 'Arc_Update', 'Noise Magnitude', ('float', 320.0)),
    ('Arc_Main', 'ParticleUpdateScript', 'Arc_Update', 'Noise Frequency', ('float', 2.5)),
    # intermittent: each 0.5 s loop strikes only some of the time, so gaps and double strikes vary
    ('Arc_Main', 'EmitterUpdateScript', 'SpawnBurst_Instantaneous', 'Use Spawn Probability', ('bool', True)),
    ('Arc_Main', 'EmitterUpdateScript', 'SpawnBurst_Instantaneous', 'Spawn Probability', ('float', 0.38)),
]


async def build(call_tool, tune_only=False):
    nf = {}
    exec(open(NF).read(), nf)
    T = nf['T']
    si = nf['setin']
    eal = unreal.EditorAssetLibrary
    if not tune_only:
        if eal.does_asset_exist(DIR + '/' + NAME):
            eal.delete_asset(DIR + '/' + NAME)
        eal.duplicate_asset(SRC, DIR + '/' + NAME)
        await call_tool(T + 'AddUserVariables', system={'refPath': SYS}, variablesToAdd=[
            {'name': 'User.ArcColor', 'type': nf['tdef']('col'),
             'defaultValue': {'struct': {'refPath': nf['TYPEDEF']['col']}, 'value': dict(zip('rgba', BLUE))}}])
        # System.Color (used by every emitter) now follows User.ArcColor
        top = nf['_j'](await call_tool(T + 'GetScriptStackTopology', scriptRef=nf['ref'](SYS, script='SystemSpawnScript')))
        mod = [m['moduleName'] for m in top['modules'] if any(i['name'] == 'System.Color' for i in m['inputs'])][0]
        await si(call_tool, SYS, None, 'SystemSpawnScript', mod, ['System.Color'], ('link', 'User.ArcColor', 'col'))
    res = []
    for em, sc, mod, inp, val in TUNE:
        try:
            await si(call_tool, SYS, em, sc, mod, [inp], val)
            res.append((em, mod, inp, 'ok'))
        except Exception as e:
            res.append((em, mod, inp, str(e)[:200]))
    eal.save_asset(DIR + '/' + NAME)
    return res
