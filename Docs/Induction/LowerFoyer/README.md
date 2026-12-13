# Lower level · Coolant Exchange

**Current working pass** · [Heat recovery wall](Recovery/README.md) · [Comparison](Recovery/Comparison.jpg) · [Independent Pump Hall review](Recovery/PumpHall_Review.md)

The notes below describe the original foyer study. For BlueFidelity use the recovery workflow above.

BlueFidelity, 12 December 2026. [Matched views](Comparison.jpg) · [Detail views](Exchange_Views.jpg) · [Full resolution](after/)

The Pump Hall handles the primary brine circuit. L0-B distributes secondary coolant. From D1 the pressure riser splits two running lanes, then forks overhead into the supply mains. The south wall exposes five filter vessels behind glass. The opposite wall carries the air returns. Follow the floor lines through the low portal to three pressure dials at the junction.

In L0-C, the cool supply branch leads to the north stair. Copper pipes and warm floor markers lead south to the sump. Construction ends at the stair foot and drop lip. The stair surfaces and the lower chamber beyond those thresholds remain separate work.

## Geometry and gameplay

- The 16 × 12 m foyer keeps its 3 × 2 m cover footprint and 5 m collision lanes on either side. The 4 × 3 m portal feeds the 5 m wide spine.
- Blocks 41, 66, 79, 122, 228, 231, 232 and 234 keep their original collision. Their render components are hidden. Split liners expose the service cavities visually. The glazed bay and overhead recesses stay outside the playable volume.
- All new CX actors are visual. The previous foyer and junction lights and the old junction route strip are hidden. The new rect lights, labels and geometry live under Induction/CoolantExchange.
- The map passed four 34 cm radius, 96 cm half-height Pawn capsule paths, 816 floor samples including shared segments, eight upward sweeps, eight lateral traces and five stair/drop probes against [the original layout](baseline.json) after reload. The existing Transformer Hall and Pump Hall suites also matched their pre-placement results across 17 routes and their jump samples.
- Still to test in play are carrier visibility through the fork, wall-hugging near the trim, jumps under the recessed ceiling, and how quickly runners read the junction from both directions.

## Reproduction and recovery

The working level is Lvl_BRInduction_BlueFidelity. The initial build was made in Induction_Studies/Lvl_BRInduction_CoolantExchange. Both maps reference the same six meshes and four surface assets in /Game/BombingRun/Induction/CoolantExchange. A rebake changes both. Duplicate the assets before experimenting with different silhouettes.

Run this check in Unreal Python with either level open. It writes Saved/LowerFoyer_routes.json and asserts that the result matches the pre-pass survey.

```python
import runpy
runpy.run_path('C:/Dev/BombingRun/Tools/Art/LowerFoyer/route_check.py')
```

The companion coolant_exchange.py accepts runpy init_globals with MODE set to bake for generated assets or place for the level actors. Placement rebuilds only the CX actors in their folder and hides the specified legacy components. Inspect and check before saving the current level. No build step is required to open the saved map.

Induction_Milestones/Lvl_BRInduction_Milestone_PreCoolantExchange is the study baseline. A verified snapshot of the later working map and SpatialArt immediately before integration is in Saved/Milestones/2026-12-12_PreCoolantExchange/Before_CX_Placement.zip on the development machine. Prefer this snapshot for the exact pre-integration state. Preserve subsequent edits before any rollback.
