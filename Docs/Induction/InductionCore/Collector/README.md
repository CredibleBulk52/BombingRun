# Induction | Collector and extraction finish

12 December 2026 · BlueFidelity · Z1 and the D4 door instance in Operations

[Lower chamber](01_Bore.jpg) · [Roof](02_Collector.jpg) · [Player views](03_Play.jpg) · [D4](04_Door.jpg) · [Cameras](cameras.json) · [Check results](verification.json)

The 18 pairs are game-view captures from the working level before construction and after integration and reload. The full-size JPEGs in [before](before) and [after](after) use identical position, yaw and pitch for each pair. Exposure, sky and animation phase vary. The door is in its editor rest pose. The close machinery views are inspection cameras below the walkways. They are not suggested player routes.

## What changed

**Thermal extraction.** The previous heat material used the same cell-based blinking shader as signal lamps. The signal master remains untouched. Only the heat slots on the existing dynamo, low return wall and end manifolds use the new continuous element shader. The replacement bore has a clamped quench collar, two return bands, segmented heat shoes, three preheaters with tie rods and 12 stepped extraction wells. The grate is now a set of load-bearing channels, beveled bearing bars and cross-ties with bolted splice plates. Closely spaced screens hid the wells at oblique angles in the first study. Wider spacing and four small warm lights restore the reading of the heat below.

The bed uses a shallow irregular mesh and a deterministic 2048 × 2048 packed texture. The R and G channels carry independent periodic noise, B encodes distance to a warped fracture and A carries finer turbulence. World-space sampling, two sizes of crust, slower advected currents, faster shear, a viewing-angle offset and short expanding ripples separate the hot channels from the crust. Heated steel has its own lit oxide response and roughness. The heating elements use smooth temperature modulation. Turbulent translucent plumes and sparks are limited to individual vent locations below the galleries. These are feathered additive surfaces, with no full-screen refraction or fluid simulation.

**Collector.** The rectangular drop is the controlling dimension. The replacement surround steps back into deep fan housings at the two ends. Six turning impellers have protective spiders, hubs and concentric guards. The long sides carry three-phase conductors on insulated supports, deep clamps and underside vents. The roof treatment is a band of low maintenance covers with keyed corners, inspection slats and caution markings. Maximum cover elevation is about 8 cm above the 20 m roof. It is visual only. The existing rooftop machinery, goal, receiver, gallery decks, bridge, spawns and scoring logic remain in place.

**D4.** The Operations instance is scaled 1.71 along Y. Its mesh leaves are turned 90 degrees, so that scale was being applied to their thickness. Each leaf now has world scale (1.6416, 1.25, 1.5914). The shared Blueprint, other instances, trigger, casing and slide motion are unchanged. Regenerating the wing from the original construction script alone would restore the faulty scale. The `door()` helper in `Tools/Art/InductionCore/collector.py` reapplies the local correction.

## Assets and performance

- Existing pump hall `SM_PH_FanRotorZ` with a custom world-Y pivot shader, Modular Sci-Fi Mechanic Base ceiling brackets and SciFi Cliff flanged pipe fittings and service details. The existing collector's secondary roof infrastructure is retained in the rebuilt mesh. No additional marketplace download was made.
- Reused Transformer Hall metals, copper, porcelain and lamps, Surfaces2 structural finishes and the Scientific Brutalist City trim. No existing asset was overwritten. New work lives in `/Game/BombingRun/Induction/Collector`.
- Three static assemblies use 208,920 triangles for the bed and well hardware, 164,960 for the collector and 62 for localized effects. Counts exclude separately mounted kit pieces and replace two older meshes. The 35 new actors include six local lights without dynamic shadows. Shader time drives the rotors and heat. No per-frame Blueprint logic was added.
- The live DX12 editor rendered the materials. On the PCD3D_SM5 path for the custom materials, including the fan, Unreal logged a first-attempt FXC crash, intermediate cross-compilation and diagnostic X3508. No DX11 runtime was tested. SM5 compatibility remains unresolved. Validate a packaged build on the target hardware before claiming renderer support. Profile GPU time, translucency, shadow cost, high-angle grate aliasing and the two-base case in a full match. These captures do not establish frame cost.


## Checks after reload

The [steam](Steam.webp), [molten surface](Flow.webp) and [collector fans](Fans.webp) sequences each sample 12 editor frames at approximately 667, 680 and 569 ms per frame respectively. Use these to inspect how the effects evolve. They undersample the rotation and cannot show real-time smoothness. The moving crust breaks up around hot pockets, vapor pulses at separate outlets and the fan blades move behind stationary guards. The plume geometry tops out at −5.32 m.

- The saved working map has 1,788 actors. 1,751 pre-existing actor records matched on the surveyed fields including transform, visibility, collision flag and mesh reference where applicable. These checks do not compare every property. The two retired visual actors remain hidden. All 35 added actors have collision disabled and no added primitive blocks movement.
- Across 14 Z1 and 14 Z3 paths, 968 and 402 floor samples respectively retained the same impact positions. On 39 shared edges the trace selected a neighboring existing surface at the same point.
- The collector mesh triangle bounds and the separately mounted equipment clear the 15 × 20 m prism at X 104–119 m and Y −10 to +10 m. All 25 downward capsule results matched. The center sample still reaches Blue_Goal at Z +10.1 m below the opening. The other 24 were clear. All 12 pit samples, surveyed objective bounds and transfer shaft checks matched.
- The 24 firing rays and 24 sphere sweeps using the Pawn profile matched the baseline. Twenty paths were open and four grazed the existing goal rim. These are geometry checks. Live ball physics, scoring, death and reset, a player drop from the roof and multiplayer replication still need in-match verification.
- In Play In Editor the player approached D4 from both sides. At the 52.5 m door plane, each leaf had already moved 2.565 m. The opening was clear by X 48.50 m and 56.54 m on the respective runs. Both traversals completed and the leaves returned to rest after the player left.

## Recovery and reproduction

The [pre-pass milestone](../../../../Saved/Milestones/2026-12-12_PreCollector/BlueFidelity.zip) contains just the working map. Back up any subsequent edits and close the editor before restoring its .umap to Content/BombingRun/Maps. The pre-pass SHA-256 is `9de727e8f6e6cafadfa5a33f60ebc1d636bacd3d2b9defb405b7e5e5cb4b0150`. The integrated map SHA-256 at handoff is `5db8e035f2ed8f69989be2672481a51a7ab7169d6297b9568c81b7d570241d35`. The new assets can remain in place when restoring the original map.

The [construction script](../../../../Tools/Art/InductionCore/collector.py) uses the study map /Game/BombingRun/Maps/Induction_Studies/Lvl_BRInduction_Collector. The study and working level share the new assets, so back these up before rebaking. With PIE and Multi-User off, run the following in Unreal Python once per mode, starting in the study.

```python
import runpy
runpy.run_path("C:/Dev/BombingRun/Tools/Art/InductionCore/collector.py", init_globals={"MODE": "field"})
```

Use `field` for a missing texture, `shades` for the five thermal materials, `impeller` for the rotor material, `bake` to build the mesh assets, then `place` to refresh the level actors and D4 correction. Only `place` also accepts the working map. Inspect and save the map separately. The placement pass replaces its own Kiln actors.
