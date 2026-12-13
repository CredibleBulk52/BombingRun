# L4-A Transformer Hall (blue base, behind Gate 01)

First interior pass from the survey roadmap. Scope: room **L4-A** and its immediate thresholds (Gate 01 narthex, the
mouths of the two **L4-B** north links, the east end at the core wall). Nothing outside L4-A was rebuilt.

- Level: `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity` (main map). The shared `Lvl_BRInduction_SpatialArt`
  sublevel was not edited or saved.
- Milestone taken before any change: `/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreTransformerHall`
- New assets: `/Game/BombingRun/Induction/TransformerHall/` (10 baked meshes + `MI_TH_Amber`)
- Outliner folder: `Induction/TransformerHall` (lights in `/Lights`, kit pieces in `/Kit`)
- Script: `Tools/Art/TransformerHall/transformer_hall.py` (stages `carve`, `build`, `revert`; its record is
  `record.json` beside it)

## What was built

**The idea.** The mid hall becomes the base's switch-and-transform hall: a tall ribbed vault over a central runway,
two big transformers sunk into recesses in the south wall, a switchgear wall and a switchroom door on the north side,
and a large core-feed ring on the east end wall as the terminus you walk toward. It reads as infrastructure, not
decoration: every lit element is a fitting or a busbar, every recess holds machinery.

**Large forms**

