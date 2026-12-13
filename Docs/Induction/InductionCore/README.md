# Induction  /  Z1     •     The containment chamber

**Blue Base · December 12, 2026**  
Working map `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity`  
Saved study `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Z1Core`

![Induction chamber seen from the high gallery](after/Volume.jpg)

[Five comparisons](Comparison.jpg) · [Gallery and approaches](Gallery.jpg) · [Receiver, ramps and roof](Details.jpg) · [View transforms](cameras.json) · [Reload checks](verification.json)

## How to read the machine

From the west firing window, the receiver sits inside the silhouette of a much larger copper return yoke. The two circles separate as players move along the galleries. The outer one stays dark at its center so only the airborne charge reads as a target. The frame tilts inward toward the roof busways. Supply and return terminate at opposite ends of the court.

The injection deck carries two flush field projectors. Each side of the suspended receiver has ten winding packs, separated by locking shoes, with an inner pilot ring, fasteners and copper edge bands. Three translucent surfaces at different depths carry the rotating field. The arcs bridge the space below the rim and end on the deck. Their animation and the thermal effects use material time. No per-frame gameplay script drives them.

At the lower approach the player sees the other half of the apparatus. A flanged generator runs from the platform to a collector embedded in the thermal bed. Finned lines, twelve recessed extraction wells, grating, incandescent fluid, rising vapor and sparks put the brightest warm motion beneath the playable surfaces. Vapor uses layered material geometry, without a room-wide fog change. The grates are lethal scenery and cannot be landed on.

## Construction and handoff

- Placed 120 collision-disabled actors under `Induction/CoreZ1`. Ten are purpose-built static meshes, including the cutaway liner. The 72 kit placements include Modular Sci-Fi Mechanic Base wall cassettes, ceiling panels, jack bodies and cable harnesses, SciFi Cliff piping and circular modules, and Scientific Brutalist City vents and pipework. Selective overrides tie these into the existing S2 concrete, steel, cobalt and Transformer Hall copper, rubber and porcelain finishes.
- Kept the existing goal, hazard, bridge, stair actors, start positions, route tags and block collision. The visible replacement on the east wall is a cutaway copy of Block_19. The original collision face stays at x 123 m. Block_21 remains inside the dynamo. The old goal skin, rim mesh visuals and hazard surface are hidden on their original components. No trigger or solid rim component was deleted. Legacy dressing and local lights are hidden in the working map.
- Control-wing seam at x 87–88 m, y −25 to −15 m, floor +4 m, soffit +12 m. Keep the wing frame west of x 86.5 m per the [proposal](../ControlWing/proposal/Layout_Proposal.md). Use the +12 m head as the datum. The gallery ceiling steps up to +13 m beyond the opening. Do not run a transom or sill across the opening. The west firing window and the narrow drop beside the east bridge remain open.
- The full 15 × 20 m roof route runs from x 104 to 119 m and y −10 to +10 m. The collector surrounds it from below. The rooftop, midfield, other halls and exterior retain their existing actors. No global lighting or gameplay code change.

## Checked after saving and reloading

The editor probes in `Tools/Art/InductionCore/check.py` matched the original pre-study snapshot on the reloaded working map. These are geometric checks. Network play, actual scoring and reset events, moving throws, lethal overlap behavior and frame cost still need a live playtest.

| Check | Result |
| --- | --- |
| Protected scene | 1,381 original actors compared by path, label, folder, transform, root visibility, actor collision flag and root mesh where applicable. No differences. |
| Scoring | Original sphere at (112, 0, 8) m, radius 1.4 m. All 20 solid rim pieces retain their collision. |
| Routes | 14 routes and 968 floor samples. The 1.2 m bridge is clear to the deck. A standing capsule moving straight through the low rim still contacts it at +5.9 m. |
| Throws | 24 direct rays and 24 sweeps with an 18 cm sphere, using the Pawn profile as a geometric proxy. The same 20 paths are open. Four grazing shots from the two ramp landings hit the original rim. |
| Vertical access | 25 roof drops and 12 pit probes agree. Lethal overlap volume remains between −13 m and −10 m. |
| Persistence | Original goal, pit, walkway, stairs, roof route tag and eight blue start component snapshots agree. All 120 new actors have collision off. |

