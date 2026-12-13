# Z5 Sump

BlueFidelity contains the finished pass. The paired study is `Induction_Studies/Lvl_BRInduction_Sump`. The pre-pass snapshot is `Induction_Milestones/Lvl_BRInduction_Milestone_PreSump`.

The amber route leads down the east ramp to the bore. The west climb still ends at the lift pump. The actual slot is 3 × 3 m between Blocks 38, 42, 53 and 18. The cyan route light and trigger are original. No ramps, floor blocks or gallery decks were replaced. The original stair light is disabled in favour of shadowed fixtures.

## Rebuild

In Unreal Python, use the Sump study first and run one stage at a time. The private meshes are shared with the working level. For experimental rebakes, first choose a separate asset folder and study path in a copy of the builder. Do not rebake shared assets to test a variant.

```python
import runpy, unreal as u
g=runpy.run_path('C:/Dev/BombingRun/Tools/Art/Sump/build.py')
name='Drain'  # Drain, Lift, Header, Race, Outlet, Rim
# g['bake'](name)  # Only for missing assets, in the study
g['apply'](name)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
```

Reopen the completed level and run `runpy.run_path('C:/Dev/BombingRun/Tools/Art/Sump/verify.py')`. This checks the original slopes, aperture, 21 player paths and 10 light radii. The inlaid treads and drainage finish use the underlying smooth collision. Wall relief, machinery and pipework use their own fitted triangles.

## Play checks

- Single player in the study covered the spine drop with the ball, both ramps in both directions, walking the descent and outlet, a full south gallery run, jumping on each incline and inside the opening, beam impacts, ball rebounds and live teleport discs through the slot and against the pump.
- Two-player listen-server PIE in BlueFidelity confirmed the host's carry from the spine to GC-A on both worlds, a replicated ball rebound through the mouth and matching sphere contacts at the lift pump, chute, gallery and header.
- Still to test with people are independent client traversal under latency, contested pickups, passing in the choke and whether first-time runners read the split early enough.
