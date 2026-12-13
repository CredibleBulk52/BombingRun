# Midfield survey tools

These produced `Docs/Induction/MidfieldSurvey/`. They only read the level.

1. In the editor (Python, through the Unreal plugin): the collision scan is the same as `../InteriorSurvey/scan.py` with `BOX=(-5800, 5800, -5200, 5200, 50)` and output `Saved/midfield_scan50_bf.json` (main map). It yields once per row, so it does not freeze the editor (about 9 s). The actor inventory goes to `Saved/midfield_inv_bf.json` (every actor whose bounds reach the box: label, class, bounds, yaw, level).
2. On the desktop: `python plan.py` writes the plan and the three sections as SVG.
3. `render.ps1 in.svg out.png W H` turns each SVG into a PNG with Edge headless.

`model.py` loads the scan into solid intervals per column and skips volumes, lights and markers.

`shots.py` takes the eight photos with the offscreen scene capture (`SceneCaptureToolset.Capture`, mode Lit), so the viewport camera is never moved. Run it in editor Python:

    import runpy
    ns = runpy.run_path("C:/Dev/BombingRun/Tools/Art/MidfieldSurvey/shots.py")
    await ns["capture"](call_tool)
