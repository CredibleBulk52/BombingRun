"""Route, clearance and jump checks for the Z3 control wing (editor world, no PIE needed).

    import runpy; runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/route_check.py')
Writes Saved/control_wing_routes.json. Uses the transformer hall's capsule sweep and quad-jump numbers.
"""
import json
import runpy
from pathlib import Path

RC = runpy.run_path(str(Path(__file__).parent.parent / 'TransformerHall' / 'route_check.py'))
check_route, check_jump = RC['check_route'], RC['check_jump']

ROUTES = {
    'switchback_ramp_top_to_D4': [(4750, -1900), (3990, -1900), (3990, -1200), (5150, -1200)],
    'D4_through_L4D_to_L4E': [(5150, -1200), (5350, -1200), (6800, -1250), (8100, -1250)],
    'L4E_to_jog_to_portal': [(8100, -1250), (8100, -2000), (8690, -2000)],
    'B_corner_cut_pad_to_portal': [(7300, -2000), (7850, -2200), (8690, -2200)],
    'north_wall_skim_6cm_off_guards': [(5450, -940), (8250, -940)],
    'server_glass_skim_6cm': [(5350, -1556), (6000, -1556)],
    'east_wall_skim_6cm_off_R3_guard': [(8260, -1480), (8260, -920)],
    'jog_south_wall_skim': [(7850, -2460), (8690, -2460)],
    'jog_north_wall_skim': [(8340, -1540), (8690, -1540)],
    'pad_approach_from_L4E': [(7300, -1500), (7300, -2550)],
    'shaft_west_wall_skim': [(6840, -2150), (6840, -3060)],
}
JUMP_POINTS = {'bayD_mid': (6100, -1225), 'bayE_mid': (7550, -1225), 'L4D_outside_bay': (6100, -1560),
               'boundary_6800': (6800, -1250), 'L4E_south_edge': (7300, -1800), 'B_stub_site': (7850, -2200),
               'R2_front': (7550, -950), 'jog': (8300, -2000), 'server_front': (5700, -1550), 'D4_L4D_side': (5350, -1200)}

res = dict(routes={k: check_route(v) for k, v in ROUTES.items()},
           jumps={k: check_jump(*v) for k, v in JUMP_POINTS.items()})
with open('C:/Dev/BombingRun/Saved/control_wing_routes.json', 'w') as f:
    json.dump(res, f, indent=1)
