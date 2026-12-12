# 01 Survey and assessment

All dimensions come from the 25 cm collision scan. "clr" means clear height from floor to the first solid surface above. Coordinates are world centimetres (X, Y, Z), so they can be typed straight into the editor.

## 1. Room by room

### Lower level (0 m) and basement

| ID | Space | Extent (X, Y) | Size | Floor | Clear height | Connects to | Photos |
|---|---|---|---|---|---|---|---|
| L0-A | Vestibule behind centre door D1 | 5300-5600, -300..300 | 3 x 6 m | 0 | 7 m | outside (D1), L0-B | 01 |
| L0-B | Lower foyer | 5600-7250, -600..600 | 16.5 x 12 m, 188 m² | 0 | 3 to 9 m (mostly 9) | L0-A, L0-C | 02, 03, 04 |
| L0-C | Lower spine (T-corridor) | 7250-7800, -3000..3500 | 5.5 x 65 m | 0 | 3 m | L0-B at y 0, L0-D at the north end, B-A at the south end | 05, 06 |
| L0-D | North stair | 7325-7800, 2525-3500 | 5 x 10 m | 0 to +4 | 8 to 12 m | L0-C, L4-C | 07 |
| B-A | Crawl stairs | 7800-8700, -3200..-1200 | 9 x 20 m | -2, ramps to -5 and to about 0 | 3 to 8 m | L0-C (2 m drop in), B-B | 08, 09 |
| B-B | Crawl mouth | 8700-8800, -1500..-1250 | 1 x 2.5 m slot | -5 | 3 m | B-A, GC-A | 10 |

Notes:

- **Foyer pillar.** There is one square pillar at about (6450, 0). It is the only object in the foyer.
- **Crawl layout.** Two parallel ramps sit side by side in B-A:
  - The east ramp falls from -2 to -5 m at about 15 degrees and reaches the mouth.
  - The west ramp rises from -2 back to about 0 m and ends at a small dead-end landing above the -5 m floor.
- **One-way drop.** The crawl is entered by dropping 2 m from the spine at x 7800. The player cannot climb back up (see the traversal checks below).

### Main level (+4 m)

| ID | Space | Extent (X, Y) | Size | Clear height | Connects to | Photos |
|---|---|---|---|---|---|---|
| L4-A | Mid hall behind Gate 01 (D2) | 5300-8600, 900-2050 | 33 x 11.5 m | 8 m | outside (D2), L4-B | 20, 21 |
| L4-B | North links | 5800-6800 and 8200-8600, 2050-3500 | two passages 4 to 10 m wide | 8 m | L4-A, L4-C | 22 |
| L4-C | Side corridor behind side door D3 | 5300-10300, 3450-4500 | 50 x 10.5 m | 8 m | outside (D3), L4-B, L0-D, side entry | 23, 24, 25 |
| Side entry | Gap into the goal chamber north gallery | 8900-9200, 3300-3500 | 3 m wide | 8 m | L4-C, GC-E | 25 |
| L4-D | Upper hall | 5300-6800, -1900..-900 | 15 x 10 m | 8 m | outside (D4, by a dog-leg passage), L4-E, L9 stair | 30, 30b |
| L4-E | Upper entry | 6800-8700, -2700..-900 | 19 x 18 m (irregular) | 8 m | L4-D, L4-F, GC-E west gallery | 31, 34 |
| L4-F | Pad shaft | 6800-7800, -3100..-2000 | 10 x 11 m | open 16 m to the sky | L4-E; jump pad at (7300, -2600) to the roof | 33 |
| L9 | Service hatch, landing and stair | hatch on the west face at (5300, -1730); landing 5875-6075; stair 6075-6975 | landing 2 x 4 m; stair 9 m run | +9 to +4 | exterior +9 ledge, L4-D | 32 |
| EXT | South yard | 5300-8800, -5500..-3500 | 35 x 20 m | open sky | outside only; jump pad at (8300, -4500) to the roof | 35 |

### Goal chamber

