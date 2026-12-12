# Blue base doorways: polish pass

Main map: `/Game/BombingRun/Maps/Lvl_BRInduction_BlueFidelity`. The backup taken before this pass is `Induction_Milestones/Lvl_BRInduction_Milestone_MaterialPass2`.

## What changed

**Gate 01 (upper gate, 10 m x 8 m)**
- Removed: the three nested octagonal frames, the two freestanding pedestals in front of the gate, the floating lamp block, the two kit door frames standing loose as pillars, and the forked shoulders.
  - These pieces were hidden, not deleted.
  - Two meshes were rebuilt without them: `SM_GateB1v2` and `SM_GateHardwareV2`.
- New frame: one deep steel portal set on the wall face.
  - Blue reveal band, hazard-striped door edge under the header, lit soffit, and a striped sill slot in the floor.
- Sign: the "GATE 01" sign now sits on the header fascia instead of floating in mid-air.
- Panel above the gate: a cast panel and ink band now fill the blank wall, matching the other bays.
- Whole kit pieces mounted on the frame at close to 1:1 scale:
  - hydraulic rams (`SM_DOOR_03_BRACKET_01`)
  - two work lamps (`SM_LAMP_03`)
  - a door control panel and scanner (`SM_PANEL_01`, `SM_SCANNER_01`)

**Centre door (6 m x 7 m)**
- The same portal frame, sized to this door. The header carries a lit blue line instead of a sign.
- Two work lamps on the frame.
- Removed: the old pale lintel and the two angled dark brackets beside it.

**Side door, tower door and service hatch: left as they are.**
- The side door and the tower door already have coherent frames.
- The hatch already uses the kit's own door leaves.
- More dressing here would only add clutter.

## Rules kept
- Gameplay collision and every opening size are unchanged.
- All new art is NoCollision and sits outside the openings.
- No marketplace asset was edited.

## Undo
- Undo everything: run `Tools/Art/doorways.py` with `STAGES=['revert_gate01']`. This restores everything the pass hid or moved.
- Rebuild: run it with `STAGES=['gate01']`.

## Images
- Comparisons: `cmp_gate01.jpg` and `cmp_centre.jpg`.
- After shots: `after_gate01front.png`.
- Reference shots of the doors left as they were: `before_side.png` and `tower_door.png`.
