# Midfield survey

A read-only survey of the midfield (the open court between the two gates), made to prepare the midfield construction pass. It checks the existing reference set against the level as it is built today, fills in the missing measurements and jump checks, and lists the photos still to take. Nothing in the level was moved, added or saved, and the editor camera was not touched (the photos use an offscreen capture).

- **Map scanned:** `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity` (with `Lvl_BRInduction_SpatialArt`), after Codex's lower core access pass was pushed. A first scan of the `Lvl_BRInduction_CoreAccess` copy gave an identical midfield (all 48,697 columns match).
- **Method:** a 50 cm collision scan of x −58 to +58 m and y −52 to +52 m (vertical ray chains through every collider), plus an actor inventory. Numbers come from collision, so they are what the player actually stands on.
- **Date:** 13 December 2026

## Files

| Item | What it shows |
|---|---|
| [plans/M-0_midfield_plan.png](plans/M-0_midfield_plan.png) | Plan of the top walking surfaces up to +11 m, coloured by height, with distances, jump checks and findings |
| [sections/MS-A_y-25_blue_relay_line.png](sections/MS-A_y-25_blue_relay_line.png) | Long section through the blue relay ramp and deck |
| [sections/MS-B_x0_centre_cross.png](sections/MS-B_x0_centre_cross.png) | Cross section at the centre line: pits, stones, catwalks, ball platform |
| [sections/MS-C_x15_chest_cross.png](sections/MS-C_x15_chest_cross.png) | Cross section through the blue valve chest |

The SVGs sit next to the PNGs. Regenerate with `Tools/Art/MidfieldSurvey/` (see its README).

## What already existed, and is it current?

| Existing material | Where | Current? |
|---|---|---|
| Dimensioned layout, overhead ortho, plan cut, three-quarter, eye-height, side elevations and sections (00 to 08) | `Docs/Induction/ConceptReference/` (project files: `00_Dimensioned_Layout.png`, `01a_Overhead_Ortho_Lit.png`, `02_Elevated_ThreeQuarter_Lit.png`, `05b_…`) | **Distances mostly still hold. The images do not.** They were rendered on 11 December from `Lvl_BRInduction_SpatialStudy`, before the court pass, the midfield structures pass and the Blue Fidelity work. Corrections are listed below. |
| `GreyboxArena_TopDown*.svg` | `Docs/` and project files | **Out of date.** These are the original Sky Foundry greybox (Lvl_BRGreybox), not the Induction arena. |
| `route_diagram.png` | `Docs/Induction/InteriorSurvey/plans/` | Current, but it covers routes *inside* the blue base, not the midfield. |
| `ArtSample_Front_v1_Midfield.png` | `Docs/` | **Out of date.** An early art sample from the greybox arena. |
| Court pass and midfield structures photos | `Docs/Induction/CourtPass/`, `MidfieldStructures/`, `RelayDeckPrototype/` | They show the right art, but they were taken in the pass study levels, not the main map, and have no measurements. |

## Key dimensions (measured from collision)

Heights are walking-surface heights above the court floor (0 m).

| Feature | Measured | Note |
|---|---|---|
| Gate face to gate face | **105.2 m** (x ±52.6) | ConceptReference rounds to 106 m |
| Court | 70 m wide (y ±35) | floor at 0 m |
| Ball platform | **round drum, 17.5 m across**, top 2.5 m | ConceptReference says "17.5 m square": the court pass made it a drum |
| Ball spawn | centre, 3.0 to 3.6 m | |
| Platform edge to blue gate face | 43.9 m | about 6.6 s at run speed |
| Valve chests (cover), 2 | 4.4 × 5.8 m, 5 m tall, at (±15.1, ±6.6) | |
| Relay ramps | 19.5 m run, 0 to 9 m (about 25°), 5.4 m wide, at y ±25 | the blue ramp starts in the red half (x −14) |
| Relay decks | 21 × 8 m at +9 m (blue x 5 to 26, y −29 to −21; red mirrored) | see finding 1 |
| Columns under the decks | 5 × 5 m at (±13, ∓25), to +8 m | |
| Gate decks | +4 m, reached by ramps with a 12 m run (about 18°; ConceptReference says 22°) | |
| Side pits | 10 m wide (y ±35 to ±45), 106 m long, floor −13 m | hazard volume kills from −13 to **−6 m**; the global fall zone is below −15 m |
| Stepping stones | **5 per pit**, 5 × 5 m, top 0 m, at x 0, ±16, ±33 | ConceptReference says three. Gaps are 11 to 12 m; first stone is 2.5 m from the court edge |
| Side catwalks | +4 m, 2 m wide (y ±45 to ±47), full length | rail top 5.1 m |

