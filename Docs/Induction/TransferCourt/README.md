# Induction · Transfer Court

## Second midfield pass

The current playable level remains `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_TransferCourt`. See the [shared editor handoff](../ACTIVE_MAP.md).

![Revised distribution court](Distribution.png)

[Charge ring](Switchyard.png) · [Transformer cooler](Cooling.png) · [Generator at player height](Service.png)

The radial pickup deck has a new secondary winding, exposed pole shoes and a moving field around the ball. Grated copper feeds run to both goals and branch into the generators, transformers and gantries. A segmented thrust bearing and equipment pads join the machines to the court. Ramps have team-coded approach lanes. The external oil coolers, braces, roof fan guards and generator pipes have fitted collision. All paving uses the existing flat Block_15 collider, including the shallow grilles. The new floor replaces the original field, apron and mains. The rebuild script loads switchyard.py alongside transfer.py.

### Local QA for the second pass

All 2,436 paired capsule checks passed with a maximum mirrored difference of 0.0003 cm. Map Check returned zero errors and the four inherited warnings below. In PIE the pawn ran up both gate ramps, crossed each pair of equipment roofs, stopped against both cooler banks and passed through the narrow lane beside the hub. The exterior run covered 37.47 m. A single jump reached the hub. The ball changed from home to carried and then loose on a throw across midfield. Controlled launches bounced off the hub rim, charge deck, generator and rear coolers on each side. All ten projectile-profile traces agreed with visibility hits.

Short local PIE sample at 3494 × 1422, with 100 readings per position. Median and 95th percentile times were 20.2 / 22.4 ms at the hub, 15.6 / 17.2 ms on the relay and 21.1 / 22.6 ms by the trench. Check sustained performance in a packaged build and balance in a networked match. Movement changes under development require a fresh playtest when available.

## First pass archive

![Midfield from above the relay approach](Over.png)

Open **/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_TransferCourt** in Unreal. This playable duplicate includes the same always-loaded volcanic art level as the source. The original **Lvl_BRInduction_VolcanicDusk** and project defaults are unchanged. The recovery copy is **/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreTransferCourt**. Both copies share the existing art assets.

## Matched views

| Volcanic Dusk | Transfer Court |
| --- | --- |
| [![Original layout](Before.png)](Before.png) | [![Revised layout](After.png)](After.png) |
| [![Approaching the original platform](Original.png)](Original.png) | [![Approaching the new hub](Hub.png)](Hub.png) |

## Routes and machinery

The court keeps the 105.2 m gate spacing, 70 m width and open central passing lane. The new equipment and traversal routes repeat after a 180° rotation. The existing Red Base is still provisional.

| Area | What changes in play | Full-size views |
| --- | --- | --- |
| Court | Floor conduits connect the hub to both ends and turn toward the equipment. Team-colored housings and directional markings identify the two halves. | [Oblique](Over.png) · [Across midfield](Overall.png) · [Approach](Front.png) |
| Charge ring | The original 17.5 m diameter and 2.5 m rise remain. Sixteen banks of copper windings and ceramic insulation surround the landing. Animated bands frame the ball at (0, 0, 330 cm). | [Ball seat](Crown.png) · [Blue](Blue.png) · [Red](Red.png) |
| Ground cover | Angled 4.88 m transformer banks replace the valve cabinets, shifted about 0.73 m. Two lower 2.44 m generator stations give runners a one-jump landing toward the relays and an alternate line around the hub. | [Transformer](Bank.png) · [Cooling fins](Back.png) |
| Relays | Retained the 9 m decks and 19.2 × 5.4 m ramps. Forked supports, bracing and feeds leave space underneath. Collision now follows the decks through the two former 1 m gaps. The south rail collision ends at the rail. | [Ground](Gantry.png) · [Ramp](Relay.png) · [Passing angle](Deck.png) |
| Thermal trenches | Five wellheads on each side allow jumps across the lethal basin. The outer catwalk gives a continuous route above three return mains. Heat distortion and vapor stay near the lava. The lethal boundary remains at −6 m. | [Wellheads](Trench.png) · [Jump line](Landing.png) · [Catwalk](North.png) |

