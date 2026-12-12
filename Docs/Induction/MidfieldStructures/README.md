# Midfield structures pass

Level: `Lvl_BRInduction_MidfieldProto` (a copy of the approved relay deck level).
Script: `Tools/Art/midfield_structures.py`. It is safe to run again; it clears and rebuilds its own actors.

## What was built, and how each one adapts the relay deck language

| Structure | Role | Adaptation |
|---|---|---|
| Red relay deck | Mirror of the approved deck | Same construction with red team lines. Red has no vault, so the girders bear on the red tower block, with extra stiffeners. |
| Blue and red gate ramps + 4 m gate decks | Heavy, short approach into each gate | A cast "podium": dark cheek walls with vertical joints, a team-coloured line along the nosing, tread plate in three lanes with guide strips, toe and threshold plates, a barred service trench in the deck, vent kits in the cheeks. |
| North and south side catwalks | Long, light span over the pit | A steel girder bridge: two plate girders, panelled tread, team line split at the centre with a brass divider, rails, cross beams. Three slender cast piers drop to the heat basin; the two existing big columns become fluted anchor piers with brass collars. |

They share the materials (cast concrete, graphite, ink, brass, team light lines), the jointing rhythm, and the "trim nosing + dark slot + light line" edge from the relay deck, but each has its own weight: the deck is a bridge, the gate ramps are masonry, the catwalks are steelwork.

## Prototype open points addressed
- Dark underside: the soffit is now lighter concrete and each deck has a soft fill light.
- Red deck bearing: girders now land on the tower block instead of ending in the air.

## Gameplay envelopes
All new art has no collision. The old greybox blocks are hidden but keep their collision, so every walkable surface, rail and ramp angle is exactly where it was. Art sits on or just inside those surfaces (within about 1 cm).

## Shared meshes
Two shared art meshes overlapped this work. They were not edited. The script copies the parts it keeps into new meshes in `/Game/BombingRun/Induction/Midfield/` and hides the originals in this level only. The shared SpatialArt level was not changed.

## Revisions made after inspection
- The steel grille material read as a grey checkerboard at playing distance, so the catwalk tread and the trenches now use tread plate and steel bars.
- Added dark stiffeners along the catwalk girder faces so the long span has rhythm from the court.

## Open points
- The red gate ramp reads quite dark because the red base is dark overall; it may want a little fill light when the base facades get their pass.
- The catwalk piers stand in the heat basin; their bases could get a heat-stained collar when the hazard channels get their pass.
- The small floating box near the blue vault (in a shared mesh) is still there; it belongs to the base pass.

## Images
01 overview, 02a/b blue gate ramp before/after, 03 red gate ramp, 04a/b south catwalk before/after, 05 catwalk piers from the court, 06 north catwalk and red relay ramp, 07 red relay deck from the court, 08 red relay underside, 09 blue gate deck top.
