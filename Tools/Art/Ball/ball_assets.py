"""Builds Induction's ball effects from the Energy Balls pack's NS_FireBall_3 (the user's pick, 2026-12-13).

  NS_BR_FireBall3       plain copy, the loose ball's look (ABRBall::BallEffect)
  NS_BR_FireBall3_Aura  copy that wraps the carrier: every emitter gets a last Particle Update step that recolours
                        the particle by brightness into User.TeamTint (set per team by ABRBall), so the flames,
                        (the molten shell's material glow follows User.LavaEmissive)
                        the crackling ring and the light keep their shape and fades but take the team colour.
The pack itself is never changed. From execute_python:
    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Ball/ball_assets.py'); await ns['build'](call_tool)
"""
import json

import unreal as ue

nf = {}
exec(open('C:/Dev/BombingRun/Tools/Art/Effects/nfx.py').read(), nf)
T = nf['T']
SRC = '/Game/EnergyBalls/VFX/NS_FireBall_3'
DIR = '/Game/BombingRun/Art/FX/Ball'
BALL = DIR + '/NS_BR_FireBall3'
AURA = DIR + '/NS_BR_FireBall3_Aura'
# Sparks and Glow001 draw dark embers with M_RadialBlack: they suit both teams as they are, and recolouring them turns
# them into grey blobs, so they are left alone.
EMITTERS = ['Sparks001', 'EnergyBall001', 'BlackLines', 'EnergyOutline', 'Source', 'EnergyBall', 'Light']
# brightness of the original orange, times the team colour; alpha (the fades) is kept
RECOLOUR = ('float4(dot(Particles.Color.rgb, float3(0.3, 0.59, 0.11)) * User.TeamTint.rgb * User.TintGain, Particles.Color.a)')


def sp(path):
    n = path.split('/')[-1]
    return path + '.' + n


async def build(call_tool, fresh=True):
    eal = ue.EditorAssetLibrary
    for dst in (BALL, AURA):
        if fresh and eal.does_asset_exist(dst):
            eal.delete_asset(dst)
        if not eal.does_asset_exist(dst):
            assert eal.duplicate_asset(SRC, dst), dst
    S = sp(AURA)
    await call_tool(T + 'AddUserVariables', system={'refPath': S}, variablesToAdd=[
        {'name': 'User.TeamTint', 'type': nf['tdef']('col'),
         'defaultValue': {'struct': {'refPath': '/Script/CoreUObject.LinearColor'}, 'value': {'r': 0.15, 'g': 0.4, 'b': 1.0, 'a': 1.0}}},
        {'name': 'User.TintGain', 'type': nf['tdef']('float'),
         'defaultValue': {'struct': {'refPath': '/Script/Niagara.NiagaraFloat'}, 'value': {'value': 2.2}}},
        {'name': 'User.LavaEmissive', 'type': nf['tdef']('col'),
         'defaultValue': {'struct': {'refPath': '/Script/CoreUObject.LinearColor'}, 'value': {'r': 3.0, 'g': 8.0, 'b': 20.0, 'a': 0.0}}}])
    # the molten shell (EnergyBall001, MI_LavaNoise) takes its glow from the material, not the particle colour:
    # bind the material's EmissiveColor to User.LavaEmissive so the team colour reaches it too
    await nf['set_renderer'](call_tool, S, 'EnergyBall001', 0, {'MaterialParameters': {
        'attributeBindings': [{'materialParameterName': 'EmissiveColor',
                               'niagaraVariable': {'name': 'User.LavaEmissive', 'typeDefHandle': nf['tdef']('col')}}],
        'scalarParameters': [], 'vectorParameters': [], 'textureParameters': [], 'staticBoolParameters': []}})
    out = {}
    for e in EMITTERS:
        mod, ins = await nf['add_setparams'](call_tool, S, e, 'ParticleUpdateScript', [('Particles.Color', 'col')])
        r = await nf['setin'](call_tool, S, e, 'ParticleUpdateScript', mod, [ins[0]], ('expr', RECOLOUR))
        out[e] = mod
    c, s = await nf['issues'](call_tool, S)
    for p in (BALL, AURA):
        eal.save_asset(p, only_if_is_dirty=False)
    return out, json.dumps(c)[:600], json.dumps(s)[:900]
