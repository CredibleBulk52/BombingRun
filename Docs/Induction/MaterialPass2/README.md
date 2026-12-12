# Induction material pass 2: right tower, structural metal, material contrast

Level: `Lvl_BRInduction_BlueFidelity`. The state before this pass is saved as `Lvl_BRInduction_Milestone_MaterialPass1`.
Script: `Tools/Art/material_pass2.py`. Each change has a revert stage and a record file.

## Right tower (the main fix)
The right tower's inner face looked unfinished because of a gameplay block, not because of its materials. Both towers use identical materials.
Block_92 is the collision volume for that tower. Its faces stood 23 cm out from the tower's concrete, so its plain ribbed texture covered the tower up to 30 m. On the left tower the matching blocks sit inside the wall, where they can't be seen.
- Fix: Block_92 is no longer drawn. Its collision is unchanged, so gameplay is the same.
- Shots: `cmp_innerR.jpg` (before/after), `cmp_towerR.jpg`, `cmp_towers_after.jpg` (left vs right).
- Revert: stage `revert_tower_blocks`.

## Structural metalwork
- The gantry knees, trusses and frames used the older worn Foundry trim, which has rust streaks and a dull look. They now use a new clean mid-grey painted steel, `MI_S2_Structural`.
- The older ribbed Foundry cladding on hand-built meshes now uses `MI_S2_Cladding`.
- 22 material slots changed, all from x -4000 upward. Gameplay Cube blocks keep their own materials.
- Painted steel (SteelDark, SteelLight, Ink) now shows more of its plate texture: stronger surface relief and roughness variation. The average sheen is the same, so the grey haze from the earlier attempt is not back.
- Shots: `cmp_steel.jpg`, `crop_steel_a.jpg`.
- Revert: stage `revert_materials`.

## Material contrast
- Tower core plating is darker and cooler, with a satin finish, so it separates from the light cast-concrete pilasters.
- Light trim steel (`SteelLight`) is lighter and more neutral, so it separates from the blue-black steel.
- Concrete and the overall palette are unchanged. No added weathering, no decoration, and no general darkening.
- Shot: `cmp_facade.jpg`. From a distance the change is deliberately small.

## Still open
- The left and right tower shots taken before this pass are in `cmp_towers.jpg` and `cmp_inner.jpg`.
- Lumen performance has not been measured yet.
