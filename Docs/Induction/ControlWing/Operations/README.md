# Z3 | Operations and vertical transfer

12 December 2026. Built in `Induction_Studies/Lvl_BRInduction_Z3Operations`, integrated into `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity`, saved and reopened. [Original layout and survey decisions](../README.md).

## Walk the wing

- [Operations comparisons](01_Operations.jpg) · [Access and compute comparisons](02_Access.jpg) · [Vertical transfer comparisons](03_Transfer.jpg)
- [Before](before) and [after](after) contain the 18 camera pairs. [Camera coordinates](cameras.json) use world centimetres and degrees. The captures come from the actual editor in game view. Time-based materials, temporal reflections and exposure can vary between frames. Static door positions in the editor differ from their play state.
- Additional views show the [ceiling](after/Crown.jpg), [overall junction](after/Overview.jpg), [core threshold](after/Receiver.jpg) and [induction coil](after/Coil.jpg).

The winding entrance compresses the approach under an angled soffit. Follow the cobalt stripe along the glass divider. Low relay readouts keep the cross-view open. D4 opens onto two high bays. The first presents grid load and pump diagnostics opposite the server enclosure. The second has a single room-scale core diagram visible from the stair and the approach from the gallery. The illuminated machine in the wall is the focal point here. The surrounding worktops and passage remain relatively quiet.

The L9 stair has individual tread caps and a continuous side stringer, with a slatted landing and a matching service marker. Behind the existing collision line, one glass face reveals four numbered computing banks, electrical cartridges, patch leads, cooling headers, a fan column and fault indicators. The original stair, landing, guards and collision enclosure are intact. The gallery side ends at x 8700. The existing Z1 wall and gallery beyond it remain under Z1 ownership.

VT 01 borrows the receiver's copper windings, insulated feeds, segmented metal shoes and illuminated pole rings. A rising wave travels over the vertical guides. The launch graphic pulses radially on the same centre as the original disc. Its outer carrier breaks around the existing service pane. The three floor inspection areas retain their underlying CX surfaces, with narrow edge frames and straps above them. There are no new Z3 fixtures on the eastern wall inside y −2780 to −2420, or over the roof lip. Only the pad's noncolliding visual disc is hidden. Its actor, trigger, target and timing remain in place.

## Art and implementation

The seven static assemblies in `/Game/BombingRun/Induction/Z3Operations` are Network, Server, Coffers, Concourse, Switchback, Transfer and Launcher. They carry the large profiles and repeated small details. Their hardware comes from 98 separately placed kit pieces. [Inventory and test results](verification.json) lists exact mesh paths and counts.

| Source | Use |
| --- | --- |
| Modular Sci-Fi Mechanic Base | Two computer models, open and closed electrical boxes, elevator consoles, power connections, cable masses, pipe connectors, stair fittings, brackets, tracks, door headers, lamps, scanners and glass |
| Scientific Brutalist City and SciFi Cliff | Trim sheet, tiled walking surface |
| Induction Surfaces2 and Transformer Hall | Steel, graphite, ink, cobalt, warm warning lamps, aluminium, rubber, copper, porcelain and the base for the new satin finish |
| Coolant Exchange and Induction Core | Deep teal accents, shared geometry utilities for collars, fasteners, rings, insulators and annular segments |
| Control Wing | Original MPC, diagnostic material instances, door actors, collision guards, structural beams, divider, existing recessed layout and shaft cables |

A restrained blue-white wash lights the diagram wall. Local task lights pick out the desks, rack interiors and ceiling shoulders. A warmer pool marks the stair. Fine grille slats use actual geometry after a checkerboard fallback appeared on the landing during review. The shaft's visual guides and launcher use world coordinates. Repositioning the launcher requires updating the centre in its shader.

### Controls

`M_Z3_Plant` samples all six scalars in the existing `ControlWing/MPC_CoreState`. Containment drives the charge arc, CoreTemp the thermal quadrant, Output the transformer quadrant and CoolantPressure the circulation quadrant. The animated flow, traces and sweep are illustrative. The small wall displays retain Claude's diagnostic material instances. The desk computers keep their authored kit screens. The pad and guides animate independently.

