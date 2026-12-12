# Pass 2: Blue base facade fidelity

- **Level:** `Lvl_BRInduction_FacadePass`, a working copy that includes Pass 1.
- **Frozen milestone after Pass 1:** `Lvl_BRInduction_Milestone_Court`.
- **Script:** `Tools/Art/facade_pass.py`. Re-running it puts the original materials back, clears its own actors and rebuilds everything.

## What changed
The composition is unchanged: towers, spires, banners, insignia, the gantry, Gate 01 and the balcony all keep their shape and place. This pass changed how they are built and finished.

**Materials.** The swaps are per-actor overrides. The shared materials and meshes are untouched, and the original slots are recorded in `Saved/facade_overrides.json`.
- The gantry girders, braces and tower steel used a blotchy, stone-like metal. They are now a clean charcoal structural steel.
- The beige scanned concrete on the balcony fronts, the relay pier bases and the panel beside Gate 01 is now the same light cast concrete as the court. The base and the midfield now read as one facility.
- The tan portal frames on the balcony are now light steel.
- The olive wall intakes under the gantry are now steel, so they read as equipment rather than a separate colour.

**Structural joints on the gantry.** These are new geometry.
- Web stiffeners every 3.75 m on both girders. They follow the arched underside.
- A bolted gusset plate each side of every knee brace, where the brace meets the girder.
- A base plate with fins and bolts at each brace foot on the tower cheek.
- A steel bearing pad on a cast corbel under each girder end, so the girders visibly rest on the towers.

**North tower plinth.**
- The tower now stands on a cast plinth with a base course and a battered cap.
- Between the legs is a recessed louvre bay, with steel mullions, angled blades and one restrained blue line under the head.
- This replaces the stacked slab that sat directly on the ground.

## Assessment
**Better:**
- The facade now has one material family: light cast concrete, charcoal steel, and blue only on the banners and the team lines.
- The gantry looks like a fabricated steel structure, with joints you can believe, instead of shaded boxes.
- The north tower foot looks finished at player height.

**Still open:**
- The black chamfered shoes above the north plinth are still the original shapes. They work as buttress caps but are heavy.
- The south tower foot sits behind the entry vault and was left as it was.
- The deck above the gantry and the roof equipment belong to Pass 3.
- The gate interiors still use the warm kit panels. That is interior work for later.

## Images
- `01a`/`01b`: front, before and after.
- `02a`/`02b`: balcony and gantry, before and after.
- `03`: gantry joint close-up.
- `04`: north tower plinth.
- `05`, `06`: oblique views after the pass.
