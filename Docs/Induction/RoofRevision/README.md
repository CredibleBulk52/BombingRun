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
