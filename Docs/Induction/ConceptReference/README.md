# Induction — Concept Art Reference Package

These references come from the expanded spatial study level, `Lvl_BRInduction_SpatialStudy` (with `Lvl_BRInduction_SpatialArt`). They show the arena exactly as it is built. Use them to make concept art that keeps the real layout and the established architecture.

- **Nothing in the arena was changed.** Every image was rendered by an offscreen scene capture, so there are no editor icons, selection outlines, bounding boxes or gizmos.
- The level was opened read-only and was not saved.
- Shots are 3840 px wide, either 3840 × 2160 or 3840 × 1536 for the ortho elevations.

## Orientation

- The blue base is at **+X**. In every plan, blue is on the **right**.
- The red base is at **−X**.
- The layout is point-mirrored: red uses the negative X and the flipped Y of each blue entry.
- The red base is architecturally less dressed than blue: it has dark metal towers with red strip lights. **Blue is the design standard.**
- The flat orange and brown areas around the arena in the overhead views are the scene's lava floor and backdrop seen from above. They are not part of the playable layout.

## Files

| # | File | What it shows | Camera (cm, degrees) |
|---|---|---|---|
| 00 | `00_Dimensioned_Layout.png` / `.svg` | Dimensioned overhead: platforms, ramps, cover, ball platform, entrances (D1–D4, T), hazards, jump pads, starts, and the six routes | Drawn over 01b |
| 01a | `01a_Overhead_Ortho_Lit.png` | True orthographic overhead of the whole arena, roofs on | Ortho, (0,0,30000), pitch −90, yaw −90, 300 m wide |
| 01b | `01b_Overhead_Ortho_PlanCut_13m.png` | The same view with everything above about 13 m cut away, so the interiors read as a floor plan | As 01a, near clip 28700 |
| 02 | `02_Elevated_ThreeQuarter_Lit.png` | Elevated three-quarter view of the midfield and both bases (blue left, red right) | (0,−17000,11000), pitch −32, yaw 90, FOV 75 |
| 03 | `03_Ground_Midfield_TowardBlue.png` | Eye height (1.7 m) from midfield toward the blue gate | (3300,−1200,170)\*, looking +X |
| 04 | `04_Ground_Midfield_TowardRed.png` | Eye height from midfield toward the red gate | Mirror of 03, looking −X |
| 05a | `05a_Side_Elevation_FromSouth_Ortho.png` | Full side elevation (blue left) | Ortho from −Y, 300 m wide |
| 05b | `05b_Side_Section_FromSouth_Ortho.png` | Section cut at y ≈ −18 m: relay decks, ramps, piers, base interiors | As 05a, near clip 28200 |
| 05c / 05d | `05c_…FromNorth`, `05d_…Section_FromNorth` | The same pair from +Y (blue right) | Ortho from +Y |
| 06a | `06a_Gallery_West_TowardReceiver.png` | Blue goal room: the elevated service gallery, receiver deck and goal | (9700,−3000,1450), pitch −14, yaw 50 |
| 06b | `06b_Gallery_East_TowardReceiver.png` | The same from the opposite gallery | (9700,3000,1450), pitch −14, yaw −50 |
| 06c | `06c_Approach_SideGalleryCorridor.png` | Approach: the side gallery corridor (4 m floor) from the side door | (5800,4000,1050), yaw 0 |
| 06d | `06d_Approach_RelayBridge_FromMidfield.png` | Approach: the gate front, relay bridge and gate 01, seen from 24 m over midfield | (300,0,2400), pitch 4, yaw 0 |
| 06e | `06e_Approach_GateFront_UpperDeck.png` | Approach: the relay deck (9 m) toward the gate, the hatch and the lower door | (1200,−1500,1100), yaw 8 |
| 07a | `07a_Neutral_Overhead_DetailLighting.png` | Neutral grey material overhead, geometry only | As 01a |
| 07b | `07b_Neutral_ThreeQuarter_DetailLighting.png` | Neutral three-quarter view | As 02 |
| 07c / 07d | `07c_Neutral_Elevation…`, `07d_Neutral_Section…` | Neutral elevation and section | As 05a / 05b |
| 08a | `08a_BlueBase_Front_ThreeQuarter.png` | **Architectural reference: the blue base front** (gate B1, towers, fluted wall, banners) | (−2500,−10500,4000), pitch −11.5, yaw 49.4, FOV 60 |
| 08b | `08b_BlueBase_Front_Close.png` | Closer view of the blue front massing and the gate | (1500,−8000,2600), pitch −6, yaw 55 |
| 08c | `08c_BlueBase_Rear_Roof.png` | The blue base rear and roof deck (cooling stacks, roof hole), with red in the distance | (17500,−9000,7500), pitch −26.5, yaw 131.6 |