| ID | Element | Extent (X, Y) | Size | Height | Notes | Photos |
|---|---|---|---|---|---|---|
| GC | Whole chamber | 8700-12300, -3200..3300 | 36 x 65 m | -13 to +20 m | the largest single volume in the base | 16, 17 |
| GC-A | Floor ring | ring around the pit | about 1037 m² | -5 m | reached by the crawl mouth, and by GC-C from above | 11 |
| GC-B | Pit | 8800-12300, -3200..3300 | 35 x 65 m footprint | floor -13 m | `Blue_GoalRoomPit` kills below -10 m | 16, 17 |
| GC-C | Goal stairs, north and south | 9275-11200 at y about ±2350 | 19 x 4.5 m each | -5 to +4 m | rise toward +X at about 25 degrees | 14 |
| GC-D | Receiver deck | 10700-11700, -600..575 | 10 x 12 m | +4 m | goal ring `Blue_Goal` at (11200, 0), +5.9 to +11.6 m; opening to the sky above | 15 |
| Bridge | Deck to east gallery | 11700-11900, -50..50 | 1.25 x 2 m | +4 m | the only walking link to the deck | 13, 15 |
| GC-E | Galleries | perimeter ring | about 1079 m²; west side 8 m deep (8700-9500) | +4 m, about 15 m clear | parapet blocks on the inner west edge with a gap at y ±10 m | 12, 13 |
| Roof opening | Above the receiver | 10400-11900, -1000..1000 | 15 x 20 m | +20 m | the roof drop route | 36 |

### Roof (+20 m)

- **The roof is a 73 x 110 m deck**, with cooling stacks, tanks and two strip vents (the dark bars on plan R are equipment standing above the cut height). The surface is pale and tiled (photo 36).
- **Two openings pierce it:**
  - the receiver opening (15 x 20 m)
  - the pad shaft (10 x 10 m)
- **Below the roof is solid.** The roof collision is solid from +12 to +20 m over the entire west half of the base (sections A, B and E). Only the goal chamber and the pad shaft break through it.

### Actors of gameplay interest

- **Player starts:** 8 starts, all at +3.7 m on the goal chamber galleries:
  - (9144, ±1100) and (9144, -2200 / 2300) on the west side
  - (10344, ±3100) on the south and north sides
  - (12044, ±1500) on the east side
- **Jump pads:** two, `Blue_Pad_ShaftToRoof` and the yard pad.
- **Hazards:**
  - `Blue_GoalRoomPit`, from -13 to -10 m
  - `FallZone`, below -15 m
  - `Blue_SidePit`, outside the building
- **Pickups:** none in the base.
- **Signage:**
  - `BayMark` and `LeagueMark` text on the east goal wall, and `ReceiverID`
  - the banner `Blue_Banner_GoalRoom` at x 12300
  - the painted "02 TEST CELL" and INDUCTION panels on the chamber walls
- **Interior lights** (the named point lights):
  - GoalRoom, GoalCatwalks, Foyer, TJunction, Stairs, UpperHall, MidHall and SideCorridor
  - plus the Induction gallery and passage worklights

## 2. Photo index

Camera positions are (X, Y, Z) at eye height, 1.7 m above the floor unless noted. Yaw 0 looks toward +X (the goal end), and yaw 90 looks toward +Y.

| Photo | Space | Camera | Looking |
|---|---|---|---|
| 01_D1_centre_door_approach | D1 into L0-A and L0-B | (4800, 0, 170) | +X through the centre door |
| 02_L0B_foyer_from_entry | L0-B | (5650, -450, 170) | yaw 25 |
| 03_L0B_foyer_reverse | L0-B | (7150, 450, 170) | back toward D1 |
| 04_L0B_foyer_elevated | L0-B | (5650, -550, 750) | elevated, pitch -25 |
| 05_L0C_spine_looking_north | L0-C | (7525, -2900, 170) | +Y along all 65 m |
| 06_L0C_spine_looking_south | L0-C | (7525, 2350, 170) | -Y |
| 07_L0D_north_stair_up | L0-D | (7600, 2300, 170) | up the stair |
| 08_BA_crawl_stair_head | L0-C to B-A | (7550, -2950, 170) | the 2 m drop into the crawl |
| 09_BA_crawl_lower_landing | B-A | (7880, -3080, -30) | the two ramps |
| 10_BB_crawl_ramp_to_mouth | B-A to B-B | (8500, -2750, -40) | down the east ramp to the mouth |
| 11_GCA_chamber_floor_SW | GC-A | (8950, -2950, -330) | the chamber from the floor ring |
| 12_GCE_west_gallery_to_goal | GC-E | (8950, 200, 570) | across the pit to the receiver |
| 13_GCE_east_gallery_reverse | GC-E | (12150, 1300, 570) | back west along the gallery |
| 14_GCC_goal_stair_south | GC-C | (11150, -2350, 570) | down the south stair |
| 15_GCD_receiver_deck | GC-D | (11700, -450, 570) | across the deck |
| 16_GC_elevated_from_SW | GC | (9550, -2300, 1500) | elevated over the pit |
| 17_GC_elevated_from_NE | GC | (12150, 3100, 1500) | elevated reverse |
| 20_L4A_mid_hall_from_gate01 | L4-A | (5450, 1400, 570) | +X |
| 21_L4A_mid_hall_reverse | L4-A | (8450, 1450, 570) | back to Gate 01 |
| 22_L4B_north_link_west | L4-B | (6000, 1100, 570) | into the west link |
| 23_L4C_side_corridor_from_D3 | L4-C | (5450, 4000, 570) | +X |
| 24_L4C_side_corridor_reverse | L4-C | (10150, 4000, 570) | back to D3 |
| 25_L4C_side_entry_to_gallery | side entry | (9400, 4050, 570) | into the north gallery |
| 30_L4D_upper_hall_from_west | L4-D | (5450, -1400, 570) | +X, service stair on the left |
| 30b_L4D_upper_hall_reverse_to_D4 | L4-D | (6700, -1300, 570) | back to the D4 passage |
| 31_L4E_upper_entry_reverse | L4-E | (8550, -1900, 570) | back toward the upper hall |
| 32_L9_service_stair_down | L9 | (5980, -1720, 1070) | down the steel stair |
| 33_L4F_pad_shaft | L4-F | (7300, -1950, 570) | up the shaft |
| 34_L4E_upper_entry_toward_goal | L4-E | (6900, -1300, 570) | toward the gallery |
| 35_EXT_south_yard | EXT | (5500, -4500, 570) | +X along the yard |
| 36_R_roof_overview | R | (8600, -3600, 4600) | over the receiver opening |

