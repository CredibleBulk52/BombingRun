# Blue base fidelity pass

Level: `Lvl_BRInduction_BlueFidelity` (started as a copy of the rooftop pass).
Milestone kept: `Lvl_BRInduction_Milestone_Roof` is the level as it was before this pass.
Script: `Tools/Art/blue_fidelity.py`. It has six stages, each with its own actor tag (`BlueFidBanners`, `BlueFidBridge`, and so on), so one stage can be rebuilt or cleared without touching the others:

    runpy.run_path('Tools/Art/blue_fidelity.py', init_globals={'STAGES': ['banners']})

Everything new is visual only, with no collision. Old art that a stage replaces is hidden in this level, or copied without the replaced parts. No shared source asset was edited.

## What changed

| Area | Before | Now |
|---|---|---|
| Banners | Flat boxes. The south one hung about 2.7 m below its lamp header. | Draped cloth meshes with folds and stitched seams. The insignia is draped with the cloth, so it follows the folds. Each banner hangs from a steel batten with clamps and brackets bolted to the header. The south banner now starts at its header. A new material, `M_BRBannerCloth`, adds a gentle breeze: it moves up to about 5 cm, stays still at the batten and moves most at the hem. The gantry pennant is rebuilt the same way and hangs from the girder on drop rods. |
| Bridge | Two solid block knee braces under each girder end. | Four fabricated knee trusses. Each has twin tapered welded I-section struts with web stiffeners, lacing members up to the girder haunch, and bolted gusset plates. Pinned clevis connections sit at both ends. The tower bracket has a girder seat and bearing pad, with stiffeners on the girder sides and a cable tray along the strut. |
| Vent wall | Four slab louvres. | Three framed louvre banks with 36 aerofoil blades each. Every blade has a drip lip. The banks have mullion caps, bolts, and a bird screen on rails inside the plenum. The concrete fins, hood and sill are kept. |
| Blank recesses under the south balcony | Two dark panels. | Left bay: a three-section switchgear line with louvred doors, meters and status lamps. Right bay: an oil-filled service transformer with radiator fins and porcelain bushings, a busbar trunking into the wall and a marshalling cabinet. Both bays have cable trays, a strip light and a soft blue fill light. |
| Towers | Corrugated texture on the core. Plain concrete pilasters. | The pilasters use the facade's cast concrete, with panel joints on every face, steel corner angles with fixing cleats along the battered edges, and joints across the front. The core is clad in grey plate with panel joints and a steel coping. The material changes are overrides on the actors in this level only. |
| Floors | Plain slabs on the gantry deck and the vault-roof walkway. | The gate-ramp deck treatment: tread panels on a dark bed, steel nosings and team-blue edge lights. The gantry also has a centre bar-grated trench. The balcony terrace keeps its cast paving, because it is a terrace and not a route. |

## Screenshots
01 front view · 02 banners re-seated · 03 knee truss · 04 and 05 vent wall · 06 balcony power bays · 07 towers · 08 gantry deck · 09 oblique view from the south · 10 vault-roof walkway

The breeze only shows in motion. Press Play, or turn on Realtime in the viewport, to see it.

## My critique, and what is left
- The trusses read well from the court, but they are mostly in shade. A small underside light on each tower bracket would show them off.
- The core's plate cladding is still a material on flat faces. Real standing seams or raised panels would be the next step up.
- The gantry trench reads as a dark slot from a distance. Its bars only show up close.
- The louvres are dark against dark, so from far away the wall reads as one mass. Lighter blades or a faint glow in the plenum would add depth.
- I did not change the red base. Its point-mirror copy of these changes is a follow-up.

## Floor follow-up

| Area | Change |
|---|---|
| Balcony in front of the gate wall | Deck-tile panels over the old cast paving, steel nosing and a blue light line on the drop edge |
| North side-hall gallery (right of the north tower) | Full route deck: tile panels, trim, blue edge lights |
| Cooling terrace beside the south tower | Deck-tile panels with a blue line on the outer edge |
| Interior rooms (every visible greybox block behind the gate) | Level-only material swap: same concrete walls, the deck tile on upward faces (`interior` stage, MI_InteriorCourseConcrete / MI_InteriorGraphiteConcrete) |

Second round (from your marked screenshots): the balcony deck now runs back to the gate wall (x 5190), the cooling terrace deck covers the whole terrace out to x 8790, and the landing where the north catwalk meets the gallery has its own deck.

Collision is unchanged: the decks are NoCollision overlays and the interior change is a material override only.
Critique: rooms lit by the orange wall lamps make the tile read warm brown rather than charcoal.
