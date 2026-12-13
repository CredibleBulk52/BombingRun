# Induction · volcanic basin

Offline preparation only. No editor connection, new map or Unreal package. The [terrain profile](Skyline.png) is a software projection of the generated triangles at midfield, eye height 1.7 m. Top spans Red → −Y → Blue, bottom Blue → +Y → Red. The shading and haze are illustrative. It excludes buildings, rocks from packs, sky textures and FX.

![Terrain profile](Skyline.png)

Keep the ringed planet over Blue and both goals against open sky. A collapsed caldera on −Y and a working separator station on +Y give the two side routes different landmarks. Let the cleft, vent drift and industrial silhouettes carry the story. Use slate rock, pale steam, warm grazing sunlight and small hot outlets. Reserve strong orange for real thermal hazards.

## What to stage

| Layer | Starting point | Later decision |
|---|---|---|
| Apron | 10,240 triangles from a recessed inner lip to 260 m | Set Blue, Red and side reserves from final footprints. The intentional void has no foundation caps. Tie piers and excavated toes to the final elevations only then. |
| Faults and Outcrops | 17,408 triangles to 680 m, seven optional cliff pieces and four vent anchors | Compare against the existing Blue escarpments. Drop overlapping pieces and audition steam against the rock. |
| Divide | 21,504 triangles out to 1,340 m, inside the 1,500 m orbital dome | Check atmospheric separation from both roofs. Keep the saddle behind each team low. |
| Station | Six pieces on a bench at (−152, 284, 23) m | Check the stack, manifold feet, rooftop sockets and existing district tower together. |
| Sky | Original orbital texture and dome, a private material with two drifting cloud samples, horizon haze and adjustable CloudStrength | Match the Hybrid study under the current exposure. No global lights, fog or post-process edits are scripted. |

## Asset decisions

**Supported by earlier in-project views.** [Hybrid midfield](../LightStudy/4_hybrid_2_midfield.png), [overview](../LightStudy/4_hybrid_3_overview.png), [cooling audition](../Audition_04_Cooling.png) and [walkways](../Audition_06_Walkways.png) support the orbital sky, SciFi Cliff outcrops, cooling drums, flanged pipe and Mechanic Base steelwork. The gate script identifies the rocks as SM_rock_01 and 02. Both have 4K color maps, roughly 26k triangles each and four reported LODs. Use sparingly where parallax matters. SM_circular_module_04 has just 344 triangles. Keep the 14,994-triangle SM_pipe_10 to one station run. Reserve SM_STEEL_01 for nearer service trestles.

**Package previews and tags only.** SF Brutalist City's SM_building_07, SM_circular_tower_01 and Cliff SM_antenna_03 have appropriate massing. Check their actual materials and pivots. T_cloud_04 shows a directional bank, T_cloud_06 a much busier broken deck. Test the former first. BC NS_Smoke_01/02 need a live audition for tint, particle bounds and overdraw. The hot interior M_Kiln_Vapour is world-height dependent. Do not transplant it directly. Check MI_rock_02 on slopes for stretching and repetition before committing. No distinct mountain kit surfaced. Mechanic Base SM_LANDSCAPE_01 is a shallow 100 × 100 × 10.29 m patch with 524,288 triangles and one reported LOD. Avoid tiling it for the horizon.

## Handoff

Run [basin.py](../../../Tools/Art/InductionBasin/basin.py) with standalone Python for asset tags and anchor elevations. Run [inspect_basin.py](../../../Tools/Art/InductionBasin/inspect_basin.py) for checks, with an optional PNG path to regenerate the profile. No external dependencies. The tests check triangle winding, the central reserve, dome fit, asset paths, approximate kit bounds and sightlines to the station above the terrain from X = −80, 0 and +80 m. Three asymmetric or enlarged reserve tests leave both outer bands identical. At midfield the terrain peaks at 25.9° on −Y and stays below 6° within ±15° of each team axis.

**Only after exclusive editor access returns.** [stage.py](../../../Tools/Art/InductionBasin/stage.py) and [bank.hlsl](../../../Tools/Art/InductionBasin/bank.hlsl) are untested in Unreal. Start with an empty, lit, single-level sandbox at `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_BasinLab` without a dome. The entry point checks this path, rejects PIE and Multi-User, creates private assets under `/Game/BombingRun/Induction/BasinLab`, refuses existing output names and performs no explicit saves. Use a fresh lab and output namespace for a new iteration. Example for a future editor Python session:

```python
import runpy
lab = runpy.run_path("C:/Dev/BombingRun/Tools/Art/InductionBasin/stage.py")
lab["stage"](layers=("Divide", "Faults", "Sky"))
lab["stage"](layers=("Apron", "Station", "Outcrops"), limits=(175,175,80))
```

The 49,152 terrain triangles exclude the optional kit and sky. The lab disables collision and shadow casting on its additions. Check material compilation, LOD transitions, near rock contact shadows, fog, cloud movement and GPU cost on target hardware. Review through both gates, from midfield, the flank bridges and roof drops in a future duplicate. Inspect the old yellow and lava planes for visual and collision responsibilities before any replacement. Keep the functional surfaces until gameplay verification.