| Element | What it is |
|---|---|
| Vault | The 8 m flat ceiling is lifted into the unused roof slab from x 5750 to the core wall. A chamfered profile springs from the old ceiling line (z 1200) at both walls, steps out to a lamp shelf (z 1470), rises in a clerestory to a second chamfer and a crown at about **14 m** above the floor. The Gate 01 narthex (x 5300-5750) keeps the old 8 m soffit, so you enter low and the hall opens up. |
| Ribs | Four deep concrete ribs (x 5750, 6850, 7300, 8150) frame the bays: amber slots in the legs, dark plinths, steel nosings. The first rib is a proscenium with the hall name. |
| T1 and T2 recesses | Two machinery bays cut 2.5 m and 4.5 m deep into the south wall, each with a framed surround (chamfered jambs, dropped lintel, lamp slot, blue reveal lines) and a full transformer: plinth, tank with radiator banks, three porcelain high-voltage bushings with brass caps and busbars running up to the vault, conservator tank, railing, cable bundle into a floor trench. |
| Switchgear wall | A 7 m recess in the north wall holding a kit machine wall (repainted in the hall's steels) under a steel truss lintel, lit from its head. |
| Switchroom door | The old service-bay door, now in its own niche with a surround and a blue head line. |
| Core feed ring | On the east end wall: a 7.7 m steel ring with a cobalt rim, 16 radial fins over a glowing orange field and a brass hub, fed by the bus trunks. This is the strongest point of the room and pulls you east toward the goal side. |

**Medium**: bus-duct trunks run the length of the hall along both haunches with brass flanges and a cobalt line,
turning down the end wall into a header over the ring; a suspended induction ring hangs over the crossing in front of
T1; clerestory louvres with an amber band behind them; wall cladding panels in two courses with a steel cornice.

**Small**: floor runway with a dark central strip, inset trim bars and lamp slits; blue route lines that turn north
into the east link; a floor arrow at the junction; threshold sills with dashes at both link mouths; stencilled signs
(TRANSFORMER HALL B, T1, T2, CORE FEED 02, B-02 SWITCHROOM).

**Materials**: concrete and steels from the Induction Surfaces2 set (warm cast concrete on walls, graphite and ink for
recess backs and plinths, light steel for conductors, bone for porcelain and markings, brass for caps and flanges),
the SciFi_Cliff floor plate continuing the exterior ramp's metallic floor, amber (`MI_TH_Amber`) for the team-neutral
industrial identity, blue emissive lines as the team accent.

**Lighting**: no darkening. The old mid-hall and passage lights were hidden and replaced by fixtures that belong to
the architecture: amber rect lights on every lamp shelf, warm wash lights over each transformer, a warm narthex
light, a spine light in the crown, a ring light at the crossing, an orange core glow, blue glows in the recesses and
at the links. Exposure settings were not changed (hybrid lighting baseline).

**Kept from before**: the amber light columns idea (now the rib slots), the door inset (now the switchroom niche),
Gate 01's opening, both link openings, the floor level.

## Collision and gameplay

- **Walls, doors, floor are unchanged for players.** The recesses are visual only: each is sealed at the old wall
  plane by an invisible blocking guard (`TH_Guard_T1`, `TH_Guard_T2`, `TH_Guard_Switchgear`, `TH_Guard_Door`), so
  nobody can walk into the machinery.
- **Only the ceiling moved.** The vault, ribs and conductors use their own mesh as collision. The original blocks
  `Block_261`, `Block_180`, `Block_173`, `Block_192` are hidden with collision off and replaced by split pieces
  (`TH_Block_*`) that keep the rest of each block exactly where it was.
- Decorative meshes (cladding, floor dressing, machinery, kit pieces, signs) have no collision.
- Gate 01 (x 5300, 10 m wide, 8 m high), the west link (x 5800-6800) and the east link (x 8200-8600) have their exact
  original openings.

## Movement settings and the jump reconciliation

The survey assumed default gravity and one jump (0.9 m). The arena actually runs `BP_BRGameMode` with the default
mutators **LowGravity** (gravity × 0.35 = -343 cm/s²), **QuadJump** (4 jumps), **AirControl** (1.0), Instagib and
TeleportDisc. Jump speed is 420, run speed about 660 cm/s. So:

- one jump: feet rise **2.6 m**, 2.4 s in the air, about 16 m covered at a run;
- four chained jumps: feet rise **about 10.3 m** (head about 12.2 m above the floor), about 7.3 s airborne;
- walking off a ledge uses the first jump.

Measured in play: a quad jump in the hall rose **10.2 m** (feet), which matches.

For the hall this means:

- Under the old 8 m ceiling only two chained jumps fitted. Under the new vault the full quad arc fits along the
  centre (checked at the crossing, mid hall and east bay). Near the walls the lamp shelf caps it at about 7.2 m, and
  in the low narthex at about 6.1 m.
- No new standing places were created within reach: everything a quad jump can reach near the walls is either a
  steep chamfer (55°, not walkable), sealed behind a guard, or above the reachable height.

The correction is written into the survey (`../InteriorSurvey/01_Survey_and_Assessment.md`, section 3a, and the
README's finding 5). Two survey conclusions change: the 2 m crawl drop is **climbable** with the mutators on (so the
crawl is effectively two-way), and the 3 m lower spine is worse than reported (every jump bonks). No layout change
was made for either; roadmap items 5, 6 and 7 were not touched.

## Route and quality checks

**Capsule sweeps** (player capsule 34 × 96 cm, editor world, `Tools/Art/TransformerHall/route_check.py`): six routes,
all **clear** with continuous floor at z 400 — Gate 01 to the core wall, Gate 01 to the west link, Gate 01 to the east
link, the south aisle past T1 and T2, the north aisle past the switchgear, and west link to east link through the hall.

**Play test** (PIE, the real `BP_BRCharacter` with all mutators, `pie_walk.py`): the pawn walked each leg with the
forward key and stayed in walking mode at floor height the whole way.

| Leg | Result |
|---|---|
| Gate 01 into the hall to the core wall | pass, 35.6 m, stopped at the end wall |
| Hall into the west link | pass |
| Hall into the east link | pass |
| West link back into the hall | pass (crossed the threshold and 4.7 m into the hall; the script's end mark was set too far) |
| Core wall back out through Gate 01 | pass, 38.8 m, out on the exterior deck |
| South aisle past T1 and T2 | pass, no snag on the recess guards |
| North aisle past the switchgear and door | pass |
| Quad jump at mid hall | rose 10.2 m, landed normally |

**Visual checks**: no z-fighting seen in the capture set (the cladding sits 1-6 cm proud of the block faces; the
floor plates sit 3 cm above the floor and are not coplanar with the old route decks); no clipping of machinery
through the recess walls.

**Frame rate** (PIE in the editor, `r.ScreenPercentage 50` as usual for play tests on this machine, median of 12
samples per view):

| View | Frame | Game thread | GPU |
|---|---|---|---|
| Gate 01 looking into the hall | 8.3 ms (120 fps, the frame cap) | 7.3 ms | 8.1 ms |
| Mid hall looking out to the arena | 8.3 ms (120 fps) | 6.5 ms | 8.3 ms |
| Looking up at the vault | 8.3 ms (120 fps) | 6.7 ms | 8.3 ms |

The hall holds the 120 fps cap in every view. The GPU figure sits right at the cap, so it may include waiting time
and is an upper bound, not a precise cost. I did not measure at full resolution or compare against the old hall.

## Screenshots

All at player eye height (1.7 m), overlays hidden, hybrid lighting baseline.

| Folder | What |
|---|---|
| `before/` | the hall before any change (taken this session, before the carve) |
| `after/` | the finished pass, same cameras |
| `wip1/`, `wip2/` | the two intermediate passes |
| `_before_after_pairs.jpg` | five views side by side, before and after |

Each folder has a `_contact_sheet.jpg`.

Cameras (`Tools/Art/TransformerHall/shots.py`): S20, S21, S22 are the survey's cameras; P1-P7 are new player views:
P1 outside Gate 01 looking in, P2 mid hall looking back to the arena entrance, P3 west end looking deeper into the
base, P4 east end turning north, P5 from the west link back into the hall, P6 looking up at the vault, P7 from the
east link into the hall.

Note on `before/S22`: the first before shot from that camera was motion-blurred and taken at the wrong angle, and a
retake from the milestone map rendered with parts of the level not yet streamed in. The file is therefore the
original survey photo 22 (same camera, same pre-change hall, earlier session).

## How to undo

- Revert in place: in the editor's Python, run
  `runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': ['revert']})`.
  It removes every spawned actor and asset and restores all hidden blocks, art and lights from `record.json`.
- Or open the milestone map, `Lvl_BRInduction_Milestone_PreTransformerHall`, which is the main map as it was.

## Open points for review

- Amber vs blue balance: amber now leads inside the hall, blue stays on route lines, reveals and the links.
- The north links beyond their mouths (L4-B) are untouched and now look plain next to the hall.
- The orange core field is the hottest colour in the room; it could be toned down if it competes with the goal.
- The low-gravity facts above affect the crawl and the receiver bridge; they need a design decision, not art.

---

# Fidelity pass (2026-12-12)

A refinement pass on the same hall: the composition, routes, doors, floor and lighting layout are unchanged. The
goal was to turn the remaining painted blocks into believable equipment, replace the flat orange core disc with a
working energy aperture, and make the room feel maintained and in use, with subtle motion that suits a shooter.

- Milestone taken first: `/Game/BombingRun/Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreHallFidelity`.
  The first pass's meshes stay where they were (`/Game/BombingRun/Induction/TransformerHall/SM_TH_*`) so that map
  still opens correctly; this pass bakes into `/Game/BombingRun/Induction/TransformerHall/Fidelity/` and its
  materials are in `.../TransformerHall/Materials/`. `record_PreHallFidelity.json` is the build record as it was.
- Scripts: `transformer_hall.py` (build stage, re-runnable) and the new `fidelity.py` (materials, lathe and polar
  geometry helpers). Run as before:
  `runpy.run_path('C:/Dev/BombingRun/Tools/Art/TransformerHall/transformer_hall.py', init_globals={'STAGES': ['build']})`.
- The editor was out of the Multi-User session for the whole pass. Nothing was committed or pushed.

## Core feed 02: the energy transfer aperture

The 7.7 m flat disc with 16 painted fins is now a plasma containment aperture on the core wall, built in layers that
give it about 85 cm of real depth:

| Layer (front to back) | What it is | Motion |
|---|---|---|
| Four electrode spokes | graphite arms on the collar with copper tips | static; thin arcs flick from each tip into the plasma for a fraction of a second at random intervals (additive, no light) |
| Static collar | steel ring with a light-steel lip, cobalt edge and 32 bolts | none |
| Containment ring A | carrier ring with eight copper coil packs, each with an amber inset | turns slowly (about 30 s per turn) |
| Containment ring B | inner ring with twelve teeth and six amber insets, forming the chamber wall | turns the other way, slower |
| Two plasma veils | additive layers of swirling filaments | swirl at different speeds and directions |
| Plasma core | opaque turbulent swirl, orange to hot yellow, brighter at the centre | slow continuous swirl and a gentle pulse |
| Back plate and pedestal | dark plate behind the rings; cast pedestal with a hazard band | none |

All the motion is GPU-only material animation (no Blueprint tick, no particles): the plasma is a custom noise shader
working in the aperture's own space, and the rings turn by world-position offset about the aperture centre. The
emissive levels were set so the core reads orange, not white: the first build was overexposed and was toned down
(core gain 4.2 to 1.7, veils to 0.7 and 0.5). The orange core light was moved forward and raised slightly
(110 cd, radius 11 m) so it lights the end wall and floor in a controlled way.

**It does not read as the goal.** The goal is a thin, bright, light-blue ring floating in open space. The aperture is
warm orange, wall-mounted, filled (not a hole), heavily framed by machinery, and sits on a pedestal.

The collector header was raised (z 1385-1445) so the collar sits just under it, with three copper feed straps
dropping onto the collar. The "CORE FEED 02" sign moved up to stay clear of the header.

## Transformers T1 and T2

| Part | Before | Now |
|---|---|---|
| HV bushings | bone cylinders with stacked disc sheds | glazed brown porcelain, turned profile with alternating large and small sheds and drip edges; steel turret and bolted flange; aluminium cap; copper stud and terminal clamp |
| Overhead link | brass bar straight up into the lintel | copper conductors rise from each terminal to a porcelain post insulator hung from the soffit, turn back into a bolted bus duct on the recess back wall; a duct runs under the soffit to the lintel and a **bus riser climbs the vault haunch into the hall's trunking**, so the overhead system visibly feeds the machines |
| Tank | flat painted box with three bands | painted tank with vertical stiffeners, two stiffener rings, a bolted cover flange (bolt rows top and side), a bolted access panel with handle, a rating plate, oil and winding temperature gauges with status lamps |
| Radiators | flat fins | pressed fins with folded edges, headers with end caps, yellow isolating valves; T1 has four cooling fans with shrouds and wire guards, **fans turning** |
| Conservator | plain cylinder | dished ends, level gauge, Buchholz relay with sight glass, silica-gel breather |
| Cable box | ink box | painted box with green/green/amber status lamps and a copper earth strap to the plinth |
| LV bushings | small bone stacks | porcelain with sheds and copper flag terminals |
| Railing | grey | steel posts and mid rail, **yellow top rail**, toe board, a yellow warning placard |

## Switchgear (north recess)

The repainted kit wall read as a flat plate with dark shapes (the repaint had removed its detail). It is replaced by
a six-panel medium-voltage switchgear line-up: louvred tops, doors with mimic diagrams, small live status screens,
indicator lamps (one panel showing a red trip lamp), yellow racking points, handles and ID plates. **Panel 4 is open
for maintenance**: door off, a deep bay with three copper busbars on porcelain stand-offs, a hanging yellow
lock-out tag and an amber beacon blinking on top, lit by a small work light.

## Storytelling and props (all behind the guard planes or flush on walls)

- **Core diagnostics station** on the south wall beside the aperture: a large amber telemetry display (waveform,
  bar graph, header blocks, scanlines, blinking cursor), a smaller cyan display, a lamp row (three green, one amber
  blinking, one red), four breaker switches, a caution plate and a cable gland with a conduit to the floor. 8 cm proud
  at most.
- **T2 maintenance terminal** (kit `SM_COMPUTER_01`, repainted) with a live cyan diagnostic screen, and a hydraulic
  jack (kit `SM_JACK_BODY`) parked on the other side of the plinth.
- **T1**: a cable junction box on the recess back wall and a power cabinet beside the radiator (kit pieces,
  repainted).
- **Floor inspection hatches** at T1 and at the diagnostics station: hinged steel plates with bolts and a yellow
  lift handle, 1 cm proud, no collision.

## Materials

New instances, each told apart by colour, roughness and metalness rather than added noise or dirt:

| Material | Use |
|---|---|
| Glazed porcelain (dark brown, low roughness) | every insulator |
| Copper, dark copper | conductors, terminals, coil packs, earth straps, busbars |
| Aluminium | caps, bolts, plates, duct straps |
| Tank paint, light paint (semi-gloss, no detail pattern) | transformer tanks, radiators, switchgear, ducts |
| Safety yellow, rubber | rails, valves, tags, handles |
| Dial face, silica gel, kit glass | gauges, breather, sight glass |

Brass is gone from the conductors (the trunking straps are aluminium, the header strip copper). The concrete,
graphite, ink and steels of the first pass are unchanged. The tank paint initially showed the surface material's
cross-shaped detail pattern; detail was turned off for the painted metals.

Animated materials: `M_TH_Plasma`, `M_TH_PlasmaVeil`, `M_TH_Rotor` (rings, fans), `M_TH_Screen` (displays),
`M_TH_Signal` / `M_TH_SignalAdd` (steady and blinking lamps, arcs).

## Checks

**Route sweeps** (`route_check.py`, capsule 34 × 96 cm): all **8 routes clear** with floor at z 400 — the six from the
first pass plus two new ones: along the east wall 1 m in front of the aperture, and past the diagnostics station.
Jump columns give the same results as the first pass (full quad arc on the centre line and in front of the aperture;
capped by the vault shelf near the walls).

**Collision**: the aperture has its own mesh collision. It stands about 25 cm further out than the old disc at the
electrode spokes, but the spokes start 2.1 m above the floor. At body height the collar stands 76 cm off the wall
(the old disc 62 cm) and now comes down to 0.9 m above the floor, with the 58 cm pedestal below it. The east-wall
sweep and walk 1 m out from the wall pass cleanly. The new bus risers on the haunches collide (they are within quad-jump reach). Everything else added is
decorative with no collision, and all of it is either behind the recess guards or within 8 cm of a wall or floor.

**Play test** (PIE, `pie_walk.py`, now 8 legs): all legs walked in walking mode at floor height. The west-link
return leg again reports "fail" only because its end mark is set too far; the pawn crossed into the hall (y 1227).
The new leg along the east wall past the aperture ran from y 1000 out through the east link without a snag.

**Frame rate** (PIE, `r.ScreenPercentage 50`, three samples per view, editor at the 120 fps cap):

| View | Frame | Game thread | GPU |
|---|---|---|---|
| Facing the aperture | 8.3 ms | 7.5-8.1 ms | 8.4-9.1 ms |
| Facing Gate 01 | 8.3 ms | 6.5-7.8 ms | 8.4-8.6 ms |
| At T1 | 8.3 ms | 6.5-6.9 ms | 8.0-8.6 ms |
| At the switchgear | 8.3 ms | 6.8-7.3 ms | 8.4-8.7 ms |

Still 120 fps everywhere. GPU is up by roughly 0.3-0.8 ms against the first pass (8.1-8.3 ms), mostly when the
aperture fills the view (two additive layers over a large area). These are upper bounds at the frame cap, not a
precise cost; full resolution was not measured.

**Z-fighting and clipping**: checked in the review captures. Two near-coplanar pairs found in code review were
separated (a copper strap 2 mm over the plinth, the diagnostic screens 2 mm over their bezels). In the first build the
aperture's plasma disc sat behind the 3 cm wall cladding and was hidden; the whole aperture was moved 4 cm off the
wall. No machinery clips the recess walls.

## Screenshots (fidelity pass)

Same cameras as before plus six detail views, all at player eye height (1.7 m) from the hall floor.

| Folder | What |
|---|---|
| `fidelity_before/` | the hall at the start of this pass |
| `fidelity_after/` | the finished pass |
| `fidelity_wip1/` - `fidelity_wip3/` | review builds (overbright plasma, flat switchgear, closed maintenance bay) |
| `_fidelity_before_after_pairs.jpg` | nine views side by side |

New cameras: F1 the aperture head-on, F2 the aperture from the south-east, F3 T1, F4 T2, F5 the switchgear, F6 T1's
bushings and overhead link looking up.

## How to undo the fidelity pass

- Open `Lvl_BRInduction_Milestone_PreHallFidelity` (the main map as it was before this pass); or
- copy `record_PreHallFidelity.json` over `record.json`, check out the previous `transformer_hall.py` from Git and run
  the build stage.

## Open points

- The aperture is the brightest thing in the east end. If it pulls too much attention in play, the plasma gain is
  one number per layer in `fidelity.py`.
- The fans and rings turn at fixed speeds; they could slow or stop to show the reactor state if gameplay ever wants
  that (it would need a material parameter collection or a small Blueprint).
- The north links (L4-B) still look plain next to the hall.
