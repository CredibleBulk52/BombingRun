# Review: Coolant Exchange (L0 filtration foyer, pier, spine)

Read-only review, 12 December 2026. Nothing in the Coolant Exchange was changed. Views were captured from the working map at player height (z 170 over the L0 floor at z 0) and are in [coolant_review/](coolant_review/):

| View | What it shows |
| --- | --- |
| X1 | Foyer from D1, toward the R/02 pier |
| X2 | Foyer reverse, toward D1 |
| X3 | Filtration bay behind the glass |
| X4 | Return wall (air returns, louvres) |
| X5 | Pier close, looking up into the fork |
| X6 | Spine looking north, toward the pump hall ramp |
| X7 | Spine looking south, toward the sump |
| X8 | Intake manifold at the junction |
| X9 | Canopy, looking up |

Source: `Tools/Art/LowerFoyer/coolant_exchange.py`, plus the area's README.

## What works

1. **The architecture shapes the room.** The canopy is made from cast "fork" legs that flare from the pier into the overhead mains, with angled ribs on both walls. The 45° wall-to-ceiling planes and stepped haunches turn the box into a gabled hall. This is the strongest technique in the area: the room reads as intentional from across the foyer, before any prop does.
2. **A single destination object.** The R/02 pier is centred on the axis. The two blue route lines fork around its plinth, so the player knows which way to go. Its stacked sight glasses, gauges and the R/02 plate turn wayfinding into equipment.
3. **Framed recessed bays.** The wall bays are layered cast frame, steel, then a dark inset. The louvre panels sit in chamfered teal surrounds and the light strips sit in their own reveals. Every panel has a frame, so nothing reads as a decal on a flat wall.
4. **A consistent, owned identity.** Teal enamel, deep-sea panels, the animated `M_CX_SightGlass` flow material, pilot lamps and teal-only signage. It is unmistakably a different system from the amber Transformer Hall and the blue-steel Pump Hall.
5. **Equipment behind glass.** The filtration gallery puts five vessels behind a glazed screen, which gives depth and machinery without adding cover.
6. **Collision discipline.** The gameplay blocks keep their collision and only their render is hidden. Split visual "liners" expose the service cavities. That is a clean way to carve visually without touching gameplay, and is worth reusing.
7. **Good small parts.** The `flange()` helper is better than mine: a proud gasket line in copper, two bands and a bolt circle. The gauges have engraved divisions and a contrasting needle.

## What to improve (specific)

### Mechanical credibility

1. **Filtration vessels (X3).**
   - **Connections.** Each vessel connects only at the top, where a stub meets the header from below, and stands on a plain cylinder at the bottom. A filter needs a visible inlet and outlet, each with an isolation valve. Add a bottom outlet nozzle with an elbow into a floor trench or a lower collector, and an isolation valve with a handwheel on each branch.
   - **Instruments and fittings.** Add a differential-pressure gauge pair (inlet and outlet tappings) instead of one dial, a vent valve on the dome, a drain valve at the bottom, and a pressure relief valve on one vessel.
   - **Manway.** The square porthole is not a pressure-vessel shape. Use a round bolted manway, a davit-hinged cover, or a small round sight glass on a pad.
   - **Heads and supports.** The heads are cones. A 2:1 elliptical head with a knuckle would read as a vessel. Add skirt or leg supports with base plates and anchor bolts, lifting lugs on the shoulder, and a nameplate on a bracket.
2. **Pier R/02 (X1, X5).**
   - The twin stacked cylinders with sight strips are a good silhouette, but the flow path is hidden: the pressure lines "run behind the concrete forks". Let the player follow it. Rise out of a floor trench through a flow meter (a flanged spool with a transmitter head), then a control valve with an actuator and positioner, then into the twin vessels.
   - The R/02 plate sits where the flow would cross. Move it to a bracket or onto the plinth face.
