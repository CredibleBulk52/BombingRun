# Z3 control wing (L4-D, L4-E, L9 hatch, L4-F pad shaft)

The blue base's upper wing is now a calm control and monitoring wing for the induction core. It has graphite and bone walls, cool task light, and teal and blue status colours. Amber appears only as small warnings.

- **Script:** `Tools/Art/ControlWing/control_wing.py`, with stages `carve`, `build` and `revert`. Its record is `Tools/Art/ControlWing/record.json`.
- **Safety copy:** `Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreControlWing2`. It was made after Codex's goal chamber merge.
- **Proposal:** `proposal/` holds the plans and the A to D options.
- **Captures:** `before/` and `after/` hold 12 matched views, with the same camera, name and lighting in each pair.

## Layout changes (approved)

| Item | What changed | Gameplay effect |
|---|---|---|
| A(a), switchback divider | `Block_165` is hidden but keeps its collision. It is drawn as a steel frame with glass on both faces. Inside are cable risers and a lit tray, and a solid end cap carries the wing sign. | Route unchanged. You can now see between the two corridors. |
| B, wall stub | `Block_161` is removed from the floor up to z 1200. Its lintel above z 1200 stays, so the roof has no new hole. | The jog joins L4-E. Pad to portal cuts the corner, and there is a sightline from the pad base to the portal. |
| C, raised bays | Ceiling bays are raised from 1200 to 1500 in L4-D (x 5500..6700) and L4-E (x 6950..8150), both at y -1500..-950. Each is framed by a bulkhead at the old ceiling line. | A quad jump under a bay stops at 9.08 m (feet) instead of 6.08 m. Everywhere else is still 6.08 m. |
| D, server room | An invisible BlockAll box sits at the glass line y -1600, from x 5300 to 6060 and z 400 to 876. Behind the glazing are racks, a cooling unit and a cable tray. | The head-bump pocket under the L9 landing is gone. The stair and landing are unchanged. |

**Recesses:** three equipment recesses were added. Each has an invisible guard at the old wall plane, so the walls stay where they were for players:
- R1 and R2 are in the north wall at x 5550..6650 and 6950..8150, 18 cm deep.
- R3 is in the east wall at y -1440..-960, 14 cm deep.

Every original block is hidden, never deleted. `revert` restores all of them.

## What is in the wing

- **L4-D, upper hall:**
  - clad walls: graphite dado, bone panels, a teal status line, and a cornice with a lamp slot
  - raised bay D, lined with kit ceiling modules
  - R1 monitoring stations: two kit workstations (`SM_COMPUTER_01`), four instrument cabinets with trend and pressure displays, and a trend band above them
  - the glazed server room S-3 under the landing
- **L4-E, operations hall:**
  - raised bay E
  - R2 core status wall: 5 x 3 displays, a supervisor desk with two kit consoles (`SM_COMPUTER_02`) and status panes
  - R3 distribution cabinets DB-3, with a cable ladder and a kit cable mass
  - kit frame beams (`SM_FRAME_05`) on the L4-D/L4-E boundary and along the shaft edge
- **Core gallery portal, our side only (x ≤ 8700):**
  - steel casings on the jog walls and a header with a light bar and the `GW-1 CORE GALLERY` sign
  - nothing east of x 8700; Codex's goal chamber starts at x 8799
- **Doors:**
  - D4 is a second instance of `BP_InductionSlideDoor`, scaled 1 x 1.71 x 1.46 for the 4 x 4 m opening. I dressed it with actuator housings, a sensor head, status lamp columns and hazard thresholds on both sides.
  - The L9 hatch already had this door. I added actuator columns, status lamps and a sensor eye on the landing side.
  - The door's approach trigger reaches about 5 m either side, so it opens well before you arrive.
  - **Both doors' leaves have no collision** (checked on the Blueprint components), so they can never block a player or the ball. In Play mode, the runs through D4 in both directions kept full run speed (631 and 635 cm/s).
- **VT-1 vertical transfer shaft (L4-F):**
  - four accelerator coil bands (copper windings, steel clamps, a glow seam) on the west and south walls, two on the beam face over the opening, and short bands on the east wall
  - corner guide rails, vertical light strips, a field ring under the rim, a wall control panel and kit cable risers in the south corners
  - a flush launch ring inlaid in the floor around the pad. It breaks where Codex's floor slot runs past the pad, so it doesn't cover it.
  - Rule kept: there is no collision, everything is within 8 cm of a wall, nothing is on a wall top, and nothing is on the east wall inside the flight band (y -2780..-2420).

## Pad launch, before and after

