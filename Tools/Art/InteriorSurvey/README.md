# Interior survey tools

These scripts produced `Docs/Induction/InteriorSurvey/`. They only read the level; none of them changes or saves it.

| Script | Runs in | Does |
|---|---|---|
| `inv.py` | Unreal editor Python | Writes `Saved/interior_inv.json`, every actor whose bounds reach X > 5000 |
| `scan.py` | Unreal editor Python | Vertical collision ray chains on a grid. Set `BOX=(X0,X1,Y0,Y1,STEP)` and `OUTF` in init globals. The survey used 25 cm, written to `Saved/interior_scan25.json` |
| `cam.py` | Unreal editor Python | Moves the level viewport camera: `L=(x,y,z)`, `R=(pitch,yaw)` |
| `model.py` | desktop Python | Loads a scan into solid intervals per column, skipping volumes |
| `plan.py` + `annotate.py` | desktop Python | Floor plans (SVG) with rooms, routes, doors, dimensions and legend |
| `section.py` | desktop Python | Sections A to E (SVG) |
| `routes.py` | desktop Python | Route diagram (SVG) |
| `render.ps1` | PowerShell | SVG to PNG with Edge headless: `render.ps1 in.svg out.png W H` |
| `sheet.ps1` | PowerShell | Photo contact sheet |

Run the editor scripts through `runpy.run_path(path, init_globals={...})`. Output paths are set at the top of each script.
