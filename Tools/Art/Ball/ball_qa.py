"""Play-mode checks for the Induction ball: pickup (ball hides, carrier wears the team aura), throw, throw-in score,
run-in score, drop on death and return home. Photos of the aura go to Docs/Induction/Ball/qa/.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Ball/ball_qa.py')
    await ns['STEP'](call_tool)        # STEP: pickup, throw, throw_in, run_in, drop_reset
Each step starts PIE if needed and returns a dict of findings.
"""
import asyncio
import base64
import os
import runpy

import unreal as ue

PR = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_run.py')
OUT = 'C:/Dev/BombingRun/Docs/Induction/Ball/qa'
AURA = 'NS_BR_FireBall3_Aura'


def ball_of(w):
    return next(a for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name().startswith('BRBall'))


def goals(w):
    return {a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name(): a
            for a in ue.GameplayStatics.get_all_actors_of_class(w, ue.Actor) if a.get_class().get_name() == 'BRGoal'}


def _tint(c):
    try:
        return str(ue.NiagaraFunctionLibrary.get_niagara_parameter_collection if False else c.get_variable_linear_color('TeamTint'))
    except Exception as ex:
        return 'n/a'


def fx_on(actor):
    out = []
    for c in actor.get_components_by_class(ue.NiagaraComponent):
        a = c.get_asset()
        out.append(dict(asset=a.get_name() if a else None, active=c.is_active(), visible=c.is_visible(),
                        owner_no_see=c.get_editor_property('owner_no_see'), scale=str(c.get_editor_property('relative_scale3d')),
                        tint=_tint(c) if a and a.get_name() == AURA else None))
    return out


def state(w, pawn):
    b = ball_of(w)
    ps = pawn.get_editor_property('player_state')
    gs = ue.GameplayStatics.get_game_state(w)
    return dict(ball_state=str(b.get_editor_property('ball_state')),
                carrier=(b.get_editor_property('carrier').get_name() if b.get_editor_property('carrier') else None),
                ball_loc=[round(v) for v in (b.get_actor_location().x, b.get_actor_location().y, b.get_actor_location().z)],
                radius=b.root_component.get_unscaled_sphere_radius(),
                ball_fx=fx_on(b), glow_visible=b.get_component_by_class(ue.PointLightComponent).is_visible(),
                pawn_fx=fx_on(pawn), team=ps.get_editor_property('team_index') if ps else None,
                scores=list(gs.get_editor_property('team_scores')))


async def photo(call_tool, w, name, target, dist=420.0, yaw=0.0, pitch=-8.0):
    os.makedirs(OUT, exist_ok=True)
    worlds = await call_tool('SceneCaptureToolset.SceneCaptureToolset.ListWorlds')
    world = next(x['world'] for x in worlds if x['worldType'] == 'PIE')
    rot = ue.Rotator(roll=0, pitch=pitch, yaw=yaw)
    loc = target - rot.get_forward_vector() * dist
    cam = dict(location=dict(x=loc.x, y=loc.y, z=loc.z), rotation=dict(pitch=pitch, yaw=yaw, roll=0.0),
               projectionMode='Perspective', fOV=60.0)
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world=world, camera=cam, mode='Lit',
                        options=dict(width=1280, height=720, screenPercentage=1.0))
    p = os.path.join(OUT, name + '.png')
    open(p, 'wb').write(base64.b64decode(r['image']['data']))
    return p


async def settle(t=0.6):
    await asyncio.sleep(t)


async def start():
    w, pawn = await PR['start']()
    return w, pawn


async def pickup(call_tool):
    w, pawn = await start()
    b = ball_of(w)
    before = state(w, pawn)
    home = b.get_actor_location()
    # walk the player onto the ball from 3 m away
    # step onto the ball from 1.5 m away with a sweep, so the overlap fires the way it does when a player runs in
    pawn.set_actor_location_and_rotation(ue.Vector(home.x - 150, home.y, home.z), ue.Rotator(roll=0, pitch=0, yaw=0), False, True)
    await settle(0.3)
    for i in range(10):
        pawn.set_actor_location(ue.Vector(home.x - 150 + 20 * (i + 1), home.y, pawn.get_actor_location().z), True, False)
        await asyncio.sleep(0.05)
        if ball_of(w).get_editor_property('carrier'):
            break
    await settle(1.2)
    after = state(w, pawn)
    pics = [await photo(call_tool, w, 'carrier_side', pawn.get_actor_location(), yaw=90.0),
            await photo(call_tool, w, 'carrier_front', pawn.get_actor_location(), yaw=180.0)]
    return dict(before=before, after=after, photos=pics)


async def run_photos(call_tool):
    """The carrier running: photographs from the side while they move."""
    w, pawn = await start()
    if not ball_of(w).get_editor_property('carrier'):
        await pickup(call_tool)
    pics = []
    for i in range(3):
        for _ in range(8):
            pawn.add_movement_input(ue.Vector(0, 1, 0), 1.0, True)
            await asyncio.sleep(0.05)
        pics.append(await photo(call_tool, w, 'carrier_run_%d' % i, pawn.get_actor_location(), yaw=0.0, dist=500.0))
    return dict(speed=pawn.get_velocity().length(), photos=pics, state=state(w, pawn))


