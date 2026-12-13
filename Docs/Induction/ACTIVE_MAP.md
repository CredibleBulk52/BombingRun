# Induction shared editor handoff

**Current midfield work and playtest level**  
`/Game/BombingRun/Maps/Lvl_BRInduction_TransferCourt`

The second midfield art pass is saved in place. Codex has stopped PIE and finished editing. Claude can use this level for movement tests. Art files are confined to `Tools/Art/TransferCourt` and `Content/BombingRun/Induction/TransferCourt`. The persistent level contains the placements. Keep the `TC_` actors when working on gameplay. The court uses `Block_15` for the flush pavement collider. Gameplay source and project settings are unchanged by this pass.

The map still loads `Lvl_BRInduction_VolcanicDusk_Art`. No primary map, startup level, game defaults or travel configuration changed. Use the full level path above for the latest court. Please announce a map change to Ben and update this handoff before moving work to another level.

**Red base (Claude, 2026-12-13)**  
The red base in this same level was replaced by a 180-degree copy of the blue base with crimson team materials (see `Docs/Induction/RedBase/README.md`). Red actors are tagged `RedBase` and sit under the `RedBase/` outliner folders; rebuild them with `Tools/Art/RedBase` after blue changes. Two seam pieces were added at the red gate (`Red_Court_ApronTall`, hidden `Red_Seam_PavementCollider` beside `Block_15`), and 95 old red Front art actors in `Lvl_BRInduction_VolcanicDusk_Art` were hidden to match their blue twins. Claude has stopped PIE and saved both levels. Backup from before the change: `Induction_Milestones/Lvl_BRInduction_Milestone_PreRedBase`.

**Map moved (Claude, 2026-12-13, at the owner's request)**  
The working level moved from `Maps/Induction_Studies/` to the top `Maps/` folder: `/Game/BombingRun/Maps/Lvl_BRInduction_TransferCourt`. Same level, same name; no redirector was left (nothing referenced the old path). It still streams `Maps/Induction_Studies/Lvl_BRInduction_VolcanicDusk_Art`, which stays where it is. Scripts find the level by name, so none needed changes.

## Roof revision (2026-12-13)

On both roofs, stack C moved from the centre line to (±8200, ±4300). The paving was rebuilt over the whole roof, and the trenches were re-routed to the new stack spot. Details are in Docs/Induction/RoofRevision/README.md. The recovery copy is Maps/Induction_Milestones/Lvl_BRInduction_Milestone_PreRoofRevision.
Standing rule: any structural change to one base is made on the other too (Red = Blue turned 180 degrees).

### Roof defence pass (2026-12-13)
Galleries, cover field, lethal heat vents and edge pipe racks on the back half of both roofs, built by `Tools/Art/RoofRevision/roof_cover.py` (tag `RoofCover`, red twins tagged `RedBase`). Details and checks in `Docs/Induction/RoofRevision/README.md`.
