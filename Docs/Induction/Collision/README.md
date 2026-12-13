# Induction collision and physical-integrity pass

**Scope.** I fixed our areas:
- Transformer Hall (TH)
- L4-B links
- L4-C pump hall (PH)
- the ramp to L0
- the Z3 control wing (CW) and its pad shaft

I audited Codex's areas read-only. The issues I found there are listed at the end and in [Codex_Handoff.md](Codex_Handoff.md).

**Rule.** If something looks solid, it is solid, and its collision follows its visible shape. Effects, light, text and holograms stay non-colliding.

**Map.** Lvl_BRInduction_BlueFidelity. The safety copy taken before the pass is `Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreCollision`. Nothing has been committed.

## How collision works here (channel table)

| Thing | Object type | Shape it uses | Pawn | Ball | Disc | Instagib beam |
|---|---|---|---|---|---|---|
| Player (capsule r34, half-height 88/96) | Pawn | capsule | n/a | overlaps (pick-up) | ignores | hit |
| Match ball `BRBall` (sphere r28; bounce 0.45, friction 0.3) | WorldDynamic | simple | overlap | n/a | blocks | hit only while Loose |
| Teleport disc (sphere r14; bounce 0.3) | WorldDynamic | simple | ignores | blocks | n/a | blocks |
| Instagib beam | line trace on the Projectile channel (GameTraceChannel1), **complex** | triangles | | | | |
| Architecture blocks, our solid art, Codex COL_ twins | WorldStatic, BlockAll | see below | block | block | block | block |
| Door leaf boxes (in `BP_InductionSlideDoor`) | WorldStatic, BlockAll | box | block | block | block | block |
| Goal segments | BlockAll | | block | block | block | block |
| Triggers (door approach, goals) | Trigger profile | | overlap | overlap | overlap | ignore |
| Lights, sparks, text, display glow | NoCollision | | | | | |

Because the beam traces complex triangles, it always hits the visible surface. The pawn, ball and disc use the simple shapes. That makes the fit of the simple shapes the whole question, and it is why I use exact triangles wherever a fitted shape would bulge (next section).

## What I changed

### 1. Recesses opened; invisible walls removed (decision b2)
I switched off and hid 20 invisible guard planes. The art behind them is now solid instead:
- **TH:** TH_Guard_T1, TH_Guard_T2, TH_Guard_Switchgear, TH_Guard_Door
- **PH:**
  - PH_Guard_C1, PH_Guard_C2, PH_Guard_C3
  - PH_Guard2_lbay_Ww0, Ww1, Ww2, We0, We1, Ew0 and Ee0 (the link wall bays)
  - PH_Guard2_niche_S1, S2, S3
- **CW:** CW_Guard_R1, CW_Guard_R2, CW_Guard_R3

I kept two kinds of hidden collision, on purpose:
- CW_ServerGlassCollision, because it is visible glass.
- The service-stair ramp and the handrail boxes (Study_ServiceStairSlope, Study_LandingGuard, Study_StairGuard). Each matches a visible stair or handrail.

### 2. Real collision for visible art: now in the build scripts (2026-12-13)
The first version of this pass gave each solid piece a hidden BlockAll twin (`COL_<label>`). Twins are a stopgap: a rebuild would leave them behind. For our own areas, collision now lives in the build scripts and the mesh assets themselves, so every rebuild keeps it:
- **Baked meshes** (`bake(..., collide=True)` in transformer_hall.py, pump_hall.py, fidelity2.py, control_wing.py) are saved with `CTF_USE_COMPLEX_AS_SIMPLE` and spawned BlockAll. Their own triangles are the collision:
  - TH_T1, TH_T2, TH_Switchgear, TH_Walls, TH_Clerestory, TH_RibDressing
  - PH_Finishes, PH_Machinery, PH_Rack, PH_Beams, PH_LinkW, PH_LinkE, PH_Shaft, PH_Clutter
