# Wayfinding convention: draft for approval

One page. It applies to the blue base interior and its entrances. The red base gets the same, mirrored. Nothing here is built yet.

## 1. What gets signed

There are only four kinds of destination. Anything else is equipment and gets an equipment label (rule 6).

| Destination | Word on signs | Used for |
|---|---|---|
| The goal | **CORE** | The route to the receiver, and nothing else. No "core feed", "core monitoring" or "core status" on signs. |
| The way out | **EXIT** plus the door: `EXIT  D1 COURT`, `EXIT  GATE 01`, `EXIT  D3`, `EXIT  D4` | The route back to the field. |
| The next room on the route | The room name from the survey: `PUMP HALL`, `TRANSFORMER HALL`, `SUMP`, `CONTROL WING`, `CORE GALLERY` | Junctions with more than one route to the core. |
| Movement aids | `ROOF` (pad), `SERVICE` (L9 hatch), `BRIDGE` (receiver bridge) | Only where they change the route. |

The goal chamber gets one name, **CORE**. Its code is `Z1`, so signs read `Z1 CORE`. Retire TEST CELL, CATCHER, C-02 and INDUCTION as names.

## 2. One floor-arrow style

- **Shape:** a set of three flat chevrons, 60 cm wide, inset flush in the floor, with 40 cm between chevrons. No block arrows, and no arrows made from triangles.
- **Colour:**
  - **amber** (the energy ball's colour) means towards the CORE;
  - **cool white** means towards an EXIT.
  - Nothing else uses these colours on the floor.
- **Where:** only at a decision point (a junction, a door, the top of a stair or ramp), placed 2 to 4 m before the turn, aimed along the walking line after the turn. Never on a straight run, and never pointing at a wall.
- **Floor lines** stay as the connector between decision points, in the same two colours: amber to the core, white to exits. Zone accent colours (teal, cobalt) can stay on walls and trim, but not as floor lines.

## 3. One wall-sign style

```
 ┌──────────────────────────────────┐
 │ L4-C  PUMP HALL                  │   zone code + room you are in (small, 12 cm)
 │ ◀  CORE                          │   destination lines: arrow first or last, on the side it points
 │ EXIT  D3  ▶                      │   (22 cm caps)
 └──────────────────────────────────┘
```

- A dark graphite panel with a thin amber or white edge that matches the first destination. White text in one font.
- The arrow is a chevron mesh, not a typed `<` or `>`, in the colour of its destination: amber for CORE, white for EXIT.
- **Mounting:** centre 2.4 m above the local floor (between 2.2 and 2.8 m). It goes on the wall facing the player as they approach, square to the direction of travel. Above 3 m only as a repeat of an eye-height sign.
- Big room-name lettering over a doorway is allowed as decoration, but it never carries an arrow.

## 4. Placement rules

1. **Every door into the base, inbound:** one sign just inside, with `CORE` plus the next room. Outbound: `EXIT` plus the door name above the opening.
2. **Every junction with two or more choices:** one sign on the far wall of the junction, read on approach, plus floor chevrons for the CORE branch.
3. **Dead-end walls never carry arrows.** If a room ends at a wall, the end wall gets the room name only, or `◀ CORE` pointing back along the room when the core is behind the player.
4. **A level change** (stair, ramp, drop, pad) gets a sign at the top and the bottom saying where it goes.
5. **The goal chamber:** each arrival point (side entry, west gallery, crawl mouth) gets `BRIDGE / CORE` with an arrow towards the east gallery bridge. The goal stairs get `GALLERY ▲` / `FLOOR ▼`.
6. **Equipment labels** (T1, P-101, R/02, B-1, V-304, screen captions) are small (8 cm or less), stencil-style, set on the equipment itself, and never include an arrow or a destination word.

## 5. Ownership

- One script owns every route marker: `Tools/Art/Wayfinding/wayfinding.py`. It places the signs and floor chevrons from a single list of positions, so the whole set can be rebuilt or mirrored for the red base.
- The existing direction signs are hidden, not deleted, until this set is approved in Play.
- **Codex's areas** (CX, Z3, Z1): Codex places its own signs from the same spec, or this script covers them if you prefer. Either way it is the same style.
- The stage-1 `Blue_Route_*` glow bars are hidden in the working map once the new set is in. The team banners stay.

## 6. Decisions for you

1. Amber for core and white for exits, or use team colours (blue to the core in the blue base)?
2. Should the script cover Codex's areas too, or should Codex do its own from this spec?
3. Keep the big decorative room names high over doorways (e.g. `TRANSFORMER HALL`), or bring everything down to eye height?
