# Induction lighting study

**Question:** how much of the "Space Engineers build" impression comes from lighting and presentation rather than from the architecture?

**Rules for the study:**
- No geometry was touched.
- No materials on geometry were changed.
- No decorative assets were added.
- Only the sun, the skylight, the fog, the sky-dome tint, post-processing and (in Volcanic) a few warm fill lights changed.

## Short answer

- **Lighting helps, but only part of the way.** Bounce light, a lower raking sun and less bloom give the towers, rock walls and recessed panels real shape and depth. I'd estimate it closes about a third of the gap to a professionally authored look.
- **The rest is not lighting.** The elevated overview shows the remaining causes most clearly, and they look the same under every treatment:
  - the flat lava and yellow ground planes;
  - large single-tone block volumes, such as the red-side roof field with its plain cylinders;
  - the same tile repeating across big surfaces.
- **Recommendation: Treatment 4, Hybrid.** It builds on the late-afternoon sun and keeps the arena as bright and readable as it is today.

## What was made

The baseline level `Lvl_BRInduction_BlueFidelity` was never edited. Each treatment is a duplicate of it:

| Level | Treatment |
|---|---|
| `Lvl_BRInduction_Light_Daylight` | 1 Industrial daylight |
| `Lvl_BRInduction_Light_Volcanic` | 2 Volcanic atmosphere |
| `Lvl_BRInduction_Light_Afternoon` | 3 Dramatic late afternoon |
| `Lvl_BRInduction_Light_Hybrid` | 4 Hybrid, developed after reviewing 1–3 (recommended) |

- **Build script:** `Tools/Art/lighting_study.py`. To rebuild a treatment, run it with `BUILD=['Hybrid']`.
- **Study assets:** `/Game/BombingRun/Induction/LightStudy`. This holds a tintable copy of the sky material plus one tint per treatment.
- **Baseline values:** recorded in `baseline_settings.json`.
- **Restoring the baseline:** just open the baseline level. Nothing in it changed.

**Lumen:**
- Lumen bounce light and reflections are switched on only inside each study level, through its post-process volume.
- The project default is unchanged: no global illumination, screen-space reflections, virtual shadow maps off.

## Cameras

All shots are 2257×1582 at 90° FOV, taken in the editor viewport after the lighting settled.

| Camera | Position | Pitch / yaw |
|---|---|---|
| Blue facade | (−2500, 0, 2600) | −6 / 0 |
| Midfield, player height | (−1600, 1100, 175) | 0 / −8 |
| Elevated overview | (−3500, −13500, 8500) | −33 / 72 |
| Sheltered gate passage | (5150, 150, 175) | 0 / 195 |

**Files:**
- Individual shots are `<n>_<treatment>_<camera>.png`.
- Side-by-side sheets are `compare_1_facade.jpg` … `compare_4_sheltered.jpg`.

## Settings

All four treatments share these settings:
- Lumen GI and reflections, quality 1.0
- bloom 0.35 (baseline 0.8)
- vignette 0.22 (baseline 0.4)
- AO intensity 0.55, AO radius 120
- auto exposure 0.3–3.0 (same as baseline)
- sun shadow distance 26000

| | Baseline | 1 Daylight | 2 Volcanic | 3 Afternoon | 4 Hybrid |
|---|---|---|---|---|---|
| Sun pitch / yaw | −32 / 28 | −48 / 42 | −36 / 24 | −17 / 68 | −26 / 68 |
| Sun intensity / colour | 4.25, near white | 5.2, 5600K | 3.2, 7400K | 6.2, 4250K | 5.6, 4800K |
| Skylight | 1.15 | 1.05, neutral-cool | 1.30, cool | 0.85, cool | 1.15, cool + warm lower hemisphere (lava bounce) |
| Height fog density | 0.018 | 0.010 | 0.020 + low second layer, volumetric | 0.012, warm sun glow | 0.012, warm sun glow |
| Exposure bias | 0 | 0 | +0.15 | +0.1 | +0.35 |
| Grade | sat 0.97/0.93 | neutral, contrast 1.06 | cool shadows, warm highlights | stronger split, contrast 1.10 | gentle split, contrast 1.06 |
| Extra | – | – | 8 warm point lights at the basin edges | – | Lumen skylight leaking 0.15, local-exposure shadow contrast 0.65 |