\* For 03 and 04, the cameras are offset from the centre line so that a cover block does not fill the frame.

## Key dimensions (approximate)

Heights are walking-surface heights above the midfield floor (0 m). Positions are within about 1 m.

**Overall**

| | Size |
|---|---|
| Gate face to gate face | 106 m |
| Each base | 70 m deep × 110 m wide |
| Whole arena | about 250 × 110 m |

**Midfield**

| Feature | Size | Height |
|---|---|---|
| Court | 106 × 70 m | Floor at 0 m |
| Ball platform | 17.5 m square | Top 2.5 m; ball spawns at 3.3 m |
| Cover (valve chests), 2 | 4.4 × 5.8 m each | 5 m tall |
| Relay decks, one per side | 21 × 8 m | 9 m |
| Relay ramps | 25°, 19.5 m run | Rise 0 → 9 m |
| Ramps to the gate decks | 22° | Up to 4 m |
| Side catwalks | 2 m wide, full length | 4 m; rail at 4.6 m |

- Side pits run beside the catwalks. You die below about −15 m. Three 5 × 5 m stepping stones sit at 0 m.

**Blue gate front** (x = 53 m)

| Feature | Size | Height |
|---|---|---|
| Gate B1 | 42 m wide | 20 m high |
| West relay pier | | 45.5 m; receiver on top reaches 64 m |
| East relay pier | | 42 m; receiver on top reaches 52 m |
| Relay bridge | | Spans the gate at 17–28 m |

Entrances on the gate front:

| Tag | Entrance | Width | Floor |
|---|---|---|---|
| D1 | Central door | 6.2 m | 0 m |
| D2 | Mid door | 10 m | 4 m |
| D3 | Side door | 10 m | 4 m |
| D4 | Service hatch | — | Sill at 9 m |
| T | Tower door | — | 9 m, at the end of the relay deck |

**Blue base**

| Feature | Size | Height |
|---|---|---|
| Mid hall | | 4 m |
| Side gallery corridor | 35 m long | 4 m |
| Upper hall | | 9 m |
| Service stair | 29° | 9 → 4 m |
| Crawlway | | Stairs down to −3.5 m |
| Goal room with its service galleries | 26 × 65 m | Floors from −6 m to 19 m |
| Gallery stairs | 25° | −6 → 4 m |
| Receiver deck | 10 × 12 m | 4 m; goal centre at 8.75 m |
| Goal pit | | You die at −13 m |
| Roof deck | | About 20 m; generators reach 39 m; roof hole drops to the goal |

- Two jump pads launch players from the yard and the shaft up to the roof.

## Routes into a base

1. **Lower route:** through the central door at 0 m, straight to the goal room.
2. **Mid hall:** up the 22° ramp to 4 m, through the mid door, then down the gallery stairs.
3. **Side route:** along the side catwalk at 4 m, through the side door, down the side gallery corridor and into the galleries.
4. **Upper / tower route:** up the relay ramp to the 9 m deck, through the tower door and the winding upper hall, through the service hatch, down the service stair, and on to the upper entry.
5. **Crawlway:** down the stairs to −3.5 m, then under the base into the goal room.
6. **Roof:** a jump pad up to the roof, then drop through the roof hole onto the goal.

## Notes and limits

- **Dimensions are approximate.** They come from actor bounding boxes, so read heights as ±0.5 m. The roof and gate-deck heights are marked ≈ because they are compound shapes.
- The routes on the layout are drawn for the blue base only. The red base mirrors them.
- The layout can be regenerated with `python Tools/Art/concept_reference_layout.py`. The PNG is rendered from the SVG with Edge headless at 3840 × 2560.
