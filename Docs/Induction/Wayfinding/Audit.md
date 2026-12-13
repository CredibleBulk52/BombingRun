# Blue base wayfinding audit

13 December 2026, working map `Lvl_BRInduction_BlueFidelity`. The audit itself was read-only; the fixes came afterwards and are summarised in [After the wayfinding pass](#after-the-wayfinding-pass) at the end.

- [Plan view](Plan.svg): every route cue numbered, now showing the state after the pass, plus the new signs and chevrons.
- [Screenshots](shots/): twelve player-height views (W01 to W12). The editor camera was put back afterwards.
- [Standard](Standard.md): the approved single style (it began as the draft convention).

## How this was checked

- I scanned every actor in the map for text labels, decals, arrows, chevrons, stripes and route markers: 426 candidates out of 1,881 actors. I then read the build scripts that bake arrows into meshes (floor arrows and chevrons are geometry, not separate actors).
- **Direction rule.** A text sign is read from the side it faces. For a reader, `>` means "to my right". I worked out each arrow's direction in the world and compared it with the route graph: doors D1 to D4, Gate 01, the spine, the stairs and ramps, the side entry, the core gallery portal, the crawl, and the goal chamber with its bridge.
- Where I could, I confirmed it in a screenshot. Items I couldn't see in a screenshot are marked "check in Play".
- **Owners:** "mine" means built by my scripts under `Tools/Art` (TransformerHall, PumpHall, ControlWing). "Codex" means the `CX_`, `Z3_`, `Z1_` and `LC_` actors. "Gameplay" means the stage-1 blockout markers.

## Route cues

Verdicts: **OK** right · **WRONG** wrong or misleading · **CHECK** right idea, but needs moving, renaming or a look in Play · **N/A** not a route cue.

| # | Where (zone, x/y/z cm) | What | Owner (script) | Points (world) | Leads to | Verdict |
|---|---|---|---|---|---|---|
| 1 | L4-A east end, 8300..8560, 1400, 404 | Bone floor block arrow at the end of the tread strip | mine (`TransformerHall/transformer_hall.py` floor()) | east, +x | straight into the containment unit (a wall). The route turns north into the east link. Its own code comment says "north-pointing". W01 | **WRONG** |
| 2 | L4-A, runway lines at y 1150 / 1650 | Blue glow floor lines that turn north | mine (same) | north | the east link to the pump hall, correct | OK |
| 3 | L4-A end wall, 8594, 1400, 1520 | `CORE FEED  02` over the containment unit | mine (`TH_Mark_Core`) | none | a dead end, but it uses the word CORE, which players read as "goal this way" | **WRONG** |
| 4 | L4-A west end, 5795, 1400, 1268 | `TRANSFORMER HALL  B` | mine (`TH_Mark_Hall`) | faces east, so it is read when leaving | room name, 8.7 m above the floor and turned away from players coming in | CHECK |
| 5 | L4-C east end wall, 10290, 4000, 680..800 | Two glowing chevrons `<<` under `PUMP HALL` | mine (`PumpHall/pump_hall.py` end_wall()) | south (left as you face it) | the dead-end wall. The core access is 11 to 14 m back the way you came. It is the brightest cue in the hall, seen straight ahead from D3. W02, W10 | **WRONG** |
| 6 | L4-C south wall, 9750, 3541, 1049 | `CORE ACCESS  N-2  <` | mine (`PH_Mark_Core`) | west | the side entry at x 8900..9200, correct, but mounted 6.5 m up | CHECK (height) |
| 7 | L4-C side entry, 9050, 3590..3770, 400 | Three amber floor chevrons and a hazard sill | mine (pump_hall.py side_portal()) | south, into the opening | the side entry and the goal chamber. W03 | OK |
| 7b | side-entry jambs | Amber triangles pointing up, six per jamb | mine (same) | up | nothing. They read as extra arrows next to #7 | N/A, remove or restyle |
| 8 | L0-D / PH ramp, 7550, 2500..3500 | Teal chevrons on the ramp, pointing downhill | mine (`PumpHall/fidelity2.py`) | south, down | the lower spine, correct | OK, but teal also means "pump hall" in #11 |
| 9 | L4-B links, 6300 / 8400, 3562, 1150 | `B-1  BUSBAR CROSSING`, `B-2` | mine (`PH_Mark_LinkW/E`) | none | room codes with no destination. `B-1/B-2` clash with the survey's crawl IDs `B-A/B-B` and the exterior bridge `B1` | CHECK (naming) |
| 10 | L0-C T-junction, 7163, 0, 362 | `<   SUMP   /   PUMP HALL   >` with amber and teal floor lines | Codex (`CX_JunctionSign`) | sump south, pump hall north | both correct. This is the best example in the base. W04 | OK |
| 11 | L0-C, 7774, 373, 143 | `PUMP HALL  >` | Codex (`CX_NorthSign`) | north | north stair, correct | OK |
| 12 | L0-C, 7774, -385, 143 | `<  SUMP` | Codex (`CX_SouthSign`) | south | crawl drop, correct | OK |
| 13 | L0-C south end, 7540, -2987, 148 | `SUMP  >` on a teal panel | Codex (`CX_DropSign`) | east | the 2 m drop into the crawl, correct. W11 | OK |
| 14 | L0-A, 5635, 0, 763 | `D1  /  COURT` | Codex (`CX_ExitSign`) | faces the way out | exit, correct | OK |
| 15 | L0-B foyer pier, 6298 / 6602, 0, 311 | `R  /  02`, front and back | Codex (`CX_PierSign`) | none | an equipment code, but it is the biggest sign you see coming in at D1 and it looks like a route sign. W12 | CHECK |
| 16 | Z3 switchback west end, 3813, -1794, 575 | `03  /  OPS  >` | Codex (`Z3_ID22`) | south, right as you walk west | the route turns north (left) there, to D4 | **WRONG** (check in Play) |
| 17 | Z3 switchback, 3813, -1300, 575 | `D4  /  ACCESS` | Codex (`Z3_ID23`) | faces east | only seen while walking away from D4 | N/A |
| 18 | L4-D/E, 6808, -2000, 627 | `L9` / `<  SERVICE` | Codex (`Z3_ID18/19`) | north | the L9 stair runs west along the south side; the arrow seems to point away from it | CHECK in Play |
| 19 | L4-E portal GW-1, 8559, -2000, 1074 | `CORE   GALLERY` | Codex (`Z3_ID14`) | none | the goal chamber's west gallery, correct, but 6.7 m up and outside the view from the jog. W08 | CHECK (height) |
| 20 | D4 inside, 5417, -1230, 943..1006 | `OPERATIONS` / `03  /  SYSTEM CONTROL` | Codex (`Z3_ID15/16`) | faces east, so read when leaving | room name; nothing tells you where the core is when you come in at D4. W07 | CHECK |
| 21 | L4-F pad shaft, 7300, -3091, 520..572 | `VT  01` / `ROOF  TRANSFER` | Codex (`Z3_ID20/21`) | none | the jump pad, correct | OK |
| 22 | GC west wall, 9681, 0, 1320 | `CORE  /  02` | Codex (`Z1_West`) | faces into the chamber | goal-room name, 13 m up | CHECK |
| 23 | GC far wall, 12249, -2520..2510 | `02`, `TEST CELL`, `INDUCTION`, `CATCHER / 02` | earlier pass (`Induction/Catcher`), 5 of 8 hidden | none | goal-room names that differ from #22 | CHECK (naming) |
| 24 | L4 / L0 routes | Blue glow bars `Blue_Route_*` (12 per team) and `Blue_Banner_*` | Gameplay (stage-1 markers) | along routes | blockout route bars that are still visible (e.g. overhead along L4-C at z 1070..1130, along the spine at z 230..270). They add a third line language | CHECK |
| 25 | Z3 floor | Teal and light floor lane stripes, the cyan chevron on the launch pad | Codex (`Z3Operations/operations.py`) | along the corridors | D4, the gallery portal and the pad, correct | OK; the teal means something different from #10 and #11 |
| 26 | Z3 control room screens | `PUMP HALL`, `TRANSFORMERS`, `COOLANT`, `CONTAINMENT`, `THERMAL`, `GRID LOAD` | Codex (`Z3_ID02..07`) | none | monitor captions that use destination names | N/A, but they read like signs |
| 27 | Pump hall pipes | Flow arrows on the pump header and valve gallery | mine (pump_hall.py, fidelity2.py) | along the pipes | equipment detail | N/A |
| — | Control wing | 11 older `CW_Mark_*` labels | mine (`ControlWing/control_wing.py`) | — | already hidden; Codex's `Z3_ID*` labels replaced them | N/A, delete later |
| — | Exterior | `GATE 01` (`Induction_UpperGateMark`), `BLUE GOAL`, team chevrons on the court and deck pointing at each gate (`court_pass.py`), `B1` pier marks | mine and earlier passes | towards the gates | correct | OK |

## Problems by zone

**L4-A Transformer hall (mine)**
- The floor arrow (#1) points into the containment unit. It should turn north with the runway lines, or be removed, because the lines already do the job.
- `CORE FEED 02` (#3) puts the word CORE on a dead end. The name sign (#4) faces the wrong way and is far too high. Coming in through Gate 01, nothing says which way the core is.

**L4-C Pump hall (mine)**
- The end-wall chevrons (#5) are the brightest thing in the hall and point at a dead end. This is the complaint you raised.
- The real core-access sign (#6) is correct but sits 6.5 m up, so you don't notice it while running.
- The jamb triangles (#7b) add another arrow shape that points nowhere.
- From D3, nothing names the side entry or the core at eye level.

**L4-B links (mine)**
- `B-1 / B-2` are equipment codes and name no destination. They also clash with the survey's B-A / B-B crawl IDs.

**L0 lower level (Codex)**
- These directions are right and are the model to copy: a short destination word, an arrow on the correct side, a matching floor-line colour, and eye height.
- The one weakness is the `R / 02` pier sign (#15). It is the first and biggest sign at D1 but is only an equipment code. Inbound at D1 there is no `CORE` sign.

**Z3 control wing (Codex)**
- At the west end of the switchback, `03 / OPS >` (#16) points the opposite way to the turn.
- `< SERVICE` (#18) needs checking in Play.
- The core-gallery sign (#19) is high and out of view.
- The D4 signs (#20) are read only when leaving.
- The control-room screens (#26) use destination names (PUMP HALL, TRANSFORMERS) that read like signs.

**Goal chamber (Codex and earlier passes)**
- The chamber goes by six names: CORE / 02, INDUCTION, TEST CELL, CATCHER / 02, C-02, BLUE GOAL.
- Nothing marks the 1.25 m bridge, which is the only walking route to the receiver, or the goal stairs.

**Whole base**
- The same codes mean different things. `02` is used for the base, a riser, the core and a bay. `B` is used for the transformer hall, the busbar links, a bridge and the crawl.
- The stage-1 blue route bars (#24) are still visible alongside the newer floor lines.

## Junctions and doors with no sign

These are the dashed circles on the plan.

| Junction | What a player needs to know there |
|---|---|
| D1 inbound (L0-A/B) | core via the spine and crawl, or via the north stair to the pump hall |
| Gate 01 inbound (L4-A) | core via the east link, then the pump hall side entry |
| D3 inbound (L4-C) | core access on the south (left-hand) wall at x 89-92 m; today the strongest cue points players past it to the dead end |
| D4 inbound (Z3) | core gallery via L4-D and L4-E; L9 service stair; roof via the pad |
| L4-A east end, the turn north | east link, pump hall, core |
| L4-B west link (6300, 2050) | pump hall / core, back to the transformer hall |
| Top of the L0 stair into the pump hall | core (east), D3 (west) |
| Crawl ramps (B-A) and crawl mouth (B-B) | which ramp reaches the core; the west ramp is a dead end. Zone Z5, pending Codex's pass |
| Side-entry and west-gallery arrivals in the goal chamber | receiver bridge (east gallery, y 0), goal stairs, way out |
| The bridge to the receiver deck (11700..11900, 0) | the only walking route to the goal |
| Goal stairs north and south (GC-C) | up to the galleries / down to the floor ring |
| Every exit, for defenders leaving the base | only D1 has an exit sign |

## Styles in use today

| Element | Variants found |
|---|---|
| Arrow glyphs | `<` and `>` typed in text (CX, Z3, PH); a glowing double-chevron panel (PH end wall); a bone block arrow on the floor (TH); amber floor chevrons (PH portal); teal ramp chevrons (PH); amber triangles on jambs (PH); a cyan chevron on the pad (Z3); team chevrons outside (court) |
| Floor line colours | blue glow (TH runway, CX foyer outline, stage-1 bars), amber (CX to the sump, PH portal), teal (CX to the pump hall, Z3 lanes, PH ramp), light grey (Z3) |
| Text colour | white (CX, Z3, Z1); bone 202/221/220 (TH, PH, CW); dark grey (Catcher) |
| Text size | 3 to 420 cm world size; direction signs alone range from 13 to 64 cm |
| Mounting height above the local floor | CX 1.4 to 3.8 m; Z3 1.7 to 6.7 m; PH 6.5 to 7.5 m; TH 8.7 m; goal chamber up to 14 m |
| Sign backing | teal or dark panels (CX), screens (Z3), bare wall (TH, PH), glow panel (PH end wall) |
| Names | survey IDs (L0, L9, Z3), equipment codes (R/02, B-1, N-2, GW-1, VT 01, DB/03, S3), room names (PUMP HALL, SUMP, CORE GALLERY) |

## Fix list

| Priority | Fix | Owner |
|---|---|---|
| 1 | Remove or re-aim the transformer hall floor arrow (#1) | mine, transformer_hall.py |
| 1 | Replace the pump hall end-wall chevrons (#5) with a dead-end-safe panel: room name plus `CORE  ◀` pointing back west along the hall, or no arrow at all | mine, pump_hall.py |
| 1 | Fix `03 / OPS >` (#16) after checking it in Play | Codex |
| 2 | Rename `CORE FEED 02` (#3) so that CORE only ever means the goal, e.g. `CONTAINMENT  02` | mine |
| 2 | Add eye-height signs inbound at D1, Gate 01, D3 and D4, and at the L4-A turn, the B-1 link and the L0 stair top | mine (L4-A/B/C); Codex (L0, Z3) |
| 2 | Lower or repeat the core-access (#6) and core-gallery (#19) signs at eye height | mine (#6); Codex (#19) |
| 2 | Mark the receiver bridge and the goal stairs | Codex (goal chamber) |
| 3 | One floor-line colour language; retire or hide the stage-1 `Blue_Route_*` bars (keep the team banners) | gameplay markers; each area's owner |
| 3 | One name for the goal chamber; tidy the clashing codes (`02`, `B`) | all |
| 3 | Remove the jamb triangles (#7b); delete the 11 hidden `CW_Mark_*` labels | mine |
| 3 | Restyle the control-room captions (#26) and the `R / 02` sign (#15) as equipment labels so they don't read as signs | Codex |

## Limits of this audit

- Direction checks for #16 and #18 come from the sign transforms. The shot cameras didn't catch those signs, so look at them in Play.
- It does not check sightlines while moving at speed, or what Red's base looks like (the stage-1 markers are mirrored there).
- Text fonts were not compared; all signs use TextRender components.

## After the wayfinding pass

Applied the same day by `Tools/Art/Wayfinding/wayfinding.py` (stages `kit`, `rebake`, `place`, `verify`; `revert` undoes it from `record.json`). Screenshots `S01`, `S05`–`S07`, `S09` and `S10` show new signs square-on, and `A03`–`A11` show the floor chevrons. The four south-facing signs (Gate 01, D3, D4 and the crawl mouth) don't show in the editor's screenshot capture from a distance, though they render up close. You checked them in Play on 13 December and they show there, so their screenshots were left out.

**Fixed at the source** (a rebuild won't bring them back):
- #1 the transformer hall floor arrow is gone (SM_TH_Floor rebuilt);
- #5 the pump hall end-wall chevrons are gone (SM_PH_Finishes rebuilt);
- #3 now reads `CONTAINMENT  02`, and the diagnostic label `CONTAINMENT  02   FIELD MONITOR`.

**Placed:** ten eye-height signs (dark panel, amber rule, room line, `CORE`, amber chevron):
- the four inbound doors: D1, Gate 01, D3 and D4;
- the transformer hall's east end;
- the side entry, which replaces #6 at 6.5 m;
- the switchback, which replaces #16 (its arrow pointed the wrong way);
- the GW-1 portal;
- the sump's crawl stairs and crawl mouth, which replace Codex's typed `CORE   >` and `<  CORE`.

There are also four amber chevron sets: the transformer hall turn, the top of the L0 stair, the B-1 arrival, and the bridge to the receiver. The side entry (#7) and the GW-1 portal already had chevron sets that point the right way, so they didn't get a second one.

**Re-worded or hidden:**
- `CORE / 02` became `Z1   CORE` everywhere: the west gallery label and the two sump outfall labels. `CORE / 02 + SYSTEMS` became `Z1   CORE + SYSTEMS`.
- `CORE  GALLERY` (#19) became `GW-1   GALLERY`, because the gallery is not the goal.
- `<  SERVICE` (#18) lost its arrow.
- The sump's `RETURN   >` exit arrow is hidden.

**Re-run check** (`verify` stage):
- Every visible text that says CORE now means the goal.
- Every sign has all four parts and stands 0.8 cm off its wall. Every chevron set sits 0.5 cm above the surface under it.
- All five hidden cues are hidden and all eight re-worded labels read as intended.
- No collision was added or changed.

**Left as they are, for you to decide:**
- Codex's junction signs (#10 to #13) and the sump outfall's `<  RAMP` / `BORE  >` route labels. They point along the routes to the goal, and are the model the standard follows.
- The side-entry jamb triangles (#7b), the high decorative names (#4, #9, #15), and the goal-chamber lore text (#23).

**Follow-up, same day:** Codex's three concourse chevron sets (one at the GW-1 portal) are amber now. The change is in `operations.py` deck(), and `wayfinding.py` stage `concourse` rebuilds only SM_Z3_Concourse (same 2,544 triangles, no collision). Shots A09 and A12.
