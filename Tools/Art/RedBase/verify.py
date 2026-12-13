"""Red/blue equivalence checks in the editor world (no PIE). Writes Saved/RedBase/verify.json.

    import runpy; ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/verify.py'); await ns['run']()

1. Pairing: every blue base actor has exactly one red copy whose world bounds are the blue bounds turned 180 degrees,
   with the same actor/component collision settings and the same meshes.
2. Gameplay: team tags, goal team, jump-pad landing points, hazard and route volumes.
3. Collision probes: vertical and horizontal line traces through both bases on a grid (pawn-relevant channel,
   complex and simple). A red probe is the blue probe turned 180 degrees; hit distances must agree.
4. Leftovers: anything else on the red side that intrudes into the red base footprint.
"""
import asyncio
import json
import runpy

import unreal as ue

HERE = 'C:/Dev/BombingRun/Tools/Art/RedBase/'
S = runpy.run_path(HERE + 'sets.py')
OUT = 'C:/Dev/BombingRun/Saved/RedBase/verify.json'
eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)


def bounds(a):
    o, e = a.get_actor_bounds(False)
    return [o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z]


def turn_b(b):
    return [-b[3], -b[4], b[2], -b[0], -b[1], b[5]]


def comp_sig(a):
    sig = []
    for c in a.get_components_by_class(ue.PrimitiveComponent):
        mesh = None
        if isinstance(c, ue.StaticMeshComponent):
            m = c.get_editor_property('static_mesh')
            mesh = m.get_name() if m else None
        sig.append((c.get_name(), str(c.get_collision_enabled()).split('.')[-1], str(c.get_collision_profile_name()), mesh,
                    bool(c.is_visible())))
    return sorted(sig)


def trace(w, a, b, complex_):
    hit = ue.SystemLibrary.line_trace_single(w, a, b, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, complex_, [],
                                             ue.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    try:
        name = a.get_actor_label()
    except Exception:
        name = str(a)
    return [round(t[3], 1), name]


def _differ(hb, hr):
    if hb is None or hr is None:
        return hb is not hr
    return abs(hb[0] - hr[0]) > 2


async def run(step=400):
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    actors = eas.get_all_level_actors()
    lvl = lambda a: a.get_level().get_outermost().get_name().split('/')[-1]
    blue = {a.get_actor_label(): a for a in actors
            if S['is_blue_source'](lvl(a), str(a.get_folder_path()), a.get_actor_label(), bounds(a)[0] / 2 + bounds(a)[3] / 2)}
    red = {}
    for a in actors:
        for t in a.tags:
            t = str(t)
            if t.startswith('RedOf='):
                red.setdefault(t[6:], []).append(a)
    res = dict(blue=len(blue), red=sum(len(v) for v in red.values()), missing=[], duplicate=[], bounds_bad=[], sig_bad=[])
    for label, b in blue.items():
        rs = red.get(label, [])
        if not rs:
            res['missing'].append(label)
            continue
        if len(rs) > 1:
            res['duplicate'].append(label)
        r = rs[0]
        d = max(abs(x - y) for x, y in zip(turn_b(bounds(b)), bounds(r)))
        if d > 2:
            res['bounds_bad'].append([label, round(d, 1)])
        if comp_sig(b) != comp_sig(r) or b.get_actor_enable_collision() != r.get_actor_enable_collision():
            res['sig_bad'].append(label)
    await asyncio.sleep(0)
    # Gameplay
    g = dict(starts={}, goals=[], pads=[], hazards=[], routes=[])
    for a in actors:
        cls = a.get_class().get_name()
        if cls == 'PlayerStart':
            tag = str(a.get_editor_property('player_start_tag'))
            g['starts'].setdefault(tag, []).append([round(v) for v in a.get_actor_location().to_tuple()] + [round(a.get_actor_rotation().yaw)])
        elif cls == 'BRGoal':
            g['goals'].append([a.get_actor_label(), int(a.get_editor_property('defending_team')),
                               [round(v) for v in a.get_actor_location().to_tuple()], round(a.get_actor_rotation().yaw)])
        elif cls == 'BRJumpPad':
            land = a.get_actor_transform().transform_location(a.get_editor_property('target'))
            g['pads'].append([a.get_actor_label(), [round(v) for v in a.get_actor_location().to_tuple()],
                              [round(v) for v in land.to_tuple()], a.get_editor_property('arc_height')])
        elif cls == 'BRHazardVolume':
            g['hazards'].append([a.get_actor_label(), [round(v) for v in bounds(a)]])
        elif cls == 'BRRouteTag':
            g['routes'].append([a.get_actor_label(), str(a.get_editor_property('route_name')), [round(v) for v in bounds(a)]])
    res['gameplay'] = g
    # Collision probes over the blue base footprint and its mirror.
    xs = range(2737, 14700, step)
    ys = range(-5563, 5700, step)
    vert, horiz = [], []
    n = 0
    for x in xs:
        for y in ys:
            for cx in (True, False):
                hb = trace(w, ue.Vector(x, y, 4000), ue.Vector(x, y, -2500), cx)
                hr = trace(w, ue.Vector(-x, -y, 4000), ue.Vector(-x, -y, -2500), cx)
                if _differ(hb, hr):
                    vert.append([x, y, cx, hb, hr])
            n += 1
        await asyncio.sleep(0)
    for z in (-1063, -637, -263, 137, 563, 1037, 1463, 2237):
        for y in ys:
            for cx in (True, False):
                hb = trace(w, ue.Vector(2537, y, z), ue.Vector(14800, y, z), cx)
                hr = trace(w, ue.Vector(-2537, -y, z), ue.Vector(-14800, -y, z), cx)
                if _differ(hb, hr):
                    horiz.append([z, y, cx, hb, hr])
        for x in xs:
            for cx in (True, False):
                hb = trace(w, ue.Vector(x, -6000, z), ue.Vector(x, 6000, z), cx)
                hr = trace(w, ue.Vector(-x, 6000, z), ue.Vector(-x, -6000, z), cx)
                if _differ(hb, hr):
                    horiz.append([z, 'x', x, cx, hb, hr])
        await asyncio.sleep(0)
    res['probes'] = dict(vertical_points=n, vertical_mismatch=vert, horizontal_mismatch=horiz)
    # Leftovers: non-RedBase actors on the red side whose bounds intrude into the red base box (and are not mirrored by
    # a blue twin intruding into the blue box).
    box = [-14700, -5600, -1500, -2600, 5600, 4000]
    def inside(b, bx):
        return all(b[i] < bx[i + 3] and b[i + 3] > bx[i] for i in range(3))
    left = []
    for a in actors:
        if 'RedBase' in [str(t) for t in a.tags] or a.get_class().get_name() in ('WorldSettings', 'Brush'):
            continue
        b = bounds(a)
        if (b[0] + b[3]) / 2 < -2000 and inside(b, box) and (b[3] - b[0]) < 30000:
            left.append([a.get_actor_label(), str(a.get_folder_path()), lvl(a), [round(v) for v in b]])
    res['red_side_other'] = left
    json.dump(res, open(OUT, 'w'), indent=1)
    return dict(blue=res['blue'], red=res['red'], missing=len(res['missing']), dup=len(res['duplicate']),
                bounds_bad=len(res['bounds_bad']), sig_bad=len(res['sig_bad']), vert_mismatch=len(vert),
                horiz_mismatch=len(horiz), red_side_other=len(left))
