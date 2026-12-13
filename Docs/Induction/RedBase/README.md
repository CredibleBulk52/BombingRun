# Red Base (Induction / Transfer Court), 2026-12-13

The Red base is now a full copy of the completed Blue base, turned 180 degrees about the arena centre, with its own
crimson team identity. The old, 20 m shorter red base was removed.

- Main map: `/Game/BombingRun/Maps/Lvl_BRInduction_TransferCourt` (moved here from `Maps/Induction_Studies` on 2026-12-13; streams `Induction_Studies/Lvl_BRInduction_VolcanicDusk_Art`)
- Recovery point taken before any change: `/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreRedBase`
- Scripts: `Tools/Art/RedBase/` (see "Rebuilding" below)
- Pictures: `after/` (overheads, `C1_R_core_closeup`, and `pairs/` with Blue on the left and the same view of Red on the right), `before/` (overheads before the change)

## Symmetry

The arena is point-symmetric: Blue sits at +X, Red at -X, gates at +/-52.6 m. Every Blue actor was duplicated and placed
with its transform composed with a 180 degree yaw about the world Z axis through (0, 0): (x, y, z) -> (-x, -y, z),
yaw + 180. This keeps handedness, so nothing needs negative scale, collision stays valid, and a route that bears left
in Blue bears left in Red. A mirror (negative scale) would have flipped the left/right layout relative to each team's
spawn and broken one-sided meshes and collision.

Red copies are labelled `Red_<blue label>` (Blue_ prefix becomes Red_), live under the `RedBase/...` outliner folders,
and carry the tags `RedBase` and `RedOf=<blue label>`. No red actor references a blue one (no attachments or actor
references exist in the copied set; doors, hatches and jump pads are self-contained).

## Equivalent gameplay dimensions (checked)

| Check | Result |
|---|---|
| Actor pairing | 1,265 Blue source actors, every one has a red twin with matching bounds (differences only in text width BLUE/RED and Niagara dynamic bounds) |
| Collision height map | 3,420 vertical traces over the whole base footprint (2 m grid, offset off block edges): 0 differences |
| Collision walls | horizontal traces at 8 heights: equal except below the floor slab (traces start inside the hidden pavement collider; not reachable by players) |
| Goals | Blue (13200, 0, 800) yaw 90, team 1; Red (-13200, 0, 800) yaw -90, team 0 |
| Spawns | 8 each, positions and facing mirror exactly, floor at +4.01 m, capsule fits at every start |
| Jump pads | Yard-to-roof and shaft-to-roof pads mirror exactly (targets rotate with the actor) |
| Gate front | the blue-only Court_ApronTall (apron wall with collision) and the missing 7 m strip of the pavement collider were added for Red (`seam()`) |

## Play-in-Editor tests (both bases, same tests turned 180 degrees)

Run with `Tools/Art/RedBase/pie_mirror.py`, which reuses the blue collision-pass tests (`Tools/Art/Collision`).
Results in `Saved/RedBase/pie_*_{B,R}.json`.

- Runs (16 full-speed runs through the halls, links, ramp and control wing): Blue and Red agree within 30 cm; no snags.
- Bays and doors (22 walk-in/walk-out tests incl. the D4 door, the service hatch and the ramp): nobody trapped on either side; differences are input-timing only (under 0.3 s of running).
- Quad jumps under beams and equipment (12): same peaks within 35 cm, all landed.
- Ball drops and throws at machinery, bays and haunches (21): same rest points; three chaotic roll-offs differ run to run on both sides alike (repeated twice to confirm).
- Jump pads: same peak height (27.4 m and 19.4 m above the pad) and same landing on both sides.
- Spawns: identical.
- Scoring: carrying the ball into the Blue goal as a Red player scored (+7 to Red); carrying it into the Red goal did not (own goal). The two goals are independent actors with their own team.