- **Pack props** use a solid copy of the pack mesh, `/Game/BombingRun/Induction/Collision/Kit/SMK_<mesh>`, with fitted simple collision. `Tools/Art/Collision/solid.py` makes the copy (`solid_copy`) and swaps it in (`make_solid`); the build scripts call it through `kit(..., solid=True)`.
- **Control Wing:** Codex's Operations pass hides most CW_ art, so the CW build must not be re-run without that pass. I made the CW pieces solid in place with the same `make_solid` (CW_BayD/E_*, CW_BeamBoundary, CW_BeamShaft, CW_ShaftCables*), and control_wing.py now does the same on a rebuild.
- **Removed:** our 55 COL_ twins and their 55 SMC_ meshes (`migrate_to_scripts.py`).
- **Kept:** the 22 COL_ twins over Codex's Z3 art (Z3_Coffers, Z3_Network, Z3_Switchback, Z3_Transfer and 18 Z3_Hardware pieces), plus the COL_Slot_ ceiling pieces. Codex should fold those into its own scripts ([Codex_Handoff.md](Codex_Handoff.md)).
- The old guard planes and the carve-stage guards are gone from the scripts too, so a rebuild does not bring them back.

**Pack props get fitted simple shapes:** up to 32 boxes, capsules and spheres for each body, housing and support. Buttons and fasteners fall below the budget and fold into their parent. Shape count per piece:

| Group | Pieces (shapes) |
|---|---|
| Consoles and terminals | Z3_Hardware001, 006, 018, 019, 020, TH_T2Terminal, TH_T2Jack, PH_C3Terminal, PH_S2Diag, PH_S2Box, TH_T1Toolcase (32 each) |
| Cabinets | Z3_Hardware021, 025, 029, 033 (18 each) |
| R3 consoles | Z3_Hardware037, 040, 043 (8 each) |
| Boxes | TH_T1BoxL/R and T2BoxL/R, PH_Box0-2 (21 each) |
| Door-frame headers and brackets | Z3_Hardware075, 077 (7), 081, 082 (9), 083, 084 (5) |
| Shaft cable bundles | CW_ShaftCables6880/7720 _0.._2 (7 each); TH_T1/T2Cables and PH_C1Cables (4) |
| Other | TH_SwitchgearTruss (11), CW_BeamBoundary and CW_BeamShaft (13), PH_S3Crate1 and 4, TH_SwitchroomDoor, CW bay panels (1 box each) |

**Left without collision on purpose:**
- floor overlays within 6 cm of the slab
- fan rotors, which sit inside their machinery's envelope
- sparks and arcs, display glow and text labels
- light tracks and ceiling brackets above head height (Z3 SM_TRACK_02 and CEILING_BRACKET in the bays)
- thin cables, lamps and scanners

### 3. Ceiling steel raised into the ceiling (decision a1, option 1)
- I lifted PH_Beams, CW_BeamBoundary and CW_BeamShaft **+90 cm**, into slots cut into the ceiling blocks above them. The lift is now in the scripts (`BEAM_LIFT` in pump_hall.py and control_wing.py).
- I lifted the 12 CW bay panels (CW_BayD/E_00..12) **+54 cm**, to the cut bay ceilings (`BAY_LIFT` in control_wing.py).
- I cut the slots by hiding 15 ceiling blocks and putting 49 solid pieces back around each slot. They are `COL_Slot_<block>_<n>`, in folder `Induction/Collision/Slots`, with the same material and collision. Seen from below, the ceiling looks the same.
- The beams now read as recessed steel and are solid. Headroom under them is 6.16 m (feet), the same as the old ceiling line.

### 4. Doors (decision d)
- **Solid leaves.** `BP_InductionSlideDoor` now has `LeafACollision` and `LeafBCollision`: hidden BlockAll boxes fitted to each leaf panel (156 x 13 x 257 cm in leaf space) and parented to the leaf, so they slide with it.
  - The leaves themselves keep NoCollision, so Codex's `collector.py` check on the CW_D4Door leaves still holds.
  - My first attempt used level actors attached to the leaves. A level actor cannot stay attached to a component inside a Blueprint, so it stayed put. I removed those.
- **Ball and disc open doors.** The door's tick used to count only overlapping Pawns. It now counts Pawn + `BRBall` + `BRTeleportDisc`.
- **Approved by the owner (decision d).** A thrown ball or disc now opens D4 and the L9 service hatch from the 5.2 x 1.9 m approach box, the same as a player does. Before, a ball bounced off a closed door.
- **Revert:** `git checkout -- Content/BombingRun/Induction/Architecture/BP_InductionSlideDoor.uasset`.

