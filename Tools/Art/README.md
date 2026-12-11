# Hand-placed art

The map has two levels:

- **Lvl_BRGreybox** is the gameplay layout. The `BRBuildArena` commandlet rebuilds it from code in
  `Source/BombingRun/Game/BRBuildArenaCommandlet.cpp`, and every rebuild wipes it.
- **Lvl_BRGreybox_Art** holds the art. The builder links it but never touches it, so art placed
  there survives rebuilds.

## How it works

- `ArtRegions` in the builder's `Main` lists boxes in world space (the blue base, with the red copy
  turned 180 degrees). Blocks inside those boxes keep their collision but are not drawn, so the
  art there is the visible surface.
- The art pieces come from two Fab kits: `Content/SciFi_Cliff` (Cliff Base) and
  `Content/Modular_Scifi_Mechanic_Base`. They're not in git yet.
- Each area has a script that runs inside the editor and puts its pieces in the art level:
  - `art_canyon.py` dresses the entrance canyon.
  - `art_front.py` dresses the tower complex, the front band and the skyline.
  - Running a script again first deletes the actors labelled `ART_<Area>_*` and places them fresh.
    Anything moved by hand in that area is lost. Shared helpers live in `art_common.py`.
- To run a script, use the editor's Python console: `exec(open(r'C:/Dev/BombingRun/Tools/Art/art_front.py').read())`,
  or the unreal-mcp `execute_python` tool with `runpy.run_path`.

## Rules

- Coordinates are the blue base, after stretching. Look up block bounds in `Saved/BRArenaLayout.csv`.
- Team colour: kit lights glow blue at the blue base. `art_common.place` swaps in
  `/Game/BombingRun/Materials/Art/MI_emissive_Blue` automatically.
- A window must show something interesting. Kit glass is replaced with metal unless a piece is
  placed with `windows=True`.
- Pieces collide unless placed with `collide=False`. Collision changes the play space, so test after
  any change.
- GPU: run the editor with `-d3d11` (the RX 9070 XT has frozen the PC before).
