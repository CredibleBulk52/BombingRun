# Roof revision (both bases), 2026-12-13

Main map: `/Game/BombingRun/Maps/Lvl_BRInduction_TransferCourt`.
Recovery copy from before this pass: `Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreRoofRevision`.
Scripts: `Tools/Art/RoofRevision/`. Every change was made on Blue and on Red, which is Blue turned 180 degrees.

## What changed

1. **Stack C moved off the centre line.** Stack C is the tallest cooling stack, at 19 m above the roof.
   - It sat at (7400, 0), straight in line with the ball spawn, so a throw from midfield could bank off it onto the roof.
   - It now stands at (8200, 4300) on Blue and (-8200, -4300) on Red. That spot is on the north side of the roof, behind the north tower mass as seen from midfield.
   - The stack mesh, its collider (r 375, top 3900) and its design are unchanged; only its position moved.
2. **The roof paving now covers the whole roof.** The base lengthening (LongCore) rebuilt the paving from an older list of cells, so most of the front roof showed bare blockout tops. That old paving is the dark areas in the "before" overhead.
   - The new paving (`SM_RoofRev_Paving`) was built from the live roof collision. It covers every 1 m cell whose collision top is the 20 m roof.
   - Paving runs under roof plant (stacks, fans, switchgear, exchangers) but not inside walls or parapets.
   - The roof hole frame, the shaft opening and the yard drop stay open.
3. **The service trenches follow the stack.** The two trench stubs to the old centre spot are gone. One branch now runs from the north trench to stack C, and the flanged nozzles follow it (`SM_RoofRev_Trenches`, `SM_RoofRev_Nozzles`).
4. **A new steel edge angle (`Roof_RevEdges`) runs wherever the paving ends.** The old rim (`Roof_DeckEdges`) is hidden but keeps its collision lips.

The old assets (`SM_Long_paving`, `SM_Trenches`, `SM_Nozzles`, `SM_Long_rim`) are untouched. Going back is a mesh swap plus moving the two stack actors.

## Checks

**Ball banking sweep** (`bank_sim.py`, editor sphere traces):
- Setup: 7,560 throws from 24 launch spots around the ball spawn, 2 heights, a fan of aims. Each throw uses the game's throw speed, low gravity (0.35) and ball radius.
- A "bank" means the throw hits a stack's side above the roof and drops onto the roof.

| Stack | Banks before | Banks after |
|---|---|---|
| C | 90 | 3 |
| A | 19 | 19 |
| B | 9 | 9 |
| D | 5 | 5 |
| E | 7 | 7 |

- Red gives identical numbers with the sweep turned 180 degrees.
- Direct throws that land on the roof: 329 before, 376 after.

**Collision and paving:**
- Old stack C spot: traces and a PIE run find nothing left there.
- No other visible mesh sits flush with the new paving (no coplanar surfaces).
- The new paving top is 2 cm above the block tops, and its slab edges are inset from walls.

**PIE** (`pie_roof.py`, quad jump, results in `Saved/RoofRevision/pie_B.json` and `pie_R.json`), the same on both roofs:

| Test | Result |
|---|---|
| Running into stack C | Stops 409 cm from its centre (collider 375 + capsule 34) from both the court side and along the trench |
| Passing it on either side | Clear |
| Running across the old spot | Clear |
| Running across the newly paved front and north strip | Clear |
| Quad jumps on the new paving | Land back on the roof, no drift |
| Ball thrown at stack C | Rebounds toward the court |
| Ball rolled into stack C | Stops against it (x 7802 = 8200 - 375 - 28) |
| Ball dropped on the trench and on the nozzle | Comes to rest on the roof |

## Not changed, still open

- The back half of the roof, added when the base was lengthened, is open paving with no cover between the front plant and the roof hole. See `proposal_overhead.jpg`.
- Stack A (front-left) now gets the most banks at 19 of 7,560. That is about a fifth of what stack C had.
- Not multiplayer-tested.