### 5. Kept as they were (decision e)
- the entrance frames
- the TH vault and ribs, risers, conductors, diagnostics and aperture (they already collided)

## Checks

### Static route checks (each area's `route_check.py`)
**TH: 8/8 routes clear.**

**PH: 9/12.** The 3 "blocked" results are test paths, not problems:
- `west_link_by_walls` and `east_link_by_walls` skim 6 cm off the old guard planes. With the bays open, those paths now run into the bay jambs, which are visible and solid.
- `niche_S3_front` clips the niche's finish frame.

All three were walked in Play mode (below) and pass.

**Ramp:**
- The old "ramp clear" probe starts its capsule inside the ramp's own triangles, so it reports a hit.
- The Play mode walk down to L0 and back up passes (2031 cm each way at full speed, no snag).

**CW: 5/11.** The 6 "blocked" results are:
- 5 wall-skim paths set 6 cm off the removed guards or Codex's Z3_Coffers wall lining. These now meet visible, solid wall lining.
- D4 measured in the editor with the door closed. It passes in Play mode.

### Play mode traversal (`Tools/Art/Collision/pie_tests.py`, results in `Saved/collision_pie_*.json`)
**22 walks in and back out of every opened bay, niche, link bay, door and the ramp: no traps.** In each walk the player went in and came straight back out.

| Space | In | Out |
|---|---|---|
| TH T1 bay | 219 | 1241 |
| TH T2 bay | 219 | 979 |
| TH switchgear | 263 | 978 |
| TH door niche | 222 | 934 |
| PH C1 | 321 | 1242 |
| PH C2 | 321 | 947 |
| PH C3 | 321 | 946 |
| PH niche S1 | 325 | 942 |
| PH niche S2 | 320 | 941 |
| PH niche S3 | 325 | 946 |
| Link W, west bays | 384 | 976 |
| Link W, east bays | 393 | 979 |
| Link E, west bay | 192 | 359 |
| Link E, east bay | 167 | 328 |
| CW R1 | 319 | 935 |
| CW R2 | 319 | 1107 |
| CW R3 | 363 | 1108 |
| Ramp down | 2031 | 2300 |
| Ramp up | 2036 | 2297 |
| D4 east | 1899 | 2169 |
| D4 west | 1902 | 2167 |
| L9 hatch | 1240 | 1507 |

"In" is how far the player got before the equipment stopped them; "Out" is how far they backed out. All distances are in cm.

### Ball
- **Throws** at the link haunch, hall haunch, T1 bay, C2 bay and ramp lintel rebound and settle on the floor. No wedge and no odd deflection.
- **Drops** onto equipment:

| Drop | Result |
|---|---|
| T1 top | rests 6.6 m up, sitting in the fins |
| T2 top | rests on the top surface |
| T2 side | lands on the step 4.1 m up |
| R1 desk | lands on the desk top 1.3 m up |
| R2 | rolls off to the floor |
| R3 console | lands on its plinth, 0.2 m up |
| PH rack | comes to rest on its top, 6.3 m up, 3 cm from the wall |
| Link trays | come to rest on the trays, 6.4 m up |

- **Doors:** before the change, the ball bounced off closed D4. After it, both D4 and the hatch open in time and the ball passes straight through. The leaf boxes slide out with the leaves (−1284 → −1540 → back).
- **Soft ball trap, needs your decision:** the PH overhead rack and the link busbar trays.
  - The ball can land on top of them, and there is only 1.59 m under the ceiling there, so a player cannot stand on them. Against the north wall it is out of reach.
  - A shot knocks a loose ball off, and a loose ball returns home after 30 s, so the match never stalls.
  - The options:
    - leave as is (my recommendation)
    - close the gap above the rack with a visible cover plate up to the ceiling
  - I did not add an invisible slope, because that would be an invisible deflection.

### Quad jump headroom, before → after

Metres, measured as the height of the player's feet above the floor at the top of the jump.

