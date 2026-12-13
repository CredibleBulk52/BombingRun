"""Throw sweep: how easily can a ball thrown from midfield reach the Blue roof by banking off a roof stack?

Runs in the editor (unreal-mcp execute_python). Uses the game's real throw numbers
(BRBall ThrowSpeed 2200, ThrowUpBoost 250, radius 28) and the LowGravity mutator (0.35).
Sweeps launch spots around the ball spawn and a fan of aim directions, steps the flight with
sphere traces, and records what the ball hits first. A "bank" is a first hit on a stack's side,
above the roof deck, inside the roof footprint: the ball then drops onto the roof.

run(stacks) -> dict of counts. `stacks` maps a collider label to its roof position for this run
(the collider is moved temporarily and put back).
"""
import math
import unreal as ue

SPEED, BOOST, R, G = 2200.0, 250.0, 28.0, -980.0 * 0.35
ROOF_Z, ROOF_X0 = 2000.0, 5300.0
STACKS = ('Blue_Stack_A', 'Blue_Stack_B', 'Blue_Stack_C', 'Blue_Stack_D', 'Blue_Stack_E')


def _actors():
    sub = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    return {a.get_actor_label(): a for a in sub.get_all_level_actors()}


def _hit(w, a, b):
    h = ue.SystemLibrary.sphere_trace_single(w, a, b, R, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                             ue.DrawDebugTrace.NONE, True)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    act = t[9]
    try:
        name = act.get_actor_label()
    except Exception:
        name = str(act)
    return name, t[4], t[7]


def throw(w, o, yaw, pitch, dt=0.06, tmax=9.0):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    v = ue.Vector(SPEED * cp * cy, SPEED * cp * sy, SPEED * sp + BOOST)
    p = ue.Vector(o.x, o.y, o.z)
    t = 0.0
    while t < tmax:
        n = ue.Vector(p.x + v.x * dt, p.y + v.y * dt, p.z + v.z * dt + 0.5 * G * dt * dt)
        h = _hit(w, p, n)
        if h:
            return h
        p = n
        v = ue.Vector(v.x, v.y, v.z + G * dt)
        t += dt
        if p.z < -1500 or abs(p.x) > 16000:
            return None
    return None


def sweep(w, origins=None, yaws=range(-40, 41, 4), pitches=range(4, 64, 4), side='B'):
    """side 'R': every origin, aim and roof test turned 180 degrees, so the red roof gets the identical sweep."""
    s = 1 if side == 'B' else -1
    origins = origins or [ue.Vector(s * x, s * y, z) for x in (-1500, 0, 1500, 3000) for y in (-1500, 0, 1500)
                          for z in (250, 1000)]
    res = {'throws': 0, 'bank': {}, 'roof_direct': 0}
    for o in origins:
        for yw in yaws:
            for pt in pitches:
                res['throws'] += 1
                h = throw(w, o, yw if s > 0 else yw + 180, pt)
                if not h:
                    continue
                name, loc, nrm = h
                on_roof_xy = s * loc.x > ROOF_X0 and abs(loc.y) < 5500
                key = name.replace('Red_', 'Blue_') if name.startswith('Red_Stack') else name.replace('Red_', '')
                if (key in STACKS or key.startswith('Roof_Cov')) and loc.z > ROOF_Z + 40 and abs(nrm.z) < 0.6 and on_roof_xy:
                    res['bank'][key] = res['bank'].get(key, 0) + 1
                elif on_roof_xy and abs(loc.z - ROOF_Z) < 60 and nrm.z > 0.7:
                    res['roof_direct'] += 1
    return res


def run(moves=None, **kw):
    """moves: {label: (x, y)} temporary positions for stack colliders; restored afterwards."""
    w = ue.EditorLevelLibrary.get_editor_world()
    A = _actors()
    saved = {}
    try:
        for lab, (x, y) in (moves or {}).items():
            a = A[lab]
            saved[lab] = a.get_actor_location()
            a.set_actor_location(ue.Vector(x, y, saved[lab].z), False, False)
        return sweep(w, **kw)
    finally:
        for lab, loc in saved.items():
            A[lab].set_actor_location(loc, False, False)