![Field view of the transformer and the supported relay](Back.png)

![Service route above the melt](Trench.png)

## Assets and lighting

Reviewed the installed kits and owned Fab library. The project already had suitable machinery and materials. No purchase or new pack was needed.

- Reused the Transformer Hall T2 bank, the Modular Sci-Fi Mechanic Base power generator, existing deck and ramp assets, team finishes and Wayfinding lettering.
- Used the core's **M_Kiln_Melt** lava and BasinFX surfaces. Added local lighting, a moving charge material and depth-faded vapor. The global sky and surrounding landscape are unchanged.
- Built fitted coils, supports, radiators, wellheads, cable runs and pipework. Study assets live in `/Game/BombingRun/Induction/TransferCourt`. Solid new meshes use their surfaces for collision. Effects and painted information are nonblocking.

## Verification

**In Play in Editor** a player ran up both ramps and crossed both former gaps, then started directly on each repaired section. The final runs covered 38.7 and 39.5 m. Checks also covered the route underneath, over 24 m along each outer catwalk, cover contact and the hub rim. A single jump reached the hub and low generator in separate tests. A four-jump chain peaked at 10.21 m and landed on a 9 m deck. The central wellhead to its 16 m neighbor was traversed on each side.

The live ball switched to carried on pickup and covered about 52.8 m on a throw toward Blue. Controlled launches tested rebounds at the repaired deck, generator and transformer. A loose ball in lava returned home at (0, 0, 330 cm). Both trenches killed and respawned the player. Projectile-profile traces agreed with visibility hits on the deck, bank, generator, hub, wellhead and both new radiator faces. Individual projectile types still need testing in a match.

**Transformer casing revision** The original views above predate the casing fix. The outdoor banks now reuse the T2 machinery in a separate weather housing. The old recessed wall frame had overlapping faces on its roof and corners. Both replacements have butt-jointed panels with the same 4.88 m landing height. In PIE the player crossed both roofs and stopped against each side and rear. All six projectile-profile checks agreed with visibility hits on the new shells.

**After rebuilding the equipment** all 1,536 player-capsule checks passed across paired ramps, decks, former gaps, catwalks, wellheads and the two transformer roofs. Maximum paired height difference was 0.0003 cm. The check also verified unique study labels, removal of obsolete actors, spawn position, material assignments and collision on 49 solid study mesh actors.

Full Map Check returned zero errors and four warnings in both the recovery copy and the study. The existing warnings concern `PostProcessVolume_0` with zero radius and empty mesh sections on `SM_ApronKept`, `SM_FlankKept` and `SM_ApronTall`.

### Performance and remaining checks

Final local PIE sample at 3494 × 1422, 100 world frame-time readings per position. These short samples include editor overhead.

| View | Median | 95th percentile |
| --- | ---: | ---: |
| Hub approach | 21.7 ms | 25.9 ms |
| Relay deck | 16.1 ms | 18.1 ms |
| Trench catwalk | 21.7 ms | 24.7 ms |

The hub and trench views exceeded a 16.7 ms frame budget in this session. Profile a packaged build before judging 60 fps performance. Networked play, sustained performance and interception balance with the finished Red Base remain unverified. The charge bands run continuously. Ball events could later trigger a short pulse on reset and dim the inner ring during possession.

## Rebuild the study

Open the Transfer Court duplicate, make its persistent level current and stop PIE. The builder replaces the court assemblies and saves the study. To inspect it without rebuilding, run only the import and the last line in Unreal Python.

```python
import runpy
runpy.run_path("C:/Dev/BombingRun/Tools/Art/TransferCourt/transfer.py")["build"]()
print(runpy.run_path("C:/Dev/BombingRun/Tools/Art/TransferCourt/verify.py")["check"]())
```