async def throw(call_tool):
    w, pawn = await start()
    if not ball_of(w).get_editor_property('carrier'):
        await pickup(call_tool)
    ctrl = ue.GameplayStatics.get_player_controller(w, 0)
    ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=10, yaw=0))
    await settle(0.2)
    pawn.do_start_firing()
    await asyncio.sleep(0.1)
    pawn.do_stop_firing()
    await settle(0.25)
    mid = state(w, pawn)
    pic = await photo(call_tool, w, 'thrown_ball', ball_of(w).get_actor_location(), yaw=90.0, dist=300.0)
    await settle(2.5)
    end = state(w, pawn)
    return dict(in_flight=mid, landed=end, photo=pic)


async def throw_in(call_tool, stand=1500.0, aim_dz=0.0, floor_from=None):
    """Carry the ball to a spot in front of the enemy goal, aim at its centre and throw. Polls the score for 4 s."""
    w, pawn = await start()
    if not ball_of(w).get_editor_property('carrier'):
        await pickup(call_tool)
    PT = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_tests.py')
    team = pawn.get_editor_property('player_state').get_editor_property('team_index')
    g = goals(w)
    tgt = g['Blue_Goal' if team == 0 else 'Red_Goal']
    gl = tgt.get_actor_location()
    side = -1.0 if gl.x > 0 else 1.0
    x = gl.x + side * stand
    fz = PT['floor_under'](w, x, gl.y, floor_from if floor_from is not None else gl.z + 400)
    pawn.set_actor_location(ue.Vector(x, gl.y, (fz if fz is not None else gl.z) + 100), False, True)
    pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
    await settle(0.8)
    view = pawn.get_actor_location() + ue.Vector(0, 0, pawn.get_editor_property('base_eye_height'))
    d = (gl + ue.Vector(0, 0, aim_dz)) - view
    yaw = ue.MathLibrary.deg_atan2(d.y, d.x)
    pitch = ue.MathLibrary.deg_atan2(d.z, (d.x ** 2 + d.y ** 2) ** 0.5)
    ue.GameplayStatics.get_player_controller(w, 0).set_control_rotation(ue.Rotator(roll=0, pitch=pitch, yaw=yaw))
    gs = ue.GameplayStatics.get_game_state(w)
    before = list(gs.get_editor_property('team_scores'))
    carrying = bool(ball_of(w).get_editor_property('carrier'))
    await settle(0.2)
    pawn.do_start_firing()
    await asyncio.sleep(0.1)
    pawn.do_stop_firing()
    path = []
    after = before
    for _ in range(40):
        await asyncio.sleep(0.1)
        l = ball_of(w).get_actor_location()
        path.append((round(l.x), round(l.z)))
        after = list(gs.get_editor_property('team_scores'))
        if after != before:
            break
    return dict(team=team, goal=tgt.get_name(), floor=fz, carrying=carrying, pitch=round(pitch, 1),
                scores_before=before, scores_after=after, path=path[::4])


async def drop_reset(call_tool):
    """Carrier dies: ball drops loose with its effect back on, aura gone. Then the ball falls below the kill height
    and must come home."""
    w, pawn = await start()
    if not ball_of(w).get_editor_property('carrier'):
        await pickup(call_tool)
    carrying = state(w, pawn)
    ctrl = ue.GameplayStatics.get_player_controller(w, 0)
    ue.GameplayStatics.apply_damage(pawn, 5000.0, ctrl, pawn, ue.DamageType)
    await settle(1.0)
    b = ball_of(w)
    dropped = state(w, pawn)
    dead_fx = fx_on(pawn)
    pic = await photo(call_tool, w, 'dropped_ball', b.get_actor_location(), yaw=90.0, dist=300.0)
    kz = w.get_world_settings().get_editor_property('kill_z')
    l = b.get_actor_location()
    b.set_actor_location(ue.Vector(l.x, l.y, kz - 200.0), False, True)
    await settle(1.5)
    back = ball_of(w)
    home = dict(ball_state=str(back.get_editor_property('ball_state')),
                ball_loc=[round(v) for v in (back.get_actor_location().x, back.get_actor_location().y, back.get_actor_location().z)],
                ball_fx=fx_on(back))
    return dict(carrying_state=carrying['ball_state'], dropped=dict(ball_state=dropped['ball_state'], ball_fx=dropped['ball_fx'],
                glow=dropped['glow_visible'], old_body_fx=dead_fx), kill_z=kz, after_kill_plane=home, photo=pic)


async def run_in(call_tool, stand=700.0):
    """Carry the ball and walk straight into the enemy goal ring."""
    w, pawn = await start()
    if not ball_of(w).get_editor_property('carrier'):
        await pickup(call_tool)
    team = pawn.get_editor_property('player_state').get_editor_property('team_index')
    g = goals(w)
    gl = g['Blue_Goal' if team == 0 else 'Red_Goal'].get_actor_location()
    side = -1.0 if gl.x > 0 else 1.0
    gs = ue.GameplayStatics.get_game_state(w)
    before = list(gs.get_editor_property('team_scores'))
    after = before
    for i in range(int(stand / 25) + 8):
        pawn.set_actor_location(ue.Vector(gl.x + side * (stand - 25 * i), gl.y, gl.z - 60), True, False)
        await asyncio.sleep(0.05)
        after = list(gs.get_editor_property('team_scores'))
        if after != before:
            break
    await settle(0.5)
    return dict(team=team, scores_before=before, scores_after=after, ball_state=str(ball_of(w).get_editor_property('ball_state')),
                pawn_fx=fx_on(pawn))
