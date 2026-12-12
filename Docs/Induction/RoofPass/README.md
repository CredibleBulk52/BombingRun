# Pass 3: Blue rooftop, cooling and power distribution deck

Level: `Lvl_BRInduction_RoofPass` (a copy of the facade pass level).
Milestone saved first: `Lvl_BRInduction_Milestone_Facade`.
Script: `Tools/Art/roof_pass.py`. You can run it again; it clears its own pieces first (tag `RoofPass`).

## The idea
The roof is now the facility's heat-rejection plant. Hot water comes up from the geothermal works below and is cooled in three cast cooling stacks. Two steel fan cells and a pair of heat exchangers at the back finish the job. A switchgear line-up and a generator hall feed power. Flush service trenches tie the equipment together on the deck.

Every new piece is visual only, and each one is fitted to a collision shape that was already there. Players bump into exactly what they see, and no gameplay space changed:

| Collision shape that already existed | What it now looks like |
|---|---|
| Blue_Stack_A / B / C (tall columns) | Cast concrete cooling stacks. Each has a slight waist, a lift joint every ~3 m, steel bands, an open steel ring beam over a dark throat, a gallery with railings and brackets, and a caged ladder. Stack C carries the only team light on the roof: one small blue strip. |
| Blue_Stack_D / E (short columns) | Corrugated induced-draft fan cells. Each has an open shroud, a dark plenum, a fan hub, blades, a motor bridge and an amber status lamp. |
| Block_293 / 294 | Switchgear line-up: cabinets with doors, handles, louvre sections, status lamps and a cable tray on top. The 2 m walk between the two rows stays open. |
| Block_290 / 298 | Shell-and-tube heat exchangers on cast plinths. Each has dished heads, bolted flanges, girth seams, saddles and a header fed by riser nozzles. |
| Block_299 | Generator hall: a corrugated enclosure with a steel frame, intake louvres, a double door and two exhaust silencers. |
| Block_285 / 296 (7 m walls at the gantry end) | Cast panels, a kick plate, a steel coping and a cable tray on brackets. |

The deck itself:
- Cast paving 2 cm above the old floor. It uses mostly one tone, with occasional lighter slabs.
- Steel edge angles around openings and edges.
- Flush trenches with bolted tread covers, running from the stacks to the fan cells.
- Flanged nozzles where each trench meets a stack.

The roof hole and its daylight-monitor frame were left alone.

What I hid (not deleted): the old study dressing `Study_CoolingAndDistributionDeck` and the two loose generator kit pieces. They are still in the level and their collision is unchanged.

## Screenshots
- 01a / 01b: oblique view from above the north tower, before and after.
- 02a / 02b: overhead, before and after.
- 03: player height among the stacks, looking out to the fan cells and exchangers.
- 04: fan cell, trench and switchgear.
- 05: stack galleries from above.
- 06: heat exchanger close-up.
- 07: player height looking back toward the gantry (backlit).

## My assessment
**Works:**
- The roof now has a clear purpose and a strong skyline. The waisted cooling stacks read from the court and from the towers.
- The equipment matches its collision, so nothing surprises a player.
- The open ground between the stacks, the fan cells and the hole is kept, so movement and aerial play are unchanged.
- The palette stays inside the established language: cast concrete, dark and light steel, corrugated cladding, and one blue accent.

**Not yet good enough, or left for later:**
- Real engineered cover, service catwalks between the stack galleries, and elevated pipe racks would all need new collision. That is a layout change, so I didn't do it. If you want it, I'd propose a high catwalk from the north tower top to the stack galleries and two waist-high pipe-rack covers near the hole.
- The paving pattern gets busy along the edges, where the old blocks are odd sizes.
- The fan cell drums are plain, and their shroud segments show alternating tones.
- Much of the roof sits in the towers' shadow at this sun angle. The stacks look flat from the gantry side, which is a job for the lighting pass.
- The rear roof edge drops straight into the void with no parapet. Adding a visible upstand would need collision, so it belongs with the volcanic surroundings pass.
- The ladders and gallery railings stick out past the stack collision by up to a metre, high up. Players can pass through them in the air.