For the first multiplayer test, try the jump through the receiver from the short bridge, a descending roof delivery and oblique passes on both ramp landings. Check player silhouettes against the moving field and profile the local lights and transparent effects from the west opening and roof.

## Proposed score response

This is an art direction proposal. The installed effects run only their normal operating cycle. Have an existing confirmed score event drive a cosmetic cue, shared with the proposed control-wing `MPC_CoreState` if adopted. Use dynamic material instances for the local `Gain` parameters and preserve the base values per team.

| Time from confirmation | Visual cue |
| --- | --- |
| 0–0.18 s | Make the two suspension arcs diverge in intensity. Tighten the field around the arriving charge. |
| 0.18–0.55 s | Carry one blue-white surge from the winding shoes out through the return yoke. Keep the screen exposure and gallery lights steady. |
| 0.55–1.5 s | Turn local equipment indicators amber and increase vapor and spark intensity below the thermal lip. Keep all upper routes readable. |
| 1.5–3 s | Restore the buses, arcs, then field. Clear the shared display pulse. Cancel or restart cleanly on a fresh event. |

The cue has no authority over points, ball possession, damage or respawn timing.

## Recovery and rebuild

A checksum-verified pre-pass copy is in `Saved/Milestones/2026-12-12_PreZ1Core/BlueFidelity.zip`. The original and saved map hashes are in the verification file. Extract the old map into an isolated project copy to compare or recover it. A whole-map restore would also roll back later work in adjacent zones. The study and working map share the new mesh and material packages.

The builder is `Tools/Art/InductionCore/core.py`. Its `lining` and `bake` modes run in the study, and `place` installs the art on either target map. Re-baking shared assets changes both levels. Make independent asset copies first for a divergent experiment. The placement pass only replaces its own tagged dressing and hides the named original visuals. Review and save separately. All authored assets are under `/Game/BombingRun/Induction/CoreZ1`.

## Matched editor captures

All views use the same 3484 × 1412 viewport and matching camera transforms. The original and replacement materials animate independently.

| View | Original | Installed |
| --- | --- | --- |
| West firing window | [Before](before/Goal.jpg) | [After](after/Goal.jpg) |
| South gallery | [Before](before/Gallery.jpg) | [After](after/Gallery.jpg) |
| Coil and return yoke | [Before](before/Receiver.jpg) | [After](after/Receiver.jpg) |
| Bridge approach | [Before](before/Bridge.jpg) | [After](after/Bridge.jpg) |
| Lower entrance | [Before](before/Lower.jpg) | [After](after/Lower.jpg) |
| Thermal bore | [Before](before/Bore.jpg) | [After](after/Bore.jpg) |
| Roof drop | [Before](before/Crown.jpg) | [After](after/Crown.jpg) |
| Full chamber | [Before](before/Volume.jpg) | [After](after/Volume.jpg) |
| Ramp ascent | [Before](before/Stair.jpg) | [After](after/Stair.jpg) |
| Control wing threshold | [Before](before/Wing.jpg) | [After](after/Wing.jpg) |
| Overhead collector | [Before](before/Roof.jpg) | [After](after/Roof.jpg) |
| Cross-court aim | [Before](before/Gantry.jpg) | [After](after/Gantry.jpg) |
| Lower service walk | [Before](before/Mouth.jpg) | [After](after/Mouth.jpg) |
| Ramp and heat exchangers | [Before](before/Intake.jpg) | [After](after/Intake.jpg) |
| Field detail | [Before](before/Head.jpg) | [After](after/Head.jpg) |

## Additional views

[Thermal vents](after/Throat.jpg) · [Return view](after/Reverse.jpg) · [Projector shoes](after/Projectors.jpg) · [Lower service level](after/Machinery.jpg) · [North gallery overhead](after/High.jpg) · [Dynamo from the pit lip](after/Bearing.jpg)
