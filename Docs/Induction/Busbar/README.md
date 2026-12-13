# Basin busbar run, both bases, 2026-12-13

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

## Finish pass (approved design, 2026-12-13)

- **Spine.** Each phase now has six laminations and is 180 cm tall, so it reads from the gallery. The spine centre is at -1110, and its top and clamps stay under -1000.
- **Bushings.** Each core bushing now has a larger flange and an aluminium grading ring.
- **Housing.** A team-coloured lamp sits under each bushing, with a lamp strip under the roof cap, two gauges, and hazard chevrons on the plinth.
- **Red base.** `place(red=True)` builds Red with yaw 180 and the `Red_` prefix, using red lamps and the Red oxide.
- **Checked in play on both bases.** A ball dropped on the spine, a clamp, a collector and the riser goes home every time. A player dropped on the Red spine dies and respawns.
- **Triangles.** 107.5k on Low and 47.8k on Riser for each base, with no Nanite and no LODs. Performance has not been measured. Multiplayer has not been tested.
- **Old tubes.** They are only hidden, with the `Feed_*` slots set to `M_BR_Hidden`. `restore()` and `restore(red=True)` bring them back.
- **Movement.** There is none yet.
