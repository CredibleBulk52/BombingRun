# Thermal basin finish

BlueFidelity and the BasinFX study use the same six assets under /Game/BombingRun/Induction/BasinFX. The pre-pass map is Induction_Milestones/Lvl_BRInduction_Milestone_PreBasinFX.

The steel and oxide graphs retain the original surface inputs. A world-space heat field masks the cross ties and slats on LC_heat and Kiln_Basin. The Feed_ and Melt slots stay untouched. Kiln_Vents carries the former cinders plus a depth-tested volume. The front face integrates eight samples down each view ray, stopping at opaque surfaces. The sample positions follow the world, with no temporal jitter. The engine refraction pass uses the integrated offset. The air fades at the lip and close to the camera. It is designed for views from outside the pit.

## Replay

With PIE stopped, run one stage at a time from Unreal Python in the study, then in BlueFidelity after Conduits. Each placement saves the current level.

```python
import runpy
b = runpy.run_path('C:/Dev/BombingRun/Tools/Art/BasinFX/build.py')
b['grate']()
# Next call
b['vapour']()
# Reopen and check
b['verify']()
```

Pass restore=True to both placement functions for the pre-pass appearance. Restore the finishes before replacing either Conduits mesh. Reapply them once the physical rebuild is complete.

Only for missing assets, use the BasinFX study. Call steel(), steel(True), instances(), air() and volume() separately, in order. The two steel calls and air() accept update=True to refresh shared shader code. Parameter Heat controls steel response. Vapor and Shimmer control the atmospheric contribution. Refraction depends on renderer scalability. No game code, global lighting, collision profiles or hazard volumes are changed.

## Verification

- Inspected both galleries, the receiver, roof and drop, plus running and jumping views. Two-player local PIE covered a carrier on the receiver seen from both gallery levels. Remote network play remains untested.
- BlueFidelity passed the Conduits regression after reload, with 90 clear paths and six preserved contacts. Six loose-ball drops returned home and two live discs disappeared.
- Matched 3494 × 1422 PIE samples used 240 frames per view and skipped the first five for timing. Median frame time stayed near 8.33 ms. GPU p95 rose from 8.72 to 8.98 ms at the lower gallery and 8.86 to 9.34 ms at the upper gallery. These are short editor measurements. No packaged or lower-spec target was profiled.
- The SM5 compiler used its intermediate HLSL fallback after an initial FXC diagnostic. The materials rendered in the editor and PIE. A separate packaged SM5 run remains unverified.

## Heat glow reduced (2026-12-13)

The heat field glowed on the grate slats and cross ties themselves. Each slat showed one patch of a smooth noise field, so up close and at a distance the glow read as blocky pixels. The Heat parameter is now 0.06 on `MI_Basin_Black`, 0.05 on `MI_Basin_Bright`, and 0.05 as the default on `M_Basin_Oxide` (the oxide cross ties carried most of the remaining blocks at 0.3). The Red copies (`*_Red` in `RedTeam/`) use the same values. The grates now read as dark steel over the glowing melt below. Set the old values (0.88, 0.72, 1.0) to go back.
