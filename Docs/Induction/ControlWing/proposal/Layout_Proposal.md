# Z3 control wing: layout proposal

Plans: `plan_existing.png` (today) and `plan_proposed.png` (changes A to D). They are drawn from the survey's collision scan. Nothing in Z3 has changed since the survey. Coordinates are world cm: +4 m level floor z 400, today's ceiling z 1200.

Safety copy: `Induction_Milestones/Lvl_BRInduction_Milestone_PreControlWing`.

## What is there now

| Space | Extent | Notes |
|---|---|---|
| S, winding hall (switchback) | x 38-53 m, y -21 to -10 m | Two parallel 4 m corridors, each 4 m tall, separated by a 3 m wall. The tower ramp arrives in the south corridor. You walk west, U-turn, then east to door D4. The level marks it `Blue_Route_WindingHall`. |
| L4-D, upper hall | x 53-68 m, y -19 to -9 m | 15 x 10 m, 8 m tall. The L9 landing (+9 m) and stair run along the south side, leaving a 4.8 m-high pocket under them. That pocket is a head-bump trap when you quad jump. |
| L4-E, upper entry | x 68-87 m | Irregular. A 1 m wall stub (x 78-79 m) splits off a "jog" pocket in the south-east that leads to the core gallery portal (x 87-88 m, y -25 to -15 m). |
| L4-F, pad shaft | x 68-78 m, y -31 to -21 m | Open to the sky, 16 m of bare wall. It is open on its north side to L4-E. |

**Jump pad** `Blue_Pad_ShaftToRoof`: at (7300, -2600). Target +11 m x and +15.4 m z (the roof edge east of the shaft); arc height 3 m.
- The flight is a fixed parabola. It doesn't depend on gravity: about 72% of its time is spent climbing.
- The player crosses the shaft's east wall line (x 78 m) at about z 20.8 m. That is less than a metre above the wall top, and a start from the pad's east edge already brushes it.
- **Rule for this pass:** no new collision anywhere in the shaft or on its east wall top. Wall art stays flush, within 10 cm. I will re-measure the launch in PIE before and after to confirm nothing changed.

## Changes that need your approval

**A. Open the winding hall into one entrance hall.** I need to know which option you want:
- **A(a), visual only (no gameplay change):** keep the U-turn path. Replace the solid divider with an open steel frame and glazed screen (collision kept), and make the two corridors read as one hall with one ceiling. The only change is that you can see through the divider.
- **A(b), half-open:** cut the east 4 m of the divider. The walk from the ramp top to D4 drops from about 27 m to about 19 m, saving about 1.3 s at run speed. It also opens a short sightline from the ramp top to D4.
- **A(c), fully open:** remove the divider and raise the ceiling to the hall's 8 m. You walk straight from the ramp to D4, about 12 m, saving about 2.5 s. This makes the upper route noticeably faster, which affects defence timing. It also needs that part of the exterior shell, which is outside the survey scan; I would measure it before cutting.

If by "winding hallway" you meant the jog in L4-E by the pad, that is item B.

**B. Merge the jog into L4-E.** Remove the 1 m wall stub. L4-E becomes one 19 x 16 m operations hall, with the pad shaft at its south-west and the core portal at its east. The route to the core cuts the corner, saving about 2 m. There is a new diagonal sightline from the pad base to the gallery portal.

**C. Raised ceiling bays.** Lift two ceiling bays from 8 m to 11 m into the solid roof slab, one each in L4-D and L4-E, framed by bulkheads at the old ceiling line. Under the bays, a quad jump stops at 9.1 m (feet) instead of 6.1 m. That matches the pump hall's coffered bays. The roof surface above stays untouched.

**D. Server room under the L9 landing.** Enclose the 6.7 x 2.8 m pocket under the landing behind a glazed server-rack screen, with no access. This removes the head-bump trap. L4-D loses about 19 m² of floor that only a few players use. The stair and landing route is unchanged.

**Not proposed:** a real window into the core. That is roadmap item 7, which is off the table. Instead I will build a monitoring wall with camera views of the core. Live, low-resolution camera feeds are possible; see the cost note below.

## What I'll build without changing gameplay (once I have the editor)

- **Architecture:**
  - layered walls with chamfered wall-to-ceiling transitions
  - shallow console and cabinet bays cut into wall faces, with guards at the old wall plane, the same method as the pump hall, so collision stays the same
  - bulkhead frames at D4, at the L4-D to L4-E boundary, and at the core portal on our side
  - a lower, darker soffit band at the room edges, as visual-only geometry above 10 m
- **Character:** it should feel like a calm control room, not a machine hall. Graphite and bone surfaces, ink-black glazing, cool white task light, and teal and blue status colours. The amber of the transformer hall and the coolant teal of Codex's area appear only as small status cues tied to those systems.
- **Equipment:** mainly whole kit assets from the Modular Sci-fi Mechanic Base pack.
  - consoles (COMPUTER_01/02, ELEVATOR_CONSOLE_01)
  - wall display and panel modules (WALL_08_DISPLAY, WALL_07/09-13)
  - ceiling modules (CEILING_01 to 09) for the raised bays
  - electric cabinets (ELECTRIC_BOX open and closed)
  - cable mass and cable trays, scanners, light brackets
  - with SciFi Cliff details and lights, and the BC vent and lamps
  - The doors use MB door leaves and frames, repainted Graphite.
- **Core displays:** one display material driven by a single Material Parameter Collection (`MPC_CoreState`), with Containment, CoreTemp, CoolantPressure, Output, Alert and ScorePulse. Every screen in the wing reads from it. A later game-code hook can then flash an alert or a score pulse on all screens with one call. I'll document the hook.
- **Automatic doors** at D4 and on the L4-D side of the L9 hatch.
  - Sliding leaves on tracks, with sensor heads, actuators and status lamps.
  - They open early: triggers about 6 m out, opening in about 0.25 s.
  - The leaves have no collision, so they can never block a player or the ball.
- **Pad shaft as a vertical transfer shaft:**
  - accelerator coil frames set flush into the walls at intervals
  - corner guide rails and vertical light strips that run up toward the sky opening
  - shaft signage
  - a launch platform ring around the pad, flush with the floor (the pad's glow disc stays visible)
  - all visual only, with nothing inside the flight path
- **Core portal:** I'll frame it only on our side of the threshold, up to x 86.5 m. Codex's goal chamber work owns the far side. The frame's depth and header height need to match whatever Codex builds there.

## Cost notes

All new art has no collision. Lights are a handful of unshadowed points and rects. Live camera feeds on the monitoring wall would each cost a scene capture; at 256 px and about 4 updates per second, two feeds are cheap. If performance is tight, I'll use static captures instead.