| Place | Before | After | Why |
|---|---|---|---|
| PH coffers (between the beams) | 9.08 | 9.08 | unchanged |
| PH under a coffer cross-rib (C1/C2/C3 mid) | 9.08 (through the rib) | **6.08** | the coffer ribs are visible and now solid; one step sideways gives 9.08 |
| PH under the main beams | 6.08 (through the beam) | 6.16 | beams raised into the ceiling |
| PH north wall, under the rack | 6.08 (through the rack) | **3.99** | the rack is solid where it is (decision a1) |
| Link ends, under the haunches | 6.08 | **5.34** | haunches solid |
| Link soffits | 6.08 | 6.05 | |
| CW bays D/E | 9.08 | **8.41** | Codex's Z3_Coffers coffer frames hang down to 10.3 m above the floor; they are visible, so now solid |
| CW B site / R2 front / jog | 6.08 | **5.05 / 5.08 / 5.11** | Z3_Coffers frames hang down to about 7.0 m above the floor there |
| CW L4-E south edge | 6.08 | 6.02 | |
| CW boundary beam | 6.08 | 6.10 | beam raised |
| CW under the D4 head | | 1.66 | the doorway lintel (Z3_Hardware075/077 door-frame header 3.6 m above the floor) |
| TH | unchanged | unchanged | full quad arc on the centre line; 7.25 m beside the transformers |

**Flagged for review (gameplay):**
- the rack strip in PH
- the CW B site, R2 front and jog strip under Codex's coffers

Everything else is within 10 cm of before.

### New spaces, cover and standing places

Plan positions are world X, Y in cm; heights are above the floor.

**Bays you can now enter:**
- TH T1 bay around (6300, 930), and T2 around (7725, 930)
- TH switchgear nook (7770, 1910) and door niche (7080, 1870)
- PH C1/C2/C3 fronts around y 4470 at x 6500 / 8075 / 9600
- PH niches S1/S2/S3 at (7050 / 8000 / 9800, 3525)
- Link W bays (5816, 2720) and (6793, 3049); Link E bays (8208, 2950) and (8567, 2720)
- CW R1/R2 at (6100 / 7550, −931); R3 at (8263, −1200)

**Cover:**
- the T1/T2 bodies and the switchgear
- the C2 exchanger and C1 pumps
- the CW desks (R1 and R2) and the R3 consoles

**Things you can jump onto:**
- the T1/T2 tops (about 6.6-7.4 m)
- the T2 side step (4.1 m)
- the R1 desk (1.3 m)

**Not standable:** the rack and tray tops (too little headroom).

### Screenshots
`shots/<view>_lit.png` and `shots/<view>_collision.png` cover 9 views: TH T1 bay, TH T2/switchgear, PH C2 bay and beams, PH C1 coffers and rack, Link W wall bays, the ramp shaft, CW R1 recess, CW L4-E jog and the D4 door. The collision views overlay the collision wireframe in purple.

`qa/` holds after-only shots of the QA fixes (jamb box, jack, C1 box, deck overlays, clerestory, wide TH/PH/CW light views, Gate 01). They were taken before the owner asked to skip screenshots for this pass and have not been reviewed.

## Extended QA, our areas (2026-12-13)
Tools in `Tools/Art/Collision/`: `zfight.py`, `zfight_planes.py` (coplanar/overlap), `qa_sweep.py` (duplicates, floating, blockout, materials, UVs, light leaks, sky leaks), `pie_qa.py` + `pie_run.py` (Play mode). Results in `Saved/zfight_after2.json`, `zfight_planes.json`, `qa_sweep*.json`, `qa_lights*.json`, `pie_qa_*.json`.