## Jump checks (arena movement: LowGravity 0.35×, QuadJump, full air control)

One jump lifts the feet 2.6 m and lasts 2.4 s (about 16 m at run speed). Chained: 5.1 m (2), 7.7 m (3), 10.3 m (4). Walking off a ledge uses the first jump.

| Move | Needs |
|---|---|
| Court to ball platform (+2.5) | 1 jump |
| Court to catwalk or gate deck (+4) | 2 jumps |
| Court to cover top (+5) | 2 jumps |
| Court to relay deck (+9) | all 4 jumps (1.3 m to spare) |
| Ball platform to relay deck | 3 jumps |
| Cover top to relay deck | 2 jumps, but the nearest deck is about 25 m away sideways |
| Across a pit, stone to stone | 1 jump (11 to 12 m) |
| Pit to catwalk (+4 from a stone) | 2 jumps |

So every midfield height is reachable without ramps when the mutators are on. With the mutators off (one 0.9 m jump), only the ramps reach +4 and +9.

## Findings

1. **A 1 m slot runs across both relay decks** at x 20 to 21 m (blue, y −29 to −21) and x −21 to −20 m (red). The two deck blocks do not meet. A player-sized capsule trace (radius 34 cm, half height 88 cm) dropped at x 20.5 m falls straight through both decks onto the court. The deck art is continuous over the slot (photo M08), so players cannot see it. Not yet tested in Play in Editor; it needs a collision fix (bridge the 1 m between `Block_211` and `Block_212`, and the red pair `Block_221` and `Block_222`) unless it is meant to be a drop slot.
2. **The north catwalk rail is 99 m long; the south one is 106 m.** The north rail stops at x 46 next to the blue balcony, so the two sides are not exact mirrors there.
3. **The midfield has no jump pads, player starts or pickups.** Only the ball and the route tags at the gates.

## Photos (main map, 13 December 2026)

Taken with the offscreen scene capture in `Lvl_BRInduction_BlueFidelity` after Codex's pass was pushed, so the editor camera did not move. Lit, 1920 px wide. Regenerate with `Tools/Art/MidfieldSurvey/shots.py`.

| # | File | View |
|---|---|---|
| M01 | [photos/M01_overhead_ortho.png](photos/M01_overhead_ortho.png) | True orthographic overhead, 120 m wide. Blue on the right; +Y is at the bottom, as in ConceptReference 01a |
| M02 | [photos/M02_elevated_three_quarter.png](photos/M02_elevated_three_quarter.png) | Elevated three-quarter from the south, same camera as ConceptReference 02 (blue left, red right) |
| M03 | [photos/M03_eye_toward_blue.png](photos/M03_eye_toward_blue.png) | Eye height (1.7 m) toward the blue gate, from (12, −15) m |
| M04 | [photos/M04_eye_toward_red.png](photos/M04_eye_toward_red.png) | Eye height toward the red gate, mirror of M03 |
| M05 | [photos/M05_side_elevation_from_south.png](photos/M05_side_elevation_from_south.png) | Orthographic side elevation from the south, 130 m wide |
| M06 | [photos/M06_blue_relay_deck_to_ball.png](photos/M06_blue_relay_deck_to_ball.png) | From the blue relay deck (+9 m) back toward the ball and the red base |
| M07 | [photos/M07_north_stone_across_court.png](photos/M07_north_stone_across_court.png) | From the middle north stepping stone across the court |
| M08 | [photos/M08_relay_deck_slot.png](photos/M08_relay_deck_slot.png) | Straight down on the blue relay deck at the slot (finding 1). The art is continuous; the hole is only in the collision |

ConceptReference's eye-height camera (33, −12) m now sits inside the court apron wall (`Court_ApronTall`), so M03 and M04 use new positions.
