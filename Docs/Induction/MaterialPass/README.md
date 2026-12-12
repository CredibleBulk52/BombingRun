# Induction: Hybrid lighting baseline and material pass (Dec 2026)

Working level: `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity`. Nothing here is committed yet.

## Lighting
- **Hybrid** lighting is now the working baseline in the BlueFidelity level, not only in the study level.
- **Sun:** pitch −28°, yaw 90°. The sun runs across the arena (along Y), so it rakes the blue and red fronts at the same angle. Neither team looks into the sun, and both fronts get matching shadow. Compare `after_1_facade` with `after_2_redfacade`.
- **Scope:** every rendering setting sits on actors in the Induction level (post-process volume, sky, sun, fog). Project-wide defaults were not touched.
- **Recoverable baseline:** `Lvl_BRInduction_Milestone_PreHybrid` is a full copy of the level from before this pass, with the old lighting and the old materials.

## Materials: what changed
- **New master material and 13 instances** in `/Game/BombingRun/Induction/Surfaces2`. They are built by `Tools/Art/surface_materials.py` from `surface_shader.hlsl`. The shader adds:
  - world-aligned mapping with a fixed real-world texel density, so stretched kit pieces no longer smear;
  - anti-tile variation, which breaks up visible texture repeats;
  - a large-scale tone and roughness variation on concrete;
  - procedural formwork joints and tie holes, but only on plain boxes and cylinders (see below).
- **3 "_Authored" twins** of FormConcrete, CourseConcrete and Graphite, with the joint grid switched off. Hand-modelled meshes have slightly leaning faces, and the procedural grid drew diagonal lines across them. Rule: **procedural joints only on Cube or Cylinder meshes; authored meshes get the twin.**
- **325 material slots** in the blue exterior and midfield (x ≥ −4000) now point at the new instances. These are per-actor overrides in BlueFidelity only. Marketplace and shared source assets are unchanged. The red base front keeps its old materials for now.
- **Painted metals** (SteelDark, SteelLight, Ink, Cobalt, Bone) were brought back to the sheen of the originals, about 0.3–0.5 roughness, after the comparison showed problems:
  - My first, rougher version read as grey haze under the sky light.
  - It also made the dark Ink panels navy, which flattened the two-tone look.

## How to revert
- **Materials only:** run `material_pass.py` with `STAGES:['revert_materials']`. It restores every slot from `Tools/Art/material_pass_record.json` and then deletes that file.
- **Everything:** open `Lvl_BRInduction_Milestone_PreHybrid`.

## Before and after
`pair_1..8.jpg` put each before and after side by side. "Before" means the same level, with the same lighting and camera, and all 325 slots reverted.

| View | Verdict |
|---|---|
| 1 Blue facade | Close to the original. Concrete is a touch more even; the steel trim is unchanged. |
| 2 Red facade | Unchanged by design. Shows the sun is symmetric. |
| 3 Tower, player height | Concrete bands and pilasters are cleaner, with real tie holes. Ink panels are dark again. Faint streaks remain on the sloped vault face. |
| 4 Midfield floor | Subtle variation per slab; no wet look and no new repetition. |
| 5 Structural steel | Matches the original sheen. Some trusses read slightly flatter in the sky light. |
| 6 Three-quarter | A cohesive, modest change; the silhouette reads the same. |
| 7 Midfield at player height | Floor slabs read as concrete with joints, not as a flat tile texture. |
| 8 Overview | No visible tiling at distance. |

**Honest critique:** this is a modest refinement, not a dramatic change. The biggest wins are:
- consistent texel density;
- no stretched textures;
- tie and joint detail on the plain concrete boxes.

The diagonal-seam bug on the tower vault was found and fixed during review.

**Caveat:** after the level is re-saved, streamed sublevels reload for about a minute. Shots taken in that window show missing pieces or sky through doors. All the final shots were taken after it settled.

**Finding:** earlier "before" shots were darker than the true originals because Lumen and lighting had drifted between sessions. That made my first comparison unfair. Every "before" shot was retaken in the current lighting.

## Environment ideas (not implemented)
- **Lava:** replace the flat lava planes with layered crust and glowing channels. These are the kill plane at z −2050 and the flank heat basins.
- **Caldera rim:** use SciFi_Cliff `SM_rock_01/02` and the large cliff modules to form a continuous rim, instead of separate rocks.
- **Skyline:** SF_Brutalist background buildings and circular towers for distant massing. Its Bridge, Tunnel and Pipe pieces for mid-distance industry, outside the play space.
- **Surfaces:** Megascans surfaces for the lava crust and the cliff faces.
- **Effects:** Modular_Scifi VFX, such as steam and heat shimmer, over the vents and the lava.
