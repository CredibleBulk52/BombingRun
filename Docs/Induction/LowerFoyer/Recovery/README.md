# L0-B · Secondary loop recovery

The original three vent plaques are now a recessed equipment line. The paired HX fans pull across the fin banks. V-04 carries the level sight glass, dial and yellow isolation wheel. The C-01 drive housing and local terminal occupy the warmer service bay. Two drops tie into the high-level coolant pipes. Turquoise marks fluid lines and housings, leaving the wear surfaces, guards and couplings in bare metal. The spine portal has returning elbows, folded louvres and a directional sign. Riser 02 retains its footprint and now has a service ID and angled vanes.

## Matched editor captures

[Comparison sheet](Comparison.jpg) · [Whole assembly](after/Overview.jpg) · [Rotor frame A](after/Close.jpg) · [Rotor frame B](after/Spin.jpg) · [Camera transforms](cameras.json)

| View | Before | After |
| --- | --- | --- |
| Recovery | [Original](before/Recovery.jpg) | [Installed](after/Recovery.jpg) |
| Detail | [Original](before/Detail.jpg) | [Installed](after/Detail.jpg) |
| Approach | [Original](before/Approach.jpg) | [Installed](after/Approach.jpg) |
| Reverse | [Original](before/Reverse.jpg) | [Installed](after/Reverse.jpg) |
| Portal | [Original](before/Portal.jpg) | [Installed](after/Portal.jpg) |
| Pier | [Original](before/Pier.jpg) | [Installed](after/Pier.jpg) |

The [Pump Hall review](PumpHall_Review.md) is independent of construction. Its [reference images](PumpHall.jpg) came from the working map before placement.

## Build and verification

- The source map was archived with a SHA-256 verification at Saved/Milestones/2026-12-12_PreCXRecovery/BlueFidelity.zip on the development machine. The prior CoolantExchange study and its six assets are unchanged.
- The new Induction_Studies/Lvl_BRInduction_CXRecovery study and BlueFidelity share the recovery assets. Use Tools/Art/LowerFoyer/recovery.py with runpy and MODE set to bake only in the recovery study. It writes four meshes and two rotor instances in Induction/CoolantExchange/Recovery. MODE set to place refreshes the CX_HX_ group and the wall and sign overrides. Inspect before saving the current level. The base placement script is for the original study.
- The visual liner is a Boolean-cut copy of Block_89, with the recess ending at Z 388 cm under the 400 cm floor. Its original cube remains hidden with collision enabled. The 20 additions are noncolliding. The original upper slab surface stays in place on the liner.
- Modular Sci-fi Mechanic Base supplied the generator body, computer and connectors. SciFi Cliff supplied the flexible couplings. The round Brutalist City vents remain at the edges. The fan wheels reuse the Transformer Hall rotor geometry and rotation shader with a new baked radius and two distinct speeds. No source pack or hall asset was edited.
- After reloading BlueFidelity, the four lower routes and 816 floor samples matched the original survey, including the ceiling, lateral and stair/drop probes. The eight Transformer Hall and nine Pump Hall route checks cleared. The non-coolant actor snapshot excluded the shared support block. All 1,213 other actors matched on labels, folders, transforms, root visibility, actor collision flag and static mesh and material assignments where applicable. The west and east links were rechecked visually.
- Multiplayer movement, frame time on target hardware and gameplay visibility at full speed remain untested.