Not verified: multiplayer (two clients, one per team), the disc-throw test (the old test script fails on this engine build:
`GameplayStatics.begin_deferred_actor_spawn_from_class` missing), and a Blue player scoring in the Red goal (the PIE player is always Red).

## Red visual identity

A crimson set in `/Game/BombingRun/Induction/RedTeam` (Blue assets untouched):

- Team accents: `MI_S2_Crimson`, `MI_Crimson`, `MI_emissive_Crimson`, crimson pilot/ice/lamp instances, red banner cloth and seams. Deep crimson base (0.34, 0.02, 0.05) with a brighter emissive (1.0, 0.045, 0.13) so it reads as wine-red metal and light, not the orange of the lava.
- Goal field and arcs: `M_Z1_Field_Red`, `M_Z1_Arc_Red` (crimson core, pale pink seed, no orange).
- Team lights (blue hue, saturated): turned to hue 348 with the same brightness; four pale team glows too. The core light and functional lights keep their colour.
- Signage: INDUCTION / RED, R1, R / 01, C - 0 1, CATCHER / 0 1, TRANSFORMER HALL R, R-01 SWITCHROOM, CONTAINMENT 01, and the base-number tags on coolant and core equipment (HX 01, R 01, RETURN 01, N 01).
- Launch shaft and pad: crimson ring, chevrons and sweep lights (`M_Z3_Launch_Red`, `M_Z3_Sweep_Red`).
- Control room displays: `M_CW_CoreDisplay_Red` and `M_Z3_Plant_Red` read their own `MPC_CoreState_Red`, so a score cue at one core does not drive the other.
- Kept as functional colours: copper, steel and graphite, concrete, turquoise coolant, amber equipment lamps, green machinery, white task light, orange lava and heat, hazard stripes.

Shaders that use absolute world positions (basin air/steel/oxide, kiln, confined current, sight glass, core discharge/magma/steam, launch, sweep) have red twins that read positions turned by (-1, -1, 1), and their vertex offsets are turned back. Shaders that compute an offset in the actor's own frame (the transformer-hall containment rings and fans, coolant rotors, spark showers) have red twins that transform the offset to world space; without this the core aperture rings in the red hall were thrown across the room.

## Rebuilding

From the editor's Python (top-level await):

```python
import runpy
M = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/red_materials.py')
M['build']()          # red materials; build(True) re-creates them
B = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/red_base.py')
B['clear']()          # deletes every RedBase-tagged actor
await B['mirror']()   # copies the blue base
B['seam']()           # gate-front pieces that live in shared folders
V = runpy.run_path('C:/Dev/BombingRun/Tools/Art/RedBase/verify.py')
await V['run'](200)   # pairing, collision traces, gameplay dump -> Saved/RedBase/verify.json
```

What counts as "the blue base" is in `sets.py` (folders, x > 20 m). Team colours, light hue, text swaps and the jump-pad
and banner colours are tables at the top of `red_materials.py` and `red_base.py`. After Blue changes, re-run
`clear()`, `mirror()`, `seam()` and `verify`.

## Changes outside the base

- `Lvl_BRInduction_VolcanicDusk_Art`: 95 old red-side Front art actors were hidden to match their hidden Blue twins (`sync_art.py`). Collision unchanged.
- 199 old red base actors were deleted (record in `Saved/RedBase/removed_red_actors.json`; the milestone map still has them).

## Known differences and limitations

- The midfield gate ramps are two different Codex meshes (`SM_GateRamp_B` and `SM_GateRamp_R`): same shape and collision, but the red one has a lighter tiled side wall. Left as is (midfield art).
- Sun direction is not symmetric, so the red roof is in shade where the blue roof catches volcanic rim light. Expected.
- The goal's C++ team colour for Red is orange-red (1, 0.15, 0.1), set in code; the goal room around it uses crimson.
- Pre-existing on Blue, copied to Red: after the shaft-to-roof pad the PIE pawn is still airborne 15 s later at about +17 m on both sides (it never settles); worth a look in the movement thread.
- Multiplayer behaviour is untested.
