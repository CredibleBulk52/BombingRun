# Induction asset audition: findings

The workshop level is `/Game/BombingRun/Maps/Lvl_BRAssetWorkshop`. You can rebuild it at any time with `Tools/Art/audition_workshop.py`.

- It has seven small studies, 40 m apart, under one neutral daylight rig.
- No arena level was touched.
- No source asset was edited. Materials are only swapped on the placed copies.

Screenshots: `Docs/Induction/Audition_00_Overview.png` through `Audition_07_Materials.png`.

Pack shorthand used below:

- **MB:** Modular Sci-fi Mechanic Base
- **BC:** SF Brutalist City
- **CL:** SciFi Cliff

## What works

1. **MB wall panels inside a concrete recess (study 01).**
   - The strongest result. Induction's flat Relay/Form concrete frames a 60 cm deep bay, and the MB WALL_07/08/09 panels sit inside it.
   - The concrete stays in charge of the shape, and the panels add machine detail only where you look closely.
   - The MB steel truss reads well as a lintel across the top of the opening.
   - Use for: base fronts, interior corridor walls, and the faces of the midfield gates.
2. **CL cooling drums and big pipes on a concrete plinth (study 04).**
   - These read clearly at distance.
   - The BC round vents set into a dark Ink band give a strong geothermal "plant" silhouette.
   - Use for: rooftops and the skyline over the bases. They suit the volcanic heat story.
3. **MB steel truss over concrete piers (study 06).**
   - CL bridge deck and fence on MB steel, carried by Induction concrete piers, gives a believable walkway.
   - Use for: elevated midfield routes and rooftop catwalks.
4. **CL stairs.** They are good open steel stairs. Use them for service routes, not main routes, because you can see through them.
5. **Materials (study 07).**
   - Induction Form, Cast and Graphite already beat the pack concretes for this look. Keep them.
   - The pack materials worth borrowing:
     - BC trim_01 (dark ribbed metal) for edges and copings.
     - MB Metal_01/05 for steel.
     - CL floor for walk surfaces.
   - The BC wall_01 to wall_04 materials are too beige and tiled and fight the cool concrete. Avoid them.

## Use with care

- **Doors (study 05).**
  - The MB door frame (khaki) and the MB bulkhead FRAME_03 have good detail, but the khaki paint clashes with Induction's bone and charcoal.
  - Use them with a material swap to Graphite or Ink, or as interior-only pieces.
  - The BC door frame is too plain to add anything.
- **BC pillars (study 02).**
  - Strong pieces, but the built-in red light strip is baked in and reads as a team colour.
  - They need an emissive swap per team, the same fix as the MI_emissive_Blue duplicate from the greybox work.
  - The dark finish suits a structural accent.
- **MB machinery and CL crates (study 03).**
  - Good close-up detail. The generator works as cover.
  - Most pieces are small (the barrels are under 1 m), so they become clutter at arena distances.
  - Use them in groups, against walls, inside bays, and never as a main cover line.
  - Build main cover from concrete blocks with a steel cap, as in study 03.

## Avoid

- BC `SM_floor_600_180` imports at 600 × 180 m (city-block scale) and shadowed the whole workshop. Don't place it.
- The BC tiled beige wall materials (see above).
- Letting any single kit piece set a wall's shape. Shape with Induction concrete first, then inset the kit.

## Recommendations for the next passes

- **Midfield:**
  - Concrete gate frames with MB panel bays and steel truss lintels.
  - Concrete-block cover with steel caps.
  - One raised walkway on steel and concrete piers, with CL fence.
  - Keep machinery for small clusters only.
- **Blue base interior:**
  - MB panels in recessed bays, with Ink and Graphite floors and CL floor material on walk paths.
  - MB bulkheads repainted Graphite for doorways.
  - Team emissive swaps on any lit trim.
- **Rooftops:**
  - CL drums and stacks on concrete plinths, with BC vent bands and CL catwalks and stairs.
  - Silhouette matters most here, so favour big, simple forms.
