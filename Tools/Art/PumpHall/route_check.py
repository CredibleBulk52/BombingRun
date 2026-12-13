"""Route, clearance and jump checks for the L4-B links and L4-C pump hall (editor world, no PIE needed).

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/PumpHall/route_check.py')
Writes Saved/pump_hall_routes.json. Uses the transformer hall's capsule and quad-jump numbers.
"""
import json
import runpy
from pathlib import Path

RC = runpy.run_path(str(Path(__file__).parent.parent / 'TransformerHall' / 'route_check.py'))
check_route, check_jump = RC['check_route'], RC['check_jump']

ROUTES = {
    'D3_to_east_end': [(5350, 4000), (10250, 4000)],
    'north_side_walk': [(5900, 4420), (10200, 4420)],          # 80 cm off the north wall, past every recess guard
    'south_side_walk': [(5400, 3580), (10200, 3580)],
    'pump_hall_to_side_entry': [(8700, 4000), (9050, 4000), (9050, 3350)],
    'west_link_full': [(6300, 1950), (6300, 4000)],
    'west_link_by_walls': [(5850, 1950), (5850, 3480), (6750, 3480), (6750, 1950)],
    'east_link_full': [(8400, 1950), (8400, 4000)],
    'east_link_by_walls': [(8240, 1950), (8240, 3480), (8560, 3480), (8560, 1950)],
    'stair_top_into_hall': [(7550, 3520), (7550, 4000)],
    'south_jamb_skim': [(5400, 3570), (10200, 3570)],             # 2 cm past the portal jamb shoes
    'niche_S1_front': [(6935, 3540), (7165, 3540)],               # 6 cm off the niche guards, between portal jambs
    'niche_S3_front': [(9300, 3540), (10200, 3540)],
}
JUMP_POINTS = {'C1_mid': (6500, 4000), 'C2_mid': (8050, 4000), 'C3_mid': (9600, 4000), 'under_beam_5760': (5760, 4000), 'under_beam_7250': (7250, 4000), 'under_beam_8870': (8870, 4000),
               'under_rack_north': (8000, 4420), 'east_link_end': (8400, 2100),
               'D3_vestibule': (5500, 4000), 'west_link_soffit': (6300, 2750), 'west_link_end': (6300, 2100),
               'east_link_soffit': (8400, 2750), 'side_entry_front': (9050, 3700)}



def ramp_z(y):
    return 0.4 * min(max(y - 2500.0, 0.0), 1000.0)


def check_ramp(x, ya=3480.0, yb=2520.0, step=40.0):
    """Sweep the player capsule down the ramp in short steps that follow the slope (2 cm above the surface)."""
    HH = RC['HH']
    blocks, y = [], ya
    while y > yb:
        y1 = max(y - step, yb)
        blocks += RC['capsule_sweep']((x, y, ramp_z(y) + HH + 4), (x, y1, ramp_z(y1) + HH + 4))
        y = y1
    return dict(clear=not blocks, blocked_by=blocks[:5])


def ramp_jump(x, y):
    HH, rise = RC['HH'], RC['QUAD_RISE']
    zc = ramp_z(y) + HH + 4
    hits = RC['capsule_sweep']((x, y, zc), (x, y, zc + rise))
    if not hits:
        return dict(full_quad_fits=True)
    return dict(capsule_stops_at_feet=round(hits[0]['loc'][2] - HH - ramp_z(y)), by=hits[0]['actor'])


res = dict(routes={k: check_route(v) for k, v in ROUTES.items()},
           jumps={k: check_jump(*v) for k, v in JUMP_POINTS.items()},
           ramp={'centre': check_ramp(7550), 'west_edge': check_ramp(7340), 'east_edge': check_ramp(7760)},
           ramp_jumps={k: ramp_jump(7550, y) for k, y in (('foot_2560', 2560), ('mid_3000', 3000), ('top_3440', 3440))})
with open('C:/Dev/BombingRun/Saved/pump_hall_routes.json', 'w') as f:
    json.dump(res, f, indent=1)