`Tools/Art/ControlWing/pad_record.py` drops the pawn on `Blue_Pad_ShaftToRoof` from three points: the centre, the east edge and the west edge. It samples the pawn every 50 ms. Raw data is in `Saved/cw_pad_before.json` and `Saved/cw_pad_after.json`.

| Start | Apex before | Apex after | Max height difference, 5 s after launch |
|---|---|---|---|
| centre | 2396.0 | 2395.9 | 2.9 cm |
| east edge | 2396.0 | 2396.0 | 14.9 cm (one 50 ms sample of offset) |
| west edge | 2396.0 | 2396.0 | 3.1 cm |

The launch is unchanged.

Note (pre-existing, not caused by this pass): in this test the pawn rises and falls straight up, with x staying constant. It does not travel toward the pad's roof target. A pawn placed by script has no input and no prior velocity. Whether the pad's sideways velocity is lost there (for example to air control or braking), or never applied, is worth checking in a normal play session.

## Checks

From `route_check.py` (results in `Saved/control_wing_routes.json`), run in the editor world:
- Every route is clear:
  - switchback to D4
  - D4 through L4-D to L4-E
  - L4-E to the jog and the portal
  - the new B corner cut
  - the pad approach
  - skims 6 cm off every guard, the server glass, the jog walls and the shaft wall
- The one reported hit is the end point of my east-wall skim, which I had set 14 cm too close to the north wall. It is not a change.

Quad jump headroom (feet):
- bay D and bay E: 9.08 m
- boundary beam, L4-E south edge, B site, R2 front, jog and server front: 6.08 m, the same as before

PIE walk (`pie_walk.py`, results in `Saved/control_wing_pie.json`): 7/7 legs passed.
- through D4 both ways
- L4-D to the east end of L4-E
- the B corner cut to the portal and beyond
- into the shaft
- landing west through the L9 hatch

## Game state hook for the displays

Every display in the wing uses one material, `M_CW_CoreDisplay`, through instances `MI_CW_Disp<mode><colour>`. Modes:
- 0: containment ring
- 1: core temperature trend
- 2: coolant pressure dial
- 3: output waveforms
- 4: diagnostics grid

The values come from one Material Parameter Collection, `/Game/BombingRun/Induction/ControlWing/MPC_CoreState`:

| Parameter | Default | Drives |
|---|---|---|
| Containment | 0.92 | the fill of the containment rings |
| CoreTemp | 0.62 | the trend level and the bar |
| CoolantPressure | 0.55 | the dial needle |
| Output | 0.70 | waveform amplitude |
| Alert | 0 | 0..1: tints every screen red, flashes the borders and adds failed cells to the diagnostics |
| ScorePulse | 0 | 0..1: a bright sweep across every screen |

To drive them from game code (C++):

```cpp
#include "Kismet/KismetMaterialLibrary.h"
// e.g. in ABRGameMode when a team scores, or on a timer
UKismetMaterialLibrary::SetScalarParameterValue(this, CoreStateMPC, TEXT("ScorePulse"), 1.f);
UKismetMaterialLibrary::SetScalarParameterValue(this, CoreStateMPC, TEXT("Alert"), bBallCarrierInBase ? 1.f : 0.f);
```

`CoreStateMPC` is a `UMaterialParameterCollection*` property pointing at `MPC_CoreState`. One call updates every screen in the wing at once, and it costs nothing per screen. A Blueprint can do the same with the "Set Scalar Parameter Value (Collection)" node.

## Coordination with Codex

- I didn't touch any `Z1_` (goal chamber), `CX_` (coolant exchange) or lower-level actor, or `Tools/Art/LowerFoyer`.
- The portal frame stops at x 8700. Codex's chamber starts at x 8799. The 1 m portal depth between them is left clear for Codex's side.
- The shaft's launch ring leaves Codex's floor slot beside the pad uncovered.
- The north wall recesses start at z 420, above Codex's treatment gallery behind that wall, which reaches up to z 409.

## Cost

There are 5 baked meshes with no collision, 27 kit pieces, 1 new door instance, 11 text labels and 11 lights. The lights are 5 rect lights with shadows (2 bays, 3 recesses) and 6 unshadowed points. The display shader is one unlit custom node with a small loop. Performance has not been measured.

## Undo

```
runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/control_wing.py', init_globals={'STAGES': ['revert']})
```

This removes everything this pass added and restores every hidden block. It leaves `MPC_CoreState`, `M_CW_CoreDisplay` and its instances in `/Game/BombingRun/Induction/ControlWing` (unused once reverted).