## Evaluation

### Baseline
- **Strengths:**
  - bright and very readable;
  - the sheltered passage is well lit.
- **Problems:**
  - without bounce light, every shaded surface gets the same flat sky fill, so recessed panels lose depth;
  - the sun at yaw 28 hits the blue front nearly head-on, which flattens it;
  - bloom 0.8 softens the light strips.
- This flat, evenly lit look is a large part of the "build game" feel.

### 1 Industrial daylight
- **Strengths:**
  - clean and correct;
  - the shadows under walkways and the tower bases now have soft bounce, which gives proper contact.
- **Problems:**
  - the high sun keeps shadows short, so the facade still reads mostly flat;
  - covered spaces came out noticeably darker than the baseline.
- **Verdict:** a safe upgrade, but not a strong identity.

### 2 Volcanic atmosphere
- **Strengths:** the cool sky and slightly heavier air give some sense of place.
- **Problems:**
  - the warm light from the basin barely reads, because the lava is a flat plane well below the deck;
  - the fill lights mostly wash the cliff undersides;
  - the cool grade makes the white concrete look grey-blue and lowers contrast between the team colours and the architecture;
  - volumetric fog is the most expensive option and added little at this density;
  - the sheltered passage is the darkest of all five.
- **Verdict:** the weakest result for its cost.

### 3 Dramatic late afternoon
- **Strengths:**
  - the biggest jump in quality: the towers, chimneys, rock strata and gantry trusses all become sculpted;
  - shadows describe the forms;
  - the warm sun against a cool sky gives the arena a time and a place.
- **Problems:**
  - at pitch −17 the shadows across midfield are very long, and players crossing them would be hard to see;
  - the white concrete turns sandy;
  - the sheltered passage is too dark.
- **Verdict:** the best look, but not yet playable as it is.

### 4 Hybrid (recommended)
- **What it keeps from Afternoon:**
  - the raking sun direction;
  - the cool/warm contrast.
- **What it changes:**
  - the sun is a little higher, so midfield shadows are shorter;
  - the sun is less orange, so the concrete stays white;
  - the lava becomes a warm light from below, using the skylight's lower hemisphere, so undersides pick up the basin colour equally for both teams;
  - it adds a readability floor for covered areas.
- **Results by camera:**
  - **Sheltered passage:** back to baseline brightness, but now with depth in the panelling.
  - **Facade:** bright and clearly modelled.
  - **Midfield:** readable, with defined shadows.
- **Verdict:** the best balance of quality and competitive clarity.

## What lighting could not fix
These show up in every overview shot:
1. **The lava and basin floors** are flat, single-colour planes. No light makes a flat plane read as a molten basin. It needs a proper lava surface or terrain.
2. **The red-side roof field and other large single-tone volumes** have no breakup at a distance.
3. **Big surfaces repeat the same small tile**, which reads as a "building block" texture at range.
4. **The sky dome is a static painted texture.** It is fine at eye level but looks pasted on from above.

## Notes for the next step
- **Team fairness:**
  - Induction is point-mirrored, so a sun at yaw 28 or 68 lights the blue front and leaves the red front backlit. The baseline has the same issue.
  - Before adopting any treatment, I suggest turning the sun to about yaw 90, so it travels sideways across the arena and rakes both fronts equally.
  - Then compare the red facade from the mirrored camera (2500, 0, 2600, yaw 180).
- **Performance:**
  - Lumen is the main cost added in every treatment. Volcanic's volumetric fog is extra.
  - It should be measured in play (`stat unit`, `stat gpu`) before Lumen is turned on project-wide.
  - Each study level carries its own override, so nothing else is affected yet.
- **Bloom and vignette:** lowering bloom to 0.35 and vignette to 0.22 helps whichever treatment wins, and is worth adopting regardless.