### Defects our work introduced, fixed (all in the build scripts)
| Defect | Fix |
|---|---|
| PH floor drains, grilles and hatches coplanar with the BF route deck (z-fight) | fidelity2.py lifts them onto the deck top (403.4) where it runs (x ≤ 7440); the grate on the deck edge is dropped |
| 8 wall boxes half sunk into walls/jambs (PH Box0-2, PH S2Box, TH T1/T2 BoxL/R) | stood upright (the pack models them lying on their backs) and seated on the 3 cm lining with `solid.seat` |
| TH toolcase sunk into T1 | seated on the floor |
| TH clerestory ink panel coplanar with the vault light shelf (z 1470) | panel starts 1 cm higher |
| TH_T2Jack floating 12 cm above the T2 plinth | seated on the plinth |
| Induction_GateLuminaire1 hanging 34 cm under the Gate 01 lintel, nothing holding it (its twin was already hidden) | added to the TH build's OLD_ART list (hidden) |
| **Every TH_/PH_/CW_ light had a 1000 cm reach instead of its scripted 300-650 cm** (`set_attenuation_radius()` does not stick in the editor), so our lights lit Codex's rooms through walls | scripts now use `set_editor_property('attenuation_radius', r)`; TH and PH rebuilt; CW lights and the TH spark flashes fixed in place (`light_radius_fix.py`, undo list in `Saved/light_radius_fix.json`). Through-wall leaks fell from 41 to 23, and the remaining 23 land on faces no player can see (voids above the coolant canopy, the backs of blocks, roof tops) |
| PH_Cove9260 lit the core-access passage through the south wall | that one cove light now casts shadows |

**Note on the light fix:** the halls now fall off at the radii the scripts always asked for, so they are a little tighter and darker at the far ends than in the approved lighting review. If anything reads too dark, raise that light's radius in its script.

### Checked and clean
- Duplicate or obsolete geometry overlapping its replacement: none in our areas.
- Exposed blockout: none. Placeholder or wrong materials: none.
- Sky leaks (rays from the room that reach the sky): 0 in TH, links, PH and ramp.
- Texture scale: the 125 stretched-looking blockout cubes use M_BRFoundry, which projects from world position (triplanar), so scaling does not stretch it. The flagged baked UVs are decal sheets on pack meshes, tube UVs on cables and procedural emissive materials (arcs, plasma), all as intended.
- Remaining coplanar contacts: back faces against walls, buried tops and bottoms on the floor, and the 1 cm panel offsets in the clerestory. None of them is visible from play space.

## PIE verification (single player, 2026-12-13)
| Check | Result |
|---|---|
| 16 full-speed runs (TH both ways and both sides, both links both ways, PH four lines, ramp down/up, CW L4-D↔L4-E through D4) | all reach 95-98% of the ideal distance (the rest is acceleration); no snag, no sideways drift |
| 22 walks into and out of every opened bay, niche, link bay, door and the ramp | no traps; same distances as the first pass. At each place the walk was stopped, the player capsule sits clear of every visible surface (no partial penetration; `penetration.py`) |
| Quad jump (apex-timed presses) | TH centre 10.2 m (open); beside T1 8.7 m; CW bays 8.4 m; PH under beams 6.1 m, under coffer cross-ribs 6.1 m, rack strip 4.0 m; link end under the haunch 4.7 m. Every jump lands cleanly |
| Capsule clearance sweeps along the routes | TH, links and PH clear. Ramp and CW sweeps start inside the ramp's own slope / a wall or meet the closed D4 in the editor, so they are covered by the runs above |
| Instagib beam (Projectile profile, complex) at 15 targets | stops on the visible surface every time, at the same distance as a visibility trace |
| Teleport disc shape (sphere r14) swept at 9 targets | stops 14 cm (its radius) before the visible surface on flat faces; further out on oblique haunch/rack hits and on the cable bundles, which are solid. Nothing passes through |
| Ball: 21 drops and throws | throws rebound and settle on the floor; drops rest on the visible tops; the ball opens D4 and passes. A ball dropped inside the switchgear recess can lodge on top of the switchgear, 54 cm under the recess head (reachable by jumping; loose balls return after 30 s) |