## Defence pass (2026-12-13, same day)

Back half of each roof (x 10300–14600 in the blue frame) was open paving after the base was lengthened. This pass makes the last 20 m to the roof hole slow and exposed for attackers and gives defenders high ground. Every piece is built once in the blue frame and placed twice: blue, and a red twin turned 180° at (−x, −y) with tags `RedBase` / `RedOf=<label>` and crimson team glow. Build script: `Tools/Art/RoofRevision/roof_cover.py` (`build()` / `clear()`; all actors tagged `RoofCover`, assets in `/Game/BombingRun/Induction/Roof/Cover/`).

| Piece | Blue position | Gameplay job |
|---|---|---|
| Overwatch galleries N/S | x 12450–13850, y ±(1500–2900), deck z 2300 | Defender high ground either side of the hole. Solid 1.1 m front parapet with team light strip faces the court; stairs on the outer side; 2.4 m clearance underneath so the deck doesn't wall off the roof. |
| Transformer skids N/S | x 10450–11050, y ±(1500–2150), to z 2212 | Hard cover at the start of the back half. |
| Blast walls N/S | x 11150–11260, y ±(2700–3700), to z 2187 | Second cover line on the flanks. |
| Cabinets + cable reel | around (10500–11300, ±4300–4500) | Low clutter on the outer lanes. |
| Heat vents N/S | x 11450–12050, y ±(450–1100) | Lethal (BRHazardVolume); a ball carrier who steps in dies and the ball goes home. Leaves three lanes: centre (±450) and both sides. |
| Edge pipe racks | y ±(5110–5290), three runs with step-through gaps | Stops sprinting down the roof edge and keeps rolling balls on the roof. |
| Lamps | gallery corners, warm vent glow | Reads the defensive line at night. |

The last stretch (x 11300–12400) is deliberately open: it's the kill zone under the galleries.

### Checks (both roofs, numbers identical within a few cm)

Play mode (`pie_cover.py` and follow-up runs):
- Walk under gallery: clear, 1568 cm travelled. Stair: reaches deck height 2300 in 2 s. On the deck, running at the parapet stops at x 12496 (parapet + capsule radius).
- Skid stops the player at the tank (steps onto the 3 cm plinth first), blast wall stops at x 11116, edge rack stops at y 5070. The gaps in the racks let a player through to the edge rim.
- Centre lane between the vents: clear.
- Quad jumps on the gallery deck and beside the skid: peak about 1000 cm, land, no drift.
- Vent: a player who walks in dies and respawns at base. A player carrying the ball who walks in dies and the ball returns home (0, 0, 330) within 0.5 s. A ball rolled along the roof at the vent bounces off the 22 cm curb and stays out.
- Balls: rest on the gallery deck (z 2328), skid top (2240) and rack (2180), and stop against the rack instead of rolling off the edge. A ball thrown at the parapet from 8 m clears it and lands on the deck.
- A real throw (left mouse) from the cover field reaches x 13700 at z 2360, over the hole: the back half is still playable with the ball.

Banking sweep (7,560 throws from the court): stack C stays at 3, other stacks unchanged. New pieces take 81 first hits (galleries 33, skids 8, racks 6, walls 4, vents 4, cabinets 1) and direct roof landings drop from 376 to 273. Total arrivals on the back of the roof barely change, because those throws were already landing there; the new pieces mostly catch balls that would have landed anyway.

Geometry: no new visible surfaces within 1998–2008 other than the footings, which sit on the paving. Bounds overlap only with `Kiln_Crown` (the hole surround), and a trace grid confirms none of its surfaces are above z 2001 under the new pieces.

### Open items
- Multiplayer not tested: sightlines from the gallery over the parapet and the vent kill feel need a real match.
- The gallery back edge has no rail (intentional drop-off); the stair landing leads straight to it.
- Old Roof_DeckEdges collision still serves as the edge rim (visuals hidden in the first pass).
