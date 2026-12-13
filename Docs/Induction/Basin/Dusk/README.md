# Induction | Volcanic Dusk

See the [second environment pass](../Afterglow/README.md) for current views, asset details and play checks. This page records the first pass.

Open `/Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_VolcanicDusk` in Unreal. Its private always-loaded art level ends in `_Art`. Keep both together. BlueFidelity and its original shared art level remain the source maps. This build supersedes the offline skyline proposal for this study.

![Blue from midfield](Jupiter.png)

Jupiter hangs above the Blue approach. The split summit marks the negative Y flank and the extraction plant marks positive Y. A low sun crosses the arena from the caldera side. The weather and suspended ash make this a fictional industrial moon inspired by Io.

| Editor capture | Camera XYZ in metres | Yaw and pitch in degrees |
| --- | --- | --- |
| [Jupiter](Jupiter.png) | −17, 0, 8 | 0, 17 |
| [Blue excavation](Basin.png) | −26, −119, 49 | 46, −13 |
| [Rift](Rift.png) | −8, −40, 10 | −101, 5 |
| [Split summit](Caldera.png) | 0, −42, 8 | −99, 21 |
| [Extraction plant](Extraction.png) | 0, 43, 7 | 106, 8 |

## Construction

Blue's roof spans X 53.01 to 145.99 m at Z 20 m, Y ±54.99 m. Fins project to ±57.4 m. A half turn about midfield maps this to X −145.99 to −53.01 m for the eventual Red roof, reversing Y too. The existing shorter Red shell remains in place. Rock cuts, buttresses and pipe returns use that same rotation. Future Red construction should recheck the contacts when its final walls are available.

The three terrain bands reach 1.34 km. Large closed SciFi Cliff meshes carry the cuts and retaining assemblies. The original FallZone still triggers at −15 m. Its display mesh is hidden and the animated lava surface lies 3 cm below the trigger. The study retires the old flank surfaces, escarpments, orbital sky and ten legacy backdrop props.

Epic volumetric clouds drift across the direction-sampled Jupiter atlas. Cloudz Hi5 supplies one fixed low cloud bank. Animated volume sampling produces the sustained plume and local vents. The existing cinder material supplies sparks. The explosion clips were left out. The two optional dolerite faces would add local fracture detail where the rectangular side walls are still conspicuous.

The outer lava bed stays fixed. One mesh contains 152 gas vents at heat peaks recorded in `vents.csv`. A vertex shader raises and collapses individual domes. A separate depth-tested refraction layer covers the air between −15.03 and −8.53 m outside the core. Both effects have collision disabled. The distant summit lava stays still while the ash plume moves.

The [construction script](../../../../Tools/Art/InductionBasin/dusk.py) targets this saved pair of levels and the private assets in `/Game/BombingRun/Induction/Dusk`. Keep the Jupiter and Cloudz Hi5 imports. With the persistent level current and PIE stopped, run the following in the Unreal Python console to check the saved setup.

```python
import runpy
d = runpy.run_path(r"C:\Dev\BombingRun\Tools\Art\InductionBasin\dusk.py")
print(d["verify"]())
```

`d["build"]()` reapplies the authored placements and materials and saves the study. It reuses existing terrain mesh packages. It does not create the initial map copies or propagate changes back to BlueFidelity.

## Local verification

The gas vents and air layer bring the total to 133 Dusk actors with the same 105 blocking meshes. Checked both flanks in PIE with refraction quality 2. The original timing samples below predate these effects.

- Reloaded the study and checked 131 Dusk actors, including 105 blocking static meshes. Paired excavation and retaining bounds agreed within 1 mm. Unreal Map Check reported zero errors and zero warnings.
- In single-player PIE, ran about 10.7 m on each roof, 11.1 m across the bridge and 19 m through the Blue gateway. The yard launch pad reached the roof. Four low-gravity jumps gained about 10.2 m above the deck and landed.
- Observed the ball and teleport disc rebound at the rear cut. A loose ball returned home after leaving the catwalk and the pawn respawned after falling behind the base.
- Short editor PIE samples of 120 frame intervals per view gave median and 95th percentile times of 11.6 and 13.0 ms at the plant, 14.3 and 15.7 ms at the caldera, and 17.1 and 19.9 ms facing Jupiter. Profile the midfield view on target hardware before promotion.
- A separate shader log warning affects the existing shared `M_Metal_Grille_3` material on SM5. Some original grilles can display the default material. The new exterior meshes do not use it.
- Multiplayer, final Red route parity and packaged performance remain unverified.
