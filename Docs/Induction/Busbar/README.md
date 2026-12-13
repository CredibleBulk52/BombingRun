# Basin busbar run (mock-up, Blue only), 2026-12-13

This replaces the pink "confined current" tubes in the basin under the core. Main map: `Lvl_BRInduction_TransferCourt`. Script: `Tools/Art/Busbar/build.py`, using `bake()`, `place()` and `restore()`.

## Idea

The collectors under the grates turn the melt's heat into current, and the current runs into the Induction core that the goal sits on.

- **Collector bars.** Seven copper collector bars cross the basin under the grates where the old tubes were. Each one taps into one phase of the spine through a bolted copper tee.
- **Spine.** The spine has three phases. Each phase is four copper laminations, 150 cm tall, with:
  - spacer clamps every 2.6 m;
  - six support frames (refractory piers, an I-beam and porcelain post insulators);
  - two expansion joints with sagging flexible leaves.
- **Riser.** At the core the laminations bend up and back into three porcelain wall bushings. The bushings sit on a terminal housing bolted to the core's west face, with an inspection hatch, louvres, cable glands and an earth bar.
- **Copper material (`M_BR_BusCopper`).** The copper is polished on the climb. Close to the melt it shows heat tempering, then a dark oxide (by world height).

## Gameplay

- The pit hazard (`Blue_GoalRoomPit`) spans z -1300 to -1000.
- **`Basin_Busbar_Low`** (spine, supports and collectors) stays under -1000 and has collision, so anything that touches it is already inside the hazard.
- **`Basin_Busbar_Riser`** (the climb and the housing) is above the kill plane and has no collision. Nothing can rest on it and escape the pit.
- **Checked in play:**
  - A loose ball dropped onto the spine, a clamp, a collector bar and the riser returned home every time.
  - A player dropped onto the spine died and respawned.
- **Not caused by this pass:** a ball dropped at (12695, 0) lands on a ledge of the core itself (`Z1_Dynamo`, z about -600) and stays there.

## Mock-up limits

- The old tubes are only hidden: the `Feed_*` slots on `LC_heat` and `Kiln_Basin` use `M_BR_Hidden`. The old mesh still holds them. `restore()` brings them back.
- The Red base is not done yet. `place(red=True)` mirrors it once the design is approved.
- There is no movement yet.
- Triangles: 91.5k on Low and 32.3k on Riser (no Nanite, no LODs).