## Not yet verified / needs multiplayer
- **A real disc throw.** Python cannot spawn a disc into the PIE world, so the disc was checked by sweeping its collision shape, not by throwing one. Throw a few at the PH rack, link haunches and CW beams in a real session.
- **Networked play.** Doors opening for the ball/disc, beam hits and disc teleports on a client with latency; door leaf collision replicating.
- **Ball traps:** the owner chose to leave the PH rack and link tray tops as they are; the switchgear top is the same kind of spot (reachable by jumping, 30 s return).
- **Lighting look after the radius fix:** a visual sign-off of TH, PH and CW.
- **Performance:** unmeasured, as in the lighting study (one more shadowed light: PH_Cove9260).
- **Codex areas:** see below and the handoff; not fixed here.
- **CW sky gap:** 12 of 408 sky rays escape near x 4160-4840, y −1470..−1944, z 1000-1100, upward-west. Only Block_301 (z 2600) and the gantry sit above it; that is the L4-D west end (Codex's Z3 / hatch area). Listed in the handoff.

## Divergence list (where collision and visuals still differ, on purpose)
- **Hidden ramp under the service stair.** Players walk a smooth slope instead of steps, so there is no step snag.
- **Server-room glass and stair handrails** use thin boxes.
- **Pack props** use up to 32 fitted shapes. Buttons, bolts and handles are folded away, so a ball can pass within a few cm of a knob.
- **Decorative details with no collision:**
  - cables under 10 cm, track lights, ceiling brackets and lamps
  - spark effects, display glow and text
  - floor overlays within 6 cm
- **Hidden roof blocks above the TH** (Block_79, 228, 231, 232, 234) and Blue_Stack_A/B/C. These are out of play, above the ceilings.
- **Block_165** collides up to 9.0 m while the divider it sits behind tops out at 8.0 m. That leaves a 1 m invisible lip above the divider, and a quad jump can reach it. Left as found; easy to trim to 8.0 m if you want.

## Codex areas (read-only audit)
Full list with positions, including the z-fight and light items found in this QA pass: [Codex_Handoff.md](Codex_Handoff.md), and `Saved/collision_divergence.json`. In short:
- **Goal chamber:**
  - 125 visible pieces with no collision. Most are distant scenery (escarpment rocks, the district tower) and harmless.
  - **Roof_DeckEdges** (roof trim at world Z 1994-2007 cm) is ghost geometry on the reachable roof.
  - 29 hidden blockers, including Block_290/293/294/298: hidden walls 3-4 m tall on the roof at X 9300-12300.
- **Coolant exchange:** 72 visible liners and the spine with no collision. They sit over the hidden lower-level blocks (Block_41, 66, 89, 122), so they mostly match, but the liner edges need an alignment check.
- **Lower foyer:** one pipe run (Court_HeatMain_N_10) with no collision.
- **Z3 Operations (control wing):** I gave collision to the substantial pieces with separate COL_ actors, without editing Codex's actors. The handoff doc lists them for Codex's build scripts.

## Files
- `Tools/Art/Collision/`:
  - `dump.py`, `analyze.py`, `coverage.py`: the audit
  - `solid.py`: solid pack copies (`solid_copy`, `make_solid`) and `seat`, used by the build scripts
  - `migrate_to_scripts.py`: removed our COL_ twins and made the CW solid in place
  - `collision_pass.py`: now only the Codex Z3 twins (proxies), the ceiling slots, doors and revert
  - `zfight.py`, `zfight_planes.py`, `zfight_fix.py` (superseded by the script fixes), `qa_sweep.py`, `light_radius_fix.py`
  - `pie_tests.py`, `pie_qa.py`, `pie_run.py`, `qa_shots.py`, `col_shots.py`, `show_routes.py`
- Build scripts with the collision and fixes: `Tools/Art/TransformerHall/transformer_hall.py` and `sparks.py`, `Tools/Art/PumpHall/pump_hall.py` and `fidelity2.py`, `Tools/Art/ControlWing/control_wing.py`
- `Saved/`: collision_dump.json, collision_divergence.json, collision_coverage*.json, collision_routes_after*.json, collision_pie_*.json

## Undo
- **Script changes:** `git diff` / `git checkout --` on the build scripts above, then rebuild TH (`STAGES ['build']`) and PH. Do not rebuild the CW without Codex's operations pass.
- **Light radii in place (CW, sparks):** set the radius back to the old value listed in `Saved/light_radius_fix.json`.
- **First-pass map changes (guards, ceiling slots, Codex twins):**
  `runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/collision_pass.py', init_globals={'STAGES':['revert']})`
  This restores the guards and the ceiling blocks, and removes the remaining COL_ actors and SMC_ meshes.
- **The door Blueprint:** git checkout, as above.
- **Or reopen the milestone map.**