`_contact_sheet.jpg` shows all of them on one page.

## 3. Traversal and accessibility checks

These are measured, not guessed. The player values are read from `BP_BRCharacter`:

- capsule 1.92 m tall and 0.68 m wide
- step-up 45 cm
- walkable slope up to 44.8 degrees
- jump speed 420 at default gravity, which gives a jump peak of about 0.9 m

| Check | Result |
|---|---|
| Stair and ramp slopes | GC-C about 25°, L0-D about 22°, L9 about 29°, crawl ramps about 15°. All are walkable. |
| 2 m drop from the spine into the crawl at x 7800 | **One-way.** At about 0.9 m jump height it cannot be climbed back. The way out of the crawl is forward through the goal chamber. |
| Crawl west ramp | It rises back to about 0 m and ends at a dead-end landing. It does not reconnect to the spine. Players may expect it to. |
| Lower spine headroom | 3 m. A jump reaches about 2.8 m (capsule plus jump), so there is little room to spare. Jumping in the spine will feel cramped. |
| Bridge to the receiver deck | 1.25 m wide (capsule 0.68 m). It is walkable but a hard pinch, and the only walking access to the goal. |
| Upper hall under the service stair | The scan shows pockets with under 2 m of headroom below the steel stair. Players may catch on the stair underside. It should get a walk test. |
| Side entry | 3 m wide. This is the only link from the side corridor and mid hall routes into the chamber. |
| Fall protection | The galleries have parapets only in places (west inner edge, gap at y ±10 m). Falls from the galleries land on the -5 m ring or in the pit kill zone, depending on position. |

### 3a. Correction: the arena's real movement (added with the Transformer Hall pass)

The jump numbers above assume default gravity and a single jump. The arena does not play that way. `BP_BRGameMode` turns on the mutators LowGravity, QuadJump and AirControl by default (with Instagib and TeleportDisc), and the map does not override gravity:

| Setting | Value |
|---|---|
| Gravity | -980 world × 0.35 (LowGravity) = **-343 cm/s²** |
| Jump speed | 420 (BP_BRCharacter), no hold-to-jump-higher |
| Jumps | **4** (QuadJump); walking off a ledge uses up the first one |
| Air control | 1.0 (full steering in the air) |
| Run speed | about 660 cm/s |

| | Default gravity (survey above) | Arena with mutators |
|---|---|---|
| One jump, feet rise | 0.9 m | **2.6 m** |
| Four chained jumps, feet rise | n/a | **about 10.3 m** (top of head about 12.2 m above the floor) |
| Walk off a ledge, then jump | n/a | 3 jumps left, about 7.7 m |
| Airtime, one jump / four | 0.86 s / n/a | 2.4 s / about 7.3 s |
| Distance covered at run speed in that time | about 5.7 m | about 16 m / about 48 m |

What this changes in the checks above:

- **The 2 m crawl drop is not one-way.** One low-gravity jump clears it, so the crawl is effectively two-way while the mutators are on. It is one-way only with the mutators off. (No change has been made for this; roadmap item 6 stays as it is.)
- **Lower spine headroom is worse than the table says.** One jump takes the top of the head to about 4.5 m, so in the 3 m spine every jump bonks the ceiling.
- **The 2 m bridge gap to the receiver deck is easy to jump** under low gravity.
- The old L4-A ceiling (8 m) allowed only two chained jumps before bonking. The Transformer Hall vault now reaches about 14 m at its crown, so a full quad-jump fits under it.

