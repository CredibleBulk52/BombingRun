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
