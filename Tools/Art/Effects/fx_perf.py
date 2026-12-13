"""Rough frame-time cost of the base effects in a running PIE session: average frame time with the
effects on, then with them switched off, same camera.

    ns = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Effects/fx_perf.py')
    await ns['compare'](call_tool, 'StackSmoke', (0, 0, 2600), (6, 0))
Editor PIE timing includes editor overhead, so treat the difference as the useful number, not the totals.
"""
import asyncio
import runpy

import unreal as ue

FX = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Effects/fx_pie.py')


async def frame_ms(seconds=4.0):
    dts = []
    h = ue.register_slate_post_tick_callback(lambda dt: dts.append(dt))
    try:
        await asyncio.sleep(seconds)
    finally:
        ue.unregister_slate_post_tick_callback(h)
    dts = sorted(dts)[len(dts) // 10:]   # drop the fastest tenth (UI-only ticks)
    return round(1000.0 * sum(dts) / max(1, len(dts)), 2), len(dts)


def _set(world, match, on):
    n = 0
    for a in ue.GameplayStatics.get_all_actors_of_class(world, ue.NiagaraActor):
        if match in a.get_actor_label():
            c = a.niagara_component
            c.set_visibility(on)
            if on:
                c.activate(True)
            else:
                c.deactivate()
            n += 1
    return n


async def compare(call_tool, match, xyz, py, warm=12.0):
    await FX['view'](*xyz, *py)
    w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
    n = _set(w, match, True)
    await asyncio.sleep(warm)
    await FX['view'](*xyz, *py)
    on = await frame_ms()
    _set(w, match, False)
    await asyncio.sleep(2.0)
    await FX['view'](*xyz, *py)
    off = await frame_ms()
    _set(w, match, True)
    return dict(effects=n, on_ms=on, off_ms=off, cost_ms=round(on[0] - off[0], 2))
