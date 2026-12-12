# Relay deck prototype (blue side)

Level: `/Game/BombingRun/Maps/Lvl_BRInduction_RelayDeckProto` (a copy of the spatial study; the study itself is untouched).
Build script: `Tools/Art/relay_deck_prototype.py` (re-runnable; rebuilds everything in the outliner folder `Prototype/RelayDeck`).
Baked meshes: `/Game/BombingRun/Induction/Prototype/SM_RelayDeck`, `SM_RelayPier`, `SM_RelayRamp`, `SM_PipeHangers`.

## Gameplay envelope
Nothing a player touches has moved. The original deck slabs (Block_211, Block_212), the round column and the ramp slab
are still in place with their collision; they are only made invisible. All new geometry has no collision and sits inside
those volumes, or above head height under the deck. The deck top (z 900), ramp line (0 at x -1420 to 900 at x 500),
ramp width, deck footprint and the column's 2.5 m radius are all unchanged.

## How it is built now
- **Deck:** a precast slab read as three layers at the edge: a steel nosing with a recessed blue team line, a thin
  knife-edge concrete fascia, a dark shadow gap, then a haunched graphite soffit that slopes back to the girders. A grated
  service channel runs down the centre line. The edge profile wraps round the free end.
- **Girders:** two custom fish-belly steel girders, deepest over the pier, with web stiffeners and end plates. They bear
  on the pier through steel plates and on the tower vault through concrete corbels with steel shoes.
- **Underside:** Mechanic Base steel diaphragms between the girders, two Sci-Fi Cliff service pipes on trapeze hangers,
  and two Mechanic Base lamps lighting the court below.
- **Pier:** replaces the plain cylinder: graphite plinth, steel base ring, fluted cast shaft, a dark vent band with twelve
  Brutalist City vents between brass collars, a shadow joint and a flared capital that spreads out to the bearings.
- **Ramp:** a steel gangway. Box stringers just outside the walking width carry a raised curb with a blue guide line,
  a Sci-Fi Cliff tread plate with dark anti-slip ribs, steel cross beams and a spine underneath, foot shoes and a toe plate.

## Self-critique and revisions made
1. First pass ribs used the brushed trim material and flickered white at distance; changed to dark Ink, slightly taller,
   60 cm spacing.
2. Kit ceiling brackets read as floating boxes under the deck; replaced with custom trapeze hangers.
3. The underside was nearly black from court level; the lamps were made four times brighter.

## Known open points
- The underside is still darker than ideal in direct sunlight angles; a light bounce card or a lighter soffit material
  could help.
- A small box shape hanging near the vault end comes from the shared court relay mesh, not this prototype; left alone.
- The red side is untouched. If this direction is approved, the script can be mirrored for the red deck.