For a future overload, have each client respond to a confirmed, replicated game event by driving Alert toward one and pulsing ScorePulse, then restoring both values on recovery. Alert warms the diagram and ScorePulse sends a bright front through the vessel. The collection is global to the world. Separate team state would require separate parameters or a local material override. No score callbacks, live plant telemetry, replicated state, launch logic or rule changes are included.

## Verification

The stored [results](verification.json) compare the original working map with the saved, reopened map. Coordinates are in centimetres. On the final reload, 31 floor samples returned a different existing block at an identical point along a shared edge. The report retains both hit names and coordinates under `floorActorTies`. Only those names are excluded from the geometric comparison. No hit location or collision outcome changed.

- All 20 swept capsule segments across 14 routes and five ball-sized sphere sweeps stayed clear. All 402 floor samples found a surface. The ten headroom probes, including both raised bays, matched the baseline. These are discrete collision checks using the Pawn profile.
- All 15 vertical shaft sweeps cleared. The 12 eastward probes reproduced the same low lip at the roof. At capsule centre heights 2060 and 2080 the roof blocks the sweep. At 2100 and 2150 it clears. No geometry correction was made there.
- The comparison covers transforms, collision settings and trigger dimensions for 11 key actors including both doors, the pad, stairs and guards. A separate comparison matched 1,573 original records outside the 38 retired visual actors on label, folder, actor transform, root visibility, actor collision flag and static mesh reference where applicable. The old pad disc is a child component. All 142 new actors have actor collision off and no enabled collision primitives.
- In Play In Editor, the pawn crossed D4 both ways at average speeds of 632 and 635 cm/s versus 631 and 633 previously. The east end, gallery jog, diagonal shortcut and L9 hatch all passed. Added runs ascended to z 997 and descended to z 498.
- **One timed miss.** The original test treats a negative threshold as a westbound X shorthand even on Y. The corrected check retains negative Y. The two-second south run ended at −2398 before and −2397 after, against a −2400 marker. The added 2.6 second run reached −2796. The fixed-duration test remains flagged. The route is traversable.
- **Pad caveat.** Centre, east and west stationary drops all reached a pawn centre height of 2396 both before and after. Sampled apex times were 3.32–3.34 s after the pass. Horizontal travel at apex remained only 14–23 cm east. The no-input runs do not establish a successful automatic roof landing. Test intended approach speeds and air control with players before changing launch design. No multiplayer match, networked scoring sequence, cooked build or GPU performance profile was run.

The last visual revision recessed the shaft guide lights and service tubes behind the copper banks to remove coincident faces, then repeated the geometry checks. The movement tests preceded that visual-only mesh revision.

## Recovery and iteration

The original level is archived in `Saved/Milestones/2026-12-12_PreZ3Operations/BlueFidelity.zip`. SHA-256 of the contained map is `6ab61b5d8bfeaa3999bfb4efa0f7acedec4a49fd08792c1810bde9066dfc0a23`. This is a local map checkpoint. Keep it if cleaning Saved. To restore, close the editor, preserve any newer work separately, verify the extracted map against the hash and restore that file to `Content/BombingRun/Maps/Lvl_BRInduction_BlueFidelity.umap`. This rolls back the whole map. The new assets can stay for the study. The original construction script's revert also removes approved layout work and is unsuitable for this art-only rollback.

- `Tools/Art/ControlWing/operations.py` builds with runpy and MODE set to bake or place. Bake is restricted to the study. It accepts ONLY as a list of assembly names and SHADERS=False to reuse existing materials. Both maps now reference the same assets. Version them before further baking to isolate future studies. Placement replaces the dedicated Induction/Z3Operations actors and hides the previous visual set. It does not save the map automatically.
- `Tools/Art/ControlWing/operations_check.py` returns the read-only editor probe set in result. `operations_walk.py` runs the expanded movement checks using the existing input harness in PIE. `pad_record.py` samples the launch. Run movement tests in an isolated play session because they reposition the local pawn.
