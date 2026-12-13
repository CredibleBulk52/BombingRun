"""Play-mode QA for our areas, after collision moved into the build scripts. Needs PIE running (4 jumps: the quad jump
mutator) and the MCP's async call_tool:

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_qa.py')
    res = await ns['runs'](call_tool)        # full-speed runs along each route: distance vs expected, snags
    res = await ns['jumps'](call_tool)       # quad jumps under the lifted steel and the new solids: peak, landing
    res = ns['clearance']()                  # player capsule swept along every route at standing height
    res = ns['beams']()                      # projectile-channel traces: the beam stops on the visible surface
    res = await ns['discs']()                # teleport discs thrown at walls, equipment and the lifted steel
Walks into every bay and ball drops/throws are pie_tests.py (bays, balls).
"""
import asyncio
import math

import unreal as ue

PT = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/pie_tests.py')
pie, hold, floor_under = PT['pie'], PT['hold'], PT['floor_under']

# name: start (x, y, floor z), yaw, seconds
RUNS = {
    'TH_centre_W_to_E': ((5450, 1400, 400), 0, 3.0), 'TH_centre_E_to_W': ((8250, 1400, 400), 180, 3.0),
    'TH_south_side': ((5450, 1000, 400), 0, 3.0), 'TH_north_side': ((5450, 1820, 400), 0, 3.0),
    'LinkW_S_to_N': ((6300, 1950, 400), 90, 2.4), 'LinkW_N_to_S': ((6300, 3450, 400), -90, 2.4),
    'LinkE_S_to_N': ((8400, 1950, 400), 90, 2.4), 'LinkE_N_to_S': ((8400, 3450, 400), -90, 2.4),
    'PH_centre_W_to_E': ((5450, 4000, 400), 0, 5.0), 'PH_centre_E_to_W': ((10200, 4000, 400), 180, 5.0),
    'PH_north_side': ((5450, 4420, 400), 0, 5.0), 'PH_south_side': ((5450, 3580, 400), 0, 5.0),
    'Ramp_down_run': ((7550, 3700, 400), -90, 3.0), 'Ramp_up_run': ((7550, 2300, 0), 90, 3.0),
    'CW_L4D_to_L4E': ((4300, -1250, 400), 0, 4.5), 'CW_L4E_to_L4D': ((7900, -1250, 400), 180, 4.5),
}
# name: (x, y, floor z) -- under the lifted beams, the bay panels, the rack strip, the solid haunches, in the bays
JUMPS = {
    'PH_under_beam_7250': (7250, 4000, 400), 'PH_coffer_C2': (8075, 4000, 400), 'PH_rack_strip': (7000, 4380, 400),
    'Link_W_mid': (6300, 2700, 400), 'Link_W_end_haunch': (5880, 2100, 400),
    'TH_centre': (7000, 1400, 400), 'TH_beside_T1': (6300, 1150, 400), 'TH_T2_bay': (7725, 940, 400),
    'CW_bay_D': (6100, -1225, 400), 'CW_bay_E': (7550, -1225, 400), 'CW_boundary_beam': (6800, -1400, 400),
    'CW_shaft_beam': (7300, -2040, 400),
}
# beam targets: (eye x, y, z) -> (target x, y, z), the visible thing the beam must stop on
BEAMS = {
    'TH_T1_body': ((6300, 1500, 560), (6300, 700, 760)), 'TH_switchgear': ((7725, 1500, 560), (7725, 2000, 600)),
    'TH_T1_box': ((6100, 1200, 640), (5880, 780, 640)), 'TH_clerestory': ((7000, 1400, 560), (7000, 1000, 1600)),
    'TH_wall_cladding': ((7000, 1400, 560), (7000, 890, 700)), 'PH_beam_soffit': ((7250, 4000, 560), (7250, 4000, 1300)),
    'PH_rack_pipes': ((7000, 4000, 560), (7000, 4460, 1012)), 'PH_C2_exchanger': ((8075, 4000, 560), (8075, 4700, 700)),
    'PH_box0': ((6010, 4200, 760), (6010, 4800, 760)), 'PH_niche_S2_box': ((8000, 3800, 800), (8000, 3400, 800)),
    'Link_W_haunch': ((6300, 2700, 560), (5800, 2700, 1150)), 'Ramp_soffit': ((7550, 3000, 300), (7550, 3000, 1100)),
    'CW_bay_panel': ((6100, -1225, 560), (6100, -1225, 1600)), 'CW_boundary_beam': ((6500, -1400, 560), (6800, -1400, 1230)),
    'CW_shaft_cables': ((7300, -2600, 700), (6880, -3080, 700)),
}
DISCS = {      # start, velocity (cm/s): the disc must stop on or bounce off the surface, never pass it
    'at_TH_T1': ((6300, 1500, 600), (0, -2200, 0)), 'at_TH_wall': ((7000, 1400, 600), (0, -2200, 300)),
    'up_PH_beam': ((7250, 4000, 600), (0, 0, 2200)), 'at_PH_rack': ((7000, 4000, 900), (0, 2200, 200)),
    'at_PH_C2': ((8075, 4000, 600), (0, 2200, 0)), 'at_Link_haunch': ((6300, 2700, 800), (-2200, 0, 800)),
    'up_CW_bay_panel': ((6100, -1225, 600), (0, 0, 2200)), 'at_CW_boundary_beam': ((6300, -1400, 1000), (2200, 0, 400)),
    'at_CW_shaft_cables': ((7300, -2600, 700), (-1400, -1500, 0)),
}


