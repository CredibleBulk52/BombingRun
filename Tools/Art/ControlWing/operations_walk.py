"""PIE regression run. Call await runpy.run_path(path)['walk'](call_tool) in a test PIE session.
Moves the local pawn. Uses the baseline course without editing the original test's globals on disk.
"""
import runpy
from pathlib import Path


async def walk(call_tool):
    ns = runpy.run_path(str(Path(__file__).with_name('pie_walk.py')))
    fn = ns['walk']
    legs = ns['LEGS'] + [
        ('shaft_deep', (7000, -1300, 400), -90, 2.6, ('y', -2600)),
        ('stair_up', (7150, -1730, 400), 180, 2.4, ('x', -6000)),
        ('stair_down', (5680, -1730, 900), 0, 2.8, ('x', 7070)),
    ]
    fn.__globals__['LEGS'] = legs
    results = await fn(call_tool)
    for name, start, yaw, seconds, (axis, threshold) in legs:
        # Westbound x thresholds use a negative sign for direction. The shaft
        # is at negative world Y, so its coordinate must keep its sign.
        end = results[name]['end'][axis]
        if axis == 'y':
            ok = end <= threshold
        elif threshold < 0:
            ok = end <= abs(threshold)
        else:
            ok = end >= threshold
        results[name]['ok'] = ok
    return results
