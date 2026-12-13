# Z5 lower access to the core

BlueFidelity uses the layout in `Induction_Studies/Lvl_BRInduction_CoreAccess`. The recovery map is `Induction_Milestones/Lvl_BRInduction_Milestone_PreCoreAccess`.

The west flight starts with a flush 4 × 4 m turn off the hallway. The next 8 m descend 2 m at 1:4, matching the east flight. A single convex hull covers the landing and slope. The direct drop, lower turn, east flight, 3 × 3 m opening and gallery retain their original collision. Signs point to CORE. The gallery and core use local metal finishes in place of the blinking amber strips.

## Rebuild CoreAccess

Start with Z5 and wayfinding in place. Stop PIE and run one stage per call in the study, then in BlueFidelity. Each stage saves the current map. Flight includes Drain, Lift and Header so the walking surface and collision change together. Reapply Finish after rebuilding any affected core or gallery assembly.

```python
import runpy
a = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Sump/access.py')
a['apply']('Flight')  # Then Race, then Finish
```

Only bake missing meshes in the CoreAccess study with `a['bake'](name)` for Flight, Drain, Lift, Header or Race before applying. These assets are shared with BlueFidelity. Reopen the saved map and run `runpy.run_path('C:/Dev/BombingRun/Tools/Art/Sump/verify.py')` to check the hall seam, slopes, capsule clearance, opening, light radii and strip removal.

## CoreAccess play checks

- Single-player PIE in the study covered walking down from the hallway, running back up, jumps on the landing and inclines, beam impacts, ball rebounds and disc throws.
- Two-player local listen-server PIE in BlueFidelity covered carrying the ball from the hall through both turns to the gallery, the shortcut drop and a throw down the west incline. Host and client agreed on the replicated positions.
- Independent remote play, latency and contested carries still need testing.

## Original Sump study

The earlier study is `Induction_Studies/Lvl_BRInduction_Sump`. Its pre-pass snapshot is `Induction_Milestones/Lvl_BRInduction_Milestone_PreSump`. The following notes describe that layout only.

The amber route leads down the east ramp to the bore. The west climb still ends at the lift pump. The actual slot is 3 × 3 m between Blocks 38, 42, 53 and 18. The cyan route light and trigger are original. No ramps, floor blocks or gallery decks were replaced. The original stair light is disabled in favour of shadowed fixtures.

### Original Sump rebuild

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

### Original Sump play checks

- Single player in the study covered the spine drop with the ball, both ramps in both directions, walking the descent and outlet, a full south gallery run, jumping on each incline and inside the opening, beam impacts, ball rebounds and live teleport discs through the slot and against the pump.
- Two-player listen-server PIE in BlueFidelity confirmed the host's carry from the spine to GC-A on both worlds, a replicated ball rebound through the mouth and matching sphere contacts at the lift pump, chute, gallery and header.
- Still to test with people are independent client traversal under latency, contested pickups, passing in the choke and whether first-time runners read the split early enough.

## The Fault trial

Open `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Fault`. This is a duplicate of BlueFidelity taken after the wayfinding pass. The trial has private meshes in `Induction/Sump/Fault` and uses the 2K Icelandic lava scan. The original treads, drop, cyan marker, slot, lower gallery and wayfinding kit remain in place. Each replacement uses its rendered triangles for static collision.

Run in the trial with PIE stopped, one group per call. The builder refuses to write trial assets in BlueFidelity. To compare, use `f['apply'](name, restore=True)` and then `f['apply'](name)` to put the trial back. Applying saves the current study.

```python
import runpy
f=runpy.run_path('C:/Dev/BombingRun/Tools/Art/Sump/fault.py')
name='Race'  # Header, Lift, Race
# f['bake'](name, update=True)  # Only after geometry changes
f['apply'](name)
# After all three are applied and the level is reloaded
f['verify']()
```

- The saved study passed the original regression checks, two additional edge sweeps, localized impact checks, and a restore/reapply cycle. Player-height views covered the split, descent, turn, reverse approach and wellhead.
- Standalone PIE covered running both inclines in each direction, walking the rock side, jumping by the rock and pipe, on the west climb and inside the slot, and carrying the ball from the spine to the floor ring. Live beams hit the rock, sign backing, coil and header. The match ball rebounded off the rock, coil, pipe and end wall. Discs bounced off the rock and coil and passed through the slot.
- Two-player local listen-server PIE confirmed the host's carry on both worlds. A return throw through the slot rebounded on both, with matching final ball positions. Remote client control, latency, contested play and first-time route recognition remain untested.