def _start(pawn, ctrl, x, y, z, yaw):
    pawn.set_actor_location_and_rotation(ue.Vector(x, y, z + 98), ue.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
    ctrl.set_control_rotation(ue.Rotator(roll=0, pitch=0, yaw=yaw))
    pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()


async def runs(call_tool, only=None):
    out = {}
    for name, ((x, y, z), yaw, secs) in RUNS.items():
        if only and name not in only:
            continue
        w, pawn, ctrl = pie()
        _start(pawn, ctrl, x, y, z, yaw)
        await asyncio.sleep(0.4)
        speed = pawn.get_component_by_class(ue.CharacterMovementComponent).get_editor_property('max_walk_speed')
        await hold(call_tool, 'W', secs)
        await asyncio.sleep(0.2)
        p = pie()[1].get_actor_location()
        went = math.hypot(p.x - x, p.y - y)
        out[name] = dict(went=round(went), expected=round(speed * secs), share=round(went / max(speed * secs, 1), 2),
                         end=[round(p.x), round(p.y), round(p.z)])
    return out


async def jumps(call_tool, only=None):
    out = {}
    for name, (x, y, z) in JUMPS.items():
        if only and name not in only:
            continue
        w, pawn, ctrl = pie()
        _start(pawn, ctrl, x, y, z, 0)
        await asyncio.sleep(0.5)
        z0 = pawn.get_actor_location().z
        peak = z0
        task = asyncio.ensure_future(asyncio.sleep(0))
        for k in range(4):
            await hold(call_tool, 'SpaceBar', 0.08)
            for _ in range(12):                        # next press near the apex, as a player times it
                await asyncio.sleep(0.1)
                peak = max(peak, pie()[1].get_actor_location().z)
        for _ in range(30):
            await asyncio.sleep(0.1)
            peak = max(peak, pie()[1].get_actor_location().z)
        p = pie()[1].get_actor_location()
        mv = pie()[1].get_component_by_class(ue.CharacterMovementComponent)
        out[name] = dict(feet_peak_above_floor=round(peak - 98 - z), landed=not mv.is_falling(),
                         drift=round(math.hypot(p.x - x, p.y - y)), end_z=round(p.z - 98))
    return out


def clearance():
    w, pawn, ctrl = pie()
    cap = pawn.get_component_by_class(ue.CapsuleComponent)
    r, hh = cap.get_scaled_capsule_radius(), cap.get_scaled_capsule_half_height()
    out = {}
    for name, ((x, y, z), yaw, secs) in RUNS.items():
        d = ue.Vector(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)
        L = 300 * secs
        s = ue.Vector(x, y, z + hh + 3)
        e = ue.Vector(x + d.x * L, y + d.y * L, z + hh + 3)
        if name.startswith('Ramp'):
            e.z += 400 if 'up' in name else -400
        h = ue.SystemLibrary.capsule_trace_single_by_profile(w, s, e, r, hh, 'Pawn', False, [pawn],
                                                            ue.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        out[name] = dict(clear=not (t and t[0]), hit_at=round(t[3]) if t and t[0] else None,
                         hit=(t[9].get_actor_label() if t[9] else None) if t and t[0] else None, length=round(L))
    return out


def beams():
    w, pawn, ctrl = pie()
    out = {}
    for name, (eye, tgt) in BEAMS.items():
        s, e = ue.Vector(*eye), ue.Vector(*tgt)
        d = e - s
        L = d.length()
        far = s + d * (1.5 / 1.0)
        h = ue.SystemLibrary.line_trace_single(w, s, far, ue.TraceTypeQuery.TRACE_TYPE_QUERY3 if False else
                                               ue.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pawn], ue.DrawDebugTrace.NONE, True)
        hp = ue.SystemLibrary.line_trace_single_by_profile(w, s, far, 'BlockAll', True, [pawn], ue.DrawDebugTrace.NONE, True)
        tv, tp = (h.to_tuple() if h else None), None
        # the beam's own channel: Projectile (GameTraceChannel1), complex
        # Projectile is an object channel (not a trace type), so trace with the Projectile profile: same responses
        hb = ue.SystemLibrary.line_trace_single_by_profile(w, s, far, 'Projectile', True, [pawn], ue.DrawDebugTrace.NONE, True)
        tb = hb.to_tuple() if hb else None
        out[name] = dict(target_dist=round(L), visible_hit=round(tv[3]) if tv and tv[0] else None,
                         visible_actor=(tv[9].get_actor_label() if tv[9] else None) if tv and tv[0] else None,
                         beam_hit=round(tb[3]) if tb and tb[0] else None,
                         beam_actor=(tb[9].get_actor_label() if tb[9] else None) if tb and tb[0] else None)
    return out


async def discs(only=None):
    w, pawn, ctrl = pie()
    pawn.set_actor_location(ue.Vector(0, -6000, 3000), False, True)
    out = {}
    cls = getattr(ue, 'BRTeleportDisc', None)
    assert cls, 'BRTeleportDisc is not exposed to Python'
    for name, (start, vel) in DISCS.items():
        if only and name not in only:
            continue
        d = ue.EditorLevelLibrary.spawn_actor_from_class(cls, ue.Vector(*start)) if False else \
            ue.GameplayStatics.begin_deferred_actor_spawn_from_class(w, cls, ue.Transform(ue.Vector(*start)))
        d = ue.GameplayStatics.finish_spawning_actor(d, ue.Transform(ue.Vector(*start)))
        mv = d.get_component_by_class(ue.ProjectileMovementComponent)
        mv.set_updated_component(d.root_component)
        mv.set_editor_property('velocity', ue.Vector(*vel))
        mv.activate(True)
        path = [tuple(round(v) for v in start)]
        for i in range(15):
            await asyncio.sleep(0.1)
            if not d or not d.is_valid():
                break
            l = d.get_actor_location()
            path.append((round(l.x), round(l.y), round(l.z)))
        # did it pass through anything visible? trace each step of its path on Visibility
        through = []
        for a, b in zip(path, path[1:]):
            h = ue.SystemLibrary.line_trace_single(w, ue.Vector(*a), ue.Vector(*b), ue.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, [d, pawn], ue.DrawDebugTrace.NONE, True)
            t = h.to_tuple() if h else None
            if t and t[0] and t[3] > 20:
                through.append((t[9].get_actor_label() if t[9] else None, [round(v) for v in t[5].to_tuple()]))
        out[name] = dict(first=path[1] if len(path) > 1 else None, rest=path[-1], steps=len(path), passed_through=through)
        if d and d.is_valid():
            d.destroy_actor()
    return out


def discs_sweep():
    """Python cannot spawn a disc into the PIE world (no deferred spawn), so sweep the disc's own collision instead:
    a sphere r14 with the disc's collision profile along each throw line, against the visible (complex) surface."""
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world() or \
        ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    cdo = ue.get_default_object(ue.BRTeleportDisc)
    comp = cdo.get_component_by_class(ue.SphereComponent) or cdo.root_component
    prof = str(comp.get_collision_profile_name())
    r = comp.get_scaled_sphere_radius() if hasattr(comp, 'get_scaled_sphere_radius') else 14.0
    pawn = ue.GameplayStatics.get_player_pawn(w, 0)
    ign = [pawn] if pawn else []
    out = dict(_profile=prof, _radius=r)
    for name, (start, vel) in DISCS.items():
        s = ue.Vector(*start)
        v = ue.Vector(*vel)
        e = s + v * 0.6
        hs = ue.SystemLibrary.sphere_trace_single_by_profile(w, s, e, r, prof, False, ign, ue.DrawDebugTrace.NONE, True)
        hv = ue.SystemLibrary.line_trace_single(w, s, e, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                ue.DrawDebugTrace.NONE, True)
        ts, tv = (hs.to_tuple() if hs else None), (hv.to_tuple() if hv else None)
        ds = round(ts[3]) if ts and ts[0] else None
        dv = round(tv[3]) if tv and tv[0] else None
        out[name] = dict(disc_stops=ds, disc_actor=(ts[9].get_actor_label() if ts[9] else None) if ts and ts[0] else None,
                         visible_at=dv, visible_actor=(tv[9].get_actor_label() if tv[9] else None) if tv and tv[0] else None,
                         gap_before_visible=(dv - ds) if ds is not None and dv is not None else None)
    return out
