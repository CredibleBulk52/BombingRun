"""Screenshots of the QA fixes (2026-12-13), via the TH shot helper. From execute_python:

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/qa_shots.py')
    await ns['run'](call_tool)
Images: Docs/Induction/Collision/qa/<name>.png (game view, no UI, eye height 1.7 m unless noted).
"""
import runpy

SH = runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/shots.py')
SH['capture'].__globals__['OUT'] = 'C:/Dev/BombingRun/Docs/Induction/Collision'
SH['capture'].__globals__['SHOTS'] = {
    'Q1': ('Q1_TH_T1_jamb_box_upright', (6050, 1100, 570), (10, -121)),
    'Q2': ('Q2_TH_T2_jack_on_plinth', (7850, 1050, 570), (-14, -68)),
    'Q3': ('Q3_PH_C1_wall_box_seated', (6010, 4250, 620), (14, 90)),
    'Q4': ('Q4_PH_deck_overlays_lifted', (6800, 4000, 570), (-35, 60)),
    'Q5': ('Q5_TH_clerestory_south', (7000, 1500, 570), (40, -90)),
    'W1': ('W1_TH_hall_light_after', (8450, 1450, 570), (0, 180)),
    'W2': ('W2_PH_hall_light_after', (5600, 4000, 570), (0, 0)),
    'W3': ('W3_Gate01_no_floating_lamp', (4950, 1400, 570), (10, 0)),
    'W4': ('W4_CW_light_after', (5000, -1500, 570), (0, 0)),
}


async def run(call_tool, names=None):
    return await SH['capture'](call_tool, 'qa', names)
