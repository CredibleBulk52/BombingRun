# Links + Pump Hall: fidelity pass 2

Milestone before this pass: `Induction_Milestones/Lvl_BRInduction_Milestone_PrePumpHallFidelity2`.
Scripts: `Tools/Art/PumpHall/fidelity2.py` (exec'd by `pump_hall.py`), cameras in `fidelity2_shots.py`.
Transformer sparks: `Tools/Art/TransformerHall/sparks.py`.

| Folder | Contents |
|---|---|
| `before/` | B1-B4, C1-C5, D1-D3, R1-R3, T1-T2 from the milestone |
| `after/` | the same cameras after the pass, plus N1-N5 (new work only). Images are wider (3479 vs 2776) because the viewport was resized, so the framing differs slightly |
| `sparks/` | arcs and sparks forced on for the capture; `_debug/` holds test frames from the arc debugging |

## What changed
- **Architecture:** chamfered haunches at the wall-to-ceiling line; framed portals (jambs, chamfered header, sign panel) at both links and the ramp; recessed equipment bays carved into the link walls; three south-wall niches (maintenance, diagnostic, spares); layered walls; coffered ceiling bays with steel I-beams; ribbed link soffits.
- **Equipment:** pumps (anchors, Y-strainer, check valve, gate valve with actuator, U-bolts, seal flush, conduit, guard); exchanger (davits, vents and drains, thermowells, sight glass); valve gallery (actuators, tag plates); kit crates and a diagnostic station; tool cabinet, gas bottles, pallet, spare motor and hose reel off the routes. The checkerboard grille bay floors are covered with a kit floor surface.
- **Ramp shaft to L0:** raking walls, chamfer panels, coolant mains on brackets, a cable tray, a sloped soffit with ribs, a framed lintel (the two black corner blobs are gone), an "L0 COOLANT EXCHANGE" sign, tread plates, teal lane lines and chevrons, and blue-to-teal descent lights. The ramp's geometry, width and slope are unchanged, and nothing was built past y=2500.
- **Lighting destinations:** a teal portal at the ramp, cove light in the niches, lit link bays, and a teal spot at the foot of the ramp.

## Collision note
The portal jambs collide. They project 30 cm from the south wall, the same depth as the old pilasters. Four of them stand in new places: x 6800-6900, 7800-7900, 8100-8200 and 8600-8700. The south walk still passes.

## Checks
- **Route sweep:** all 12 routes clear (three are new: jamb skim and two niche fronts). The ramp is clear at its centre and both edges.
- **Jumps:** C1-C3 908; all others 608.
- **PIE walk:** 7 of 7 legs pass, including down the ramp to L0 and back up. Quad jumps: 907 in the hall, 608 and 607 under the link soffits.

## Transformer sparks
Four intermittent arc events, two on each transformer, between adjacent HV bushing clamps. Each event is a jittering arc ribbon, a 48-streak spark shower that falls to the tank lid, and a small unshadowed flicker light. About 55% of time slots fire, each for about 0.28 s.
- **Cost:** 4 arc meshes (80 triangles each), 4 spark meshes (192 triangles each), 4 point lights with no shadows and a light function. The arc material is additive and unlit: 332 vertex-shader and 156 pixel-shader instructions. No ticking actors or Niagara.
- **Bug fixed:** the spark mesh had been built with zero triangles, because every quad was degenerate.