3. **Intake manifold (X8).**
   - The large dials sit at the centre of what read as blind flanges. A blind flange does not carry a 40 cm gauge. Keep the blind flange and add a small gauge on a tapping, with a siphon loop and an isolation cock.
   - Every needle points the same way. Vary them (the pier's gauges already vary by y), and add a tag plate per branch.
   - The copper verticals between the branches have no start or end. Give them a purpose, such as instrument impulse lines into a transmitter box, or remove them.
4. **Identical readings everywhere.** All five filter gauges and both pier gauges read about the same. Vary them, and let one vessel show an "off-normal" state, such as an amber lamp, a high differential pressure or an open drain, as a small story.

### Material realism and surface fidelity

1. **Teal enamel reads as plastic at close range.** `MI_CX_Enamel` is a flat-tinted `MI_S2_Structural` with a constant roughness. Rebase the large painted parts (vessels, pipes, pier panels) on the mechanic kit's painted-metal master (`MI_Metal_08`, parent `M_Base`). That gives an orange-peel normal, roughness break-up, and dust and dirt in the crevices, as the Transformer Hall's `MI_TH_KitPaint*` set does.
2. **Desaturate the large surfaces.** Lower the teal by about 30–40 % and save the saturated teal for small accents: lamps, signs and lane lines. At the moment the wall surrounds, vessels and pipes compete at the same saturation.
3. **Glass.** `MI_Glass` carries heavy dust speckle (X3), which looks like snow at this scale. Use cleaner glass with dirt only at the edges, or lower the dust.
4. **Sight glasses.** The flow material is good. Give each sight glass a bolted cover ring and glass that is set back from the face. At the moment they are flush panels.

### Close-range mesh fidelity

1. **Louvres and panels.** The louvre panels are flat bars on a flat plate (X4). Tilt each blade, using the angled `prism()` profile, and give the frame a return depth so the louvres sit inside it.
2. **Unchamfered edges.** Many `panel()` calls use `cut=0` or small cuts on large boxes. A 1–2 cm chamfer on every exposed edge (the `cut` argument) catches light and removes the CG edge. The pier's steel rungs and the gallery mullions would benefit most.
3. **Vessel bands.** The bands on the vessels are single thin rings. Make them stand proud (2–3 cm) with a bolted clamp at one point.
4. **Pipe supports.** The canopy mains sit in mid-air between flanges. Add pipe shoes and U-bolts on the steel crossheads (`a.box('Steel', … 905–944)`), so you can see what carries the load.

### Environmental storytelling and operational detail

1. **Maintenance traces.**
   - A spare filter cartridge rack or a pallet of cartridges beside the gallery.
   - A sample point with a small sink and a drip tray.
   - A hose reel, a spill kit, and a clipboard or log stand at the glass.
   - One vessel tagged out with a padlock and tag on its isolation valve, as the Transformer Hall's open breaker bay does.
2. **Wear.** Add oil or water staining under flanges and at the floor around the pier plinth, scuffing along the lane lines, and a slightly darker trench grating.
3. **Operational state.** One filter could be in "backwash", with an amber pilot, a different flow speed in its sight glass, and a valve handwheel turned. That tells the player the plant is alive without adding cover.

### Lighting

- The pier and the gallery are well lit, but the foyer's overall level is even, and the canopy reads at the same brightness as the walls.
- Let the canopy fall darker so the pier pops.
- Add a narrow downlight pool on each lane at the fork.
- Use a cool rim on the vessels behind the glass, so their silhouettes separate from the teal back wall.

## Techniques I am adapting for the Pump Hall and the links

- **Shaped wall-to-ceiling transitions.** Chamfered haunches with light coves, instead of square ceiling corners.
- **Layered framed bays.** A cast frame, then steel, then a dark inset, carved behind the old wall plane so collision stays where it was.
- **Destinations.** Each opening off the hall becomes a lit portal with its own accent. The ramp down to L0 is teal, which hands the player over to the Coolant Exchange's identity.
- **Flange and gauge detail.** Gasket lines and engraved dials, matched to the Coolant Exchange so equipment reads as one facility.

The Pump Hall stays blue-steel, with the teal pump paint, and the Transformer Hall stays amber. The ramp between the Pump Hall and the coolant spine is the only place where the Pump Hall moves toward teal.
