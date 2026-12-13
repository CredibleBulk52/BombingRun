# Wayfinding standard

Approved 13 December 2026. It applies to the blue base interior and its entrances; the red base gets the same, mirrored.

Your three decisions:
- no exit arrows;
- one script covers every area, Codex's included (route markers only);
- big room names stay high over doorways as decoration, with route signs at eye height.

Built by `Tools/Art/Wayfinding/wayfinding.py`.

## 1. What gets signed

- **The goal is the only destination with arrows.** It is called **CORE** and nothing else is: no "core feed", "core access" or "core status" on anything a player reads as a sign.
- The goal room's name is **Z1 CORE**. Retire CORE / 02, TEST CELL, CATCHER, C-02 and INDUCTION as names for it. Lore text that does not say CORE can stay.
- There are no exit arrows. Doors keep their names (`D1 / COURT`, `GATE 01`) as plain labels.
- Room names come from the survey and go on the sign's top line, with the zone code: `L4-C   PUMP HALL`.

## 2. One floor-arrow style

- **Shape:** a set of three flat chevrons, 60 cm wide, inset flush in the floor, with 40 cm between chevrons. No block arrows, and no arrows made from triangles.
- **Colour:** amber (the energy ball's colour), meaning "towards the CORE". Nothing else uses amber chevrons on the floor.
- **Where:** only at a decision point (a junction, a door, the top of a stair or ramp), placed 2 to 4 m before the turn, aimed along the walking line after the turn. Never on a straight run, and never pointing at a wall.
- **Floor lines** already in place (the transformer hall's blue runway, the lower level's amber and teal lines) stay as room decoration. New route cues are amber chevrons only.

## 3. One wall-sign style

```
 ┌──────────────────────────────────┐
 │ L4-C   PUMP HALL                 │   zone code + room you are in (12 cm)
 │      CORE   ▶                    │   CORE (24 cm) with an amber chevron on the side it points
 └──────────────────────────────────┘
```

- A dark panel with a thin amber rule along the top, standing 0.8 cm off the wall. Text in the lower level's font, material and colour (copied from Codex's junction sign).
- The arrow is an amber chevron mesh, not a typed `<` or `>`: left, right, or up for "straight ahead".
- **Mounting:** centre 2.4 m above the local floor (between 2.2 and 2.8 m). It goes on the wall facing the player as they approach, square to the direction of travel. Above 3 m only as a repeat of an eye-height sign.
- Big room-name lettering over a doorway is allowed as decoration, but it never carries an arrow.

## 4. Placement rules

1. **Every door into the base, inbound:** one sign just inside, pointing to the CORE.
2. **Every junction with two or more choices:** one sign on the far wall of the junction, read on approach, plus floor chevrons for the CORE branch.
3. **Dead-end walls never carry arrows.** If a room ends at a wall, the end wall gets the room name only, or `◀ CORE` pointing back along the room when the core is behind the player.
4. **A level change** (stair, ramp, drop, pad) gets a sign at the top and the bottom saying where it goes.
5. **The goal chamber:** the walkway to the receiver (the only walking route to the goal) carries amber chevrons.
6. **Equipment labels** (T1, P-101, R/02, B-1, V-304, screen captions) are small (8 cm or less), stencil-style, set on the equipment itself, and never include an arrow or a destination word.

## 5. Ownership

- `Tools/Art/Wayfinding/wayfinding.py` owns every route marker in every area, Codex's included: signs, floor chevrons, the cues it hides and the labels it re-words. All of it is recorded in `record.json`, so `revert` restores the map exactly.
- The build scripts that baked wrong arrows were fixed at the source, so a rebuild won't bring them back. The scripts are `TransformerHall/transformer_hall.py` (floor arrow), `PumpHall/pump_hall.py` (end-wall chevrons), and Codex's `ControlWing/operations.py` and `InductionCore/core.py` (one string each).
- New areas (for example the sump pass) use this kit and add their entries to the lists at the top of the script, rather than placing their own arrows.
