# Blue base interior survey

This is a read-only survey of the Induction blue base interior. It records what is built today and proposes an architectural direction before any interior construction starts. Nothing in the arena was moved, added or saved while making it.

- **Map surveyed:** `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity` (with the `Lvl_BRInduction_SpatialArt` sublevel streamed in)
- **Method:** a collision scan on a 25 cm grid (vertical ray chains through every collider), so every dimension comes from the real geometry rather than actor names. Then 31 editor photos under the current working lighting.
- **Date:** 11 December 2026

## What is in this folder

| Item | What it shows |
|---|---|
| [plans/P-B_basement_-5m.png](plans/P-B_basement_-5m.png) | Basement: the crawlway and the goal chamber floor ring (-5 m) over the pit (-13 m) |
| [plans/P-0_lower_0m.png](plans/P-0_lower_0m.png) | Lower level 0 m: centre door D1, foyer, lower spine, north stair, crawl stairs |
| [plans/P-4_main_+4m.png](plans/P-4_main_+4m.png) | Main level +4 m: the three upper doors, the halls, galleries, receiver deck and goal |
| [plans/P-R_roof_+20m.png](plans/P-R_roof_+20m.png) | Roof +20 m with the hatch, the shaft and the opening over the receiver |
| [plans/route_diagram.png](plans/route_diagram.png) | How every approach converges on the goal chamber |
| [sections/](sections/) | Five true-scale sections (A to E), cut lines marked on every plan |
| [photos/](photos/) | 31 labelled photos, plus `_contact_sheet.jpg` |
| [01_Survey_and_Assessment.md](01_Survey_and_Assessment.md) | Room by room record, traversal checks and the architectural assessment |
| [02_Zoning_and_Narrative.md](02_Zoning_and_Narrative.md) | Zones, the facility story, an identity for each space, and asset opportunities |
| [03_Construction_Roadmap.md](03_Construction_Roadmap.md) | Layout changes worth considering and a construction sequence |

The SVG versions of the plans and sections sit next to the PNGs and scale cleanly.

## How to read the plans

- **Orientation:** +X (toward the goal end of the base) points right and +Y points up on every plan. The red base and the arena centre lie off the left edge. "North" in room names means +Y.
- **Grid:** 10 m, labelled in world metres, so a point on a plan can be found in the editor directly (for example "100 m" is X = 10000).
- **Colour:** each walkable surface is coloured by its height (-13, -5, -2, 0, +4, +9, +20 m), so a lower floor seen through an opening keeps its own colour.
- **Cut height:** each plan is cut 1.2 m above its floor, as in architectural drawings. Hatching marks stairs and ramps, red hatching marks the pit kill zone, and dashed outlines mark things overhead.
- **Room IDs:** the IDs on the plans (L0-B, GC-D and so on) are the same IDs used in the photo names and the documents.

## Ten things worth knowing first

1. **The base has seven floor heights:** -13 m (pit), -5 m (goal floor ring and crawl bottom), -2 m (crawl landing), 0 m (lower route), +4 m (main level), +9 m (service landing) and +20 m (roof).
2. **There is a large amount of dead solid mass.** The roof is a solid slab from +12 m to +20 m over the whole west half. A solid core about 14.5 x 18 m (x 72.5 to 87 m, y -9 to +9 m) sits between the mid hall and the upper entry, above the lower spine, and runs from the spine ceiling at +3 m to the roof. That is the biggest opportunity in the building (sections A and E).
3. **The goal chamber is already a monumental volume.** It is 36 x 65 m and open from the -13 m pit to the +20 m roof, which makes it 33 m tall. Its problem is emptiness rather than size.
4. **The receiver deck connects to the rest of the base only by a bridge 1.25 m wide and 2 m long.** It runs from the east gallery at y = 0. Every walking route to the goal crosses it. The only other way in is to drop through the roof opening.
5. **The crawlway is one-way.** It starts with a 2 m drop from the lower spine onto the -2 m landing. The player's jump only reaches about 0.9 m (jump speed 420, default gravity), so it cannot be climbed back. **Correction:** that is only true with the mutators off. The arena runs LowGravity (gravity × 0.35) and QuadJump by default, so one jump rises about 2.6 m and the drop can be climbed. See section 3a of `01_Survey_and_Assessment.md`.
6. **The lower spine is 65 m long, 5.5 m wide and only 3 m high.** It is the longest, lowest and most repetitive space in the base.
7. **All 8 player starts are on the goal chamber galleries at +4 m.** There are no pickups anywhere in the base yet.
8. **The best existing interior detail is in the mid hall and side corridor:** amber light columns, door insets, arched frames and chevron signs. The goal chamber's east wall also has the "02" panel, the INDUCTION mark and the receiver pedestal. These set the tone and should be kept.
9. **Four spaces read as raw greybox:** the pad shaft (a 16 m bare well), the crawl stairs (dark and featureless), the lower spine and the upper entry.
10. **The service hatch** enters from an exterior ledge at +9 m onto a grate landing, then a steel stair drops to +4 m inside the upper hall. It is the most characterful utility moment in the building.

## Scope notes

- No arena actors were moved, added or deleted, and the level was not saved. The only editor change was the viewport camera and game-view toggle used for the photos.
- The scan sees collision, not visuals. Where a mesh has no collision (decals, lights, some trim) it does not appear on the plans. The photos cover the visual side.
- The scan, plan and section scripts are in `Tools/Art/InteriorSurvey/`, so the drawings can be regenerated after construction to compare before and after.
