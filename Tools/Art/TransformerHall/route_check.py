"""Route, clearance and jump-arc checks for the L4-A Transformer Hall (editor world, no PIE needed).

Sweeps the player capsule (radius 34, half-height 96) along the hall's walking routes, checks there is floor under
every step, and sweeps a quad-jump column upward at several points. Writes Saved/transformer_hall_routes.json.

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/route_check.py')
"""
import json

import unreal as ue

R, HH = 34.0, 96.0
FLOOR = 400.0
ZC = FLOOR + HH + 3  # capsule centre standing on the floor, lifted 3 cm so it does not touch the floor
QUAD_RISE = 1029.0   # four chained low-gravity jumps, feet rise (see Docs, section 3a)

world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()

# routes as polylines (x, y); all at the +4 m floor
ROUTES = {
    'gate01_to_core_wall': [(4900, 1400), (8450, 1400)],
    'gate01_to_west_link': [(4900, 1400), (6300, 1400), (6300, 2900)],
    'gate01_to_east_link': [(4900, 1400), (8400, 1400), (8400, 2900)],
    'south_side_walk': [(5400, 1000), (8500, 1000)],
    'north_side_walk': [(5400, 1800), (8500, 1800)],
    'west_link_to_east_link_through_hall': [(6300, 2900), (6300, 1500), (8400, 1500), (8400, 2900)],
    'past_core_aperture': [(8466, 1000), (8466, 1800), (8466, 2900)],   # 1 m in front of the east wall
    'south_wall_diagnostics': [(8200, 980), (8540, 980)],
}
JUMP_POINTS = {'narthex': (5500, 1400), 'ring': (6300, 1400), 'mid': (7000, 1400), 'east_bay': (8000, 1400),
               'beside_T1': (6200, 1000), 'beside_T2': (7700, 1000), 'beside_switchgear': (7700, 1800),
               'front_of_aperture': (8450, 1400)}


def hit_info(hits):
    out = []
    for h in hits or []:
        t = h.to_tuple()
        # FHitResult tuple: blocking, initial_overlap, time, distance, location, impact_point, normal, impact_normal,
        # phys_mat, hit_actor, hit_component, hit_bone_name, bone_name, hit_item, element_index, face_index,
        # trace_start, trace_end
        actor = t[9]
        out.append(dict(actor=actor.get_actor_label() if actor else None, loc=[round(v) for v in t[4].to_tuple()],
                        normal=[round(v, 2) for v in t[7].to_tuple()], start_penetrating=bool(t[1])))
    return out


def capsule_sweep(a, b, half=HH):
    h = ue.SystemLibrary.capsule_trace_single(world, ue.Vector(*a), ue.Vector(*b), R, half,
                                              ue.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                              ue.DrawDebugTrace.NONE, True)
    return hit_info([h] if h and h.to_tuple()[0] else [])


def floor_under(x, y):
    h = ue.SystemLibrary.line_trace_single(world, ue.Vector(x, y, FLOOR + 150), ue.Vector(x, y, FLOOR - 150),
                                           ue.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], ue.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    if not t or not t[0]:
        return None
    return round(t[4].z, 1)


def check_route(points):
    blocks, gaps, floors = [], [], set()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        blocks += capsule_sweep((x0, y0, ZC), (x1, y1, ZC))
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 50)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            z = floor_under(x, y)
            if z is None or abs(z - FLOOR) > 45:
                gaps.append(dict(at=[round(x), round(y)], floor=z))
            else:
                floors.add(z)
    return dict(clear=not blocks, blocked_by=blocks, floor_gaps=gaps[:10], floor_heights=sorted(floors))


def check_jump(x, y):
    top = ZC + QUAD_RISE
    hits = capsule_sweep((x, y, ZC), (x, y, top))
    if not hits:
        return dict(full_quad_fits=True, head_clear_to=round(top + HH - FLOOR))
    hz = hits[0]['loc'][2]
    return dict(full_quad_fits=False, capsule_stops_at_feet=round(hz - HH - FLOOR), by=hits[0]['actor'])


res = dict(routes={k: check_route(v) for k, v in ROUTES.items()},
           jumps={k: check_jump(*v) for k, v in JUMP_POINTS.items()})
with open('C:/Dev/BombingRun/Saved/transformer_hall_routes.json', 'w') as f:
    json.dump(res, f, indent=1)
