# Induction · Volcanic Dusk

Open `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_VolcanicDusk` with its always-loaded `_Art` level. This is the second environment pass. The original arena and Blue Fidelity remain separate.

![Summit over the basin](Summit.png)

## From the arena

The lava lights the undersides of the bridge, pipe supports and excavated walls. Cooler light on the roofs keeps the team colours legible. Jupiter marks Blue, the summit marks the south side and the extraction towers mark the north. The near lava has local refraction and rising gas blisters. The distant lava stays fixed under the moving ash column.

![Blue approach from midfield](Midfield.png)

![Entire facility from above the plant](Facility.png)

## Review cameras

The captures are 1920 × 1080 editor views. Positions are in metres, rotations in degrees.

| View | X, Y, Z | Yaw, pitch |
| --- | --- | --- |
| [Blue from midfield](Midfield.png) | -17, 0, 7 | 0, 16 |
| [Caldera and the near vents](Caldera.png) | -7, -43, 10 | -102, 2 |
| [Summit and ash column](Summit.png) | 0, -44, 7 | -101, 18 |
| [Extraction plant](Extraction.png) | -5, 43, 7 | 106, 12 |
| [Blue roof](BlueRoof.png) | 100, -32, 22 | -127, 5 |
| [Red roof](RedRoof.png) | -85, -29, 22 | -37, 4 |
| [Core aperture](Core.png) | 130, 0, 4 | 12, 84 |
| [Straight up](Zenith.png) | 0, 0, 6 | 0, 89.85 |
| [Retaining wall and pipework](WestCut.png) | 11, -98, 14 | 27, 0 |
| [Blue approach](BlueApproach.png) | -10, -23, 6 | 16, 7 |
| [Red approach](RedApproach.png) | 10, 23, 6 | -164, 7 |
| [Entire facility](Facility.png) | -30, 211, 122 | -79, -28 |

## Assets and construction

Both owned Quixel Volcanic Dolerite Cliff scans were imported at High, [11.04 m](https://www.fab.com/listings/34b3862f-13bd-48f8-9dde-20ebe071f7a2) and [8.51 m](https://www.fab.com/listings/af22b673-1500-4f2d-a5ff-de338b1d35ad). Fitted sections retain the scan UVs. Continuous rock shelves support the cut faces, talus and industrial footings. Red uses the future rotated Blue footprint while the current Red building remains unfinished.

Three fixed [Cloudz Hi5](https://www.fab.com/listings/428cf73d-0ab3-48f3-a19a-471bd3bb94b5) volume banks add depth beneath the moving cloud layer. [Jupiter](https://www.fab.com/listings/2444443a-b634-4e12-9d09-49580d66d7ec) remains in the sky. The sculpted summit and animated ash material are specific to this view.

The saved mesh packages are in `/Game/BombingRun/Induction/Dusk`. The [study builder](../../../../Tools/Art/InductionBasin/dusk.py) calls [afterglow.py](../../../../Tools/Art/InductionBasin/afterglow.py) in the loaded study. Allow all three volume bounds to resolve before rebuilding. The scan extraction, relief fitting, strata and summit scripts live alongside it.

## Local checks

- Reopened the study and checked the cloud dimensions. Map Check returned zero errors and warnings. The straight-up view showed no projection pinch.
- Checked 242 environment actors, including 167 solid mesh actors. Bounds for 45 new opposing pairs matched under a half-turn within 1 mm. This checks the surroundings only.
- In Play in Editor, crossed the bridge, entry, ramp and both main roof lanes. Four jumps reached 9.99 m above Blue's roof and landed on it. The intended openings still allow a drop from the forward roof lanes.
- One additional Blue rear-roof run stopped short near X 123.7, Y −30.3 m. Three repeats cleared the same line, as did a player capsule sweep. Recheck with multiple players.
- The live ball rebounded from each rear cut. Visibility and projectile traces agreed at 15.40 m on both sides. Capsule sweeps blocked on both faces.
- Sampled motion in play from the bridge. Near vents and summit ash changed over time. The heat shimmer is subtle at bridge distance. Two 110-sample play sessions at 3494 × 1422 gave median frame times of 16.8 ms looking across the lava and 19.5 ms looking at the plume, with 95th percentiles of 21.1 and 25.2 ms. These are short editor samples. Packaged performance and multiplayer remain unverified.