The default-gravity numbers still apply when the mutators are turned off.
| Crawl mouth | 2.5 m wide and 3 m clear. Fine, but nothing signals that the goal is on the other side. |

## 4. Architectural assessment

### What already works and should be kept

- **The goal chamber's scale and vertical drama.** The 33 m tall volume, the floor ring around a pit, and a receiver on a pedestal under an opening to the sky are a strong diagram. It is the natural landmark and needs content, not reshaping.
- **The east goal wall.** The "02 TEST CELL" panels, the INDUCTION mark, the blue-and-white machine panels and the orange-striped floor slabs under the receiver are the most finished interior surfaces in the base (photos 12, 16, 17).
- **The mid hall detail.** The amber light columns, the recessed door insets and the louvred wall panel give it the clearest identity of the circulation spaces (photos 20 to 22).
- **The side corridor's arched frames and chevrons.** They give rhythm and direction (photos 23, 24).
- **The service stair and hatch.** The steel stair, the grate landing and the exterior hatch read as believable plant equipment (photos 30, 32).
- **The doorway work from the last pass** (D1, Gate 01). It already uses the concrete-frame language.

### Spaces that are too rectangular, narrow or repetitive

- **L0-C lower spine:** 65 x 5.5 x 3 m with identical wall panels and one light at the T-junction. It is the clearest example of a greybox corridor. Both ends look the same (photos 05 and 06 are almost interchangeable), which hurts orientation.
- **L4-F pad shaft:** a 10 x 11 m box with 16 m bare walls and no visual hint of what the pad does (photo 33).
- **B-A crawl stairs:** dark, plain and confusing. Two ramps behind a wall, one leading nowhere (photos 08 to 10).
- **L4-E upper entry:** an irregular open area with plain walls. It has no reason to be the shape it is (photos 31, 34).
- **L4-C side corridor:** good detail at the D3 end, but 50 m with the same treatment becomes repetitive toward the east end (photo 24).

### Ceilings and walls

- Most interior ceilings are a flat grid at +12 m (8 m clear on the main level) or +3 m (lower spine). There is no ceiling hierarchy, coffering, exposed structure or light slot anywhere except the goal chamber.
- **The thick roof slab from +12 to +20 m is unused depth.** It could carry vaults, clerestories, light wells or exposed beams over the main halls without changing any floor or route.
- Walls are mostly flat panel grids. The audition showed that recessed bays (concrete frame, kit panel inset) work well. None exist inside yet.

### Transitions and thresholds

- Transitions between rooms are plain wall openings with no change of material, height or light. Moving from the 9 m foyer into the 3 m spine is the one dramatic squeeze, and it happens without any framing.
- The crawl mouth and the side entry are important thresholds into the chamber, but they look like gaps rather than gates.

### Landmarks and orientation

- **Inside, the only true landmark is the receiver.** You can see it only once you are in the chamber.
- No space announces which route it belongs to. The lower, mid, side and upper routes all use the same wall and floor language.
- Some cues already exist and can be built on: colour temperature (warm amber in the mid hall, cool blue elsewhere) and painted numbers ("02").

### Monumental versus utilitarian

| Should feel monumental | Should feel utilitarian |
|---|---|
| GC goal chamber, GC-D receiver deck, the GC-E east wall | L0-C spine, B-A crawl, L9 service stair, L4-B links |
| L4-A mid hall (main ceremonial approach behind Gate 01) | L4-F pad shaft (a working shaft, but it can be dramatic) |
| L0-B foyer (9 m volume, currently empty) | EXT yard |

Today most spaces sit in the middle: plain and medium-scaled. The design work is to push each one clearly to one side.

### Awkward greybox leftovers

- The crawl west ramp and its dead-end landing at about 0 m.
- The isolated pillar in the foyer.
- The blank north wall of the mid hall at its east end, where the route turns north (photo 21).
- The editor showed an on-screen lighting warning ("your scene contains...") in the roof view. That means a light or reflection setup needs a rebuild or fix. It is a lighting housekeeping item, not geometry.

### Modest layout adjustments worth considering

These are options, not decisions. Each is listed with its consequence in [03_Construction_Roadmap.md](03_Construction_Roadmap.md).

1. Use the roof slab depth: raise parts of the mid hall, side corridor and upper hall ceilings into vaults or clerestories (no route change).
2. Break the spine into three bays with widened alcoves cut into the solid mass on its east side, and raise the ceiling locally at the T-junction.
3. Turn the crawl west ramp into a deliberate feature (a sump overlook into the chamber) or block it off.
4. Give the pad shaft ledges, vents and an updraft glow so it reads as an exhaust stack.
5. Put a real gate on the crawl mouth and the side entry.
6. Decide deliberately whether the 1.25 m receiver bridge stays a pinch point. That is a gameplay decision and needs playtesting.
