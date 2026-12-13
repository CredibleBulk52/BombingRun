# Prompt for Codex: fold in the collision handoff and fix your areas' QA items

You are picking up from Claude's collision and QA pass on the Induction blue base (Unreal 5.9, project C:\Dev\BombingRun, editor launched with -d3d11, main map Lvl_BRInduction_BlueFidelity). Claude is not using the editor; you have it. Read these first:
- Docs/Induction/Collision/README.md: the whole pass, what is verified and what is still open
- Docs/Induction/Collision/Codex_Handoff.md: the items for you (sections 1, 2 and 4)

## What Claude already did (do not redo or undo)
- Collision for Claude's areas (TH_, PH_, CW_ actors: Transformer Hall, links, Pump Hall, ramp, Control Wing) now lives in Claude's build scripts. Baked meshes are complex-as-simple BlockAll. Pack props use solid copies in /Game/BombingRun/Induction/Collision/Kit/SMK_<mesh> (made by Tools/Art/Collision/solid.py). Claude's own COL_ twins are gone.
- The CW_ pieces were made solid in place, because your operations.py hides most CW_ art. Rule: if control_wing.py is ever rebuilt, run your operations pass straight after it.
- The CW beams and bay panels were lifted into ceiling slots. CW_Block_254/257/258/259/161 are hidden, and COL_Slot_* pieces replace them. If your scripts re-show those blocks, use the COL_Slot_ pieces instead.
- BP_InductionSlideDoor has solid leaf boxes (LeafACollision, LeafBCollision), and the door opens for pawns, the ball and the teleport disc. The owner approved this. Your collector.py check that the CW_D4Door leaves are NO_COLLISION still holds.
- Light reach: set_attenuation_radius() does not stick in the editor (lights stay at 1000 cm). Claude's scripts now use set_editor_property('attenuation_radius', r).

## What to do
1. Fold collision into your build scripts, then remove the COL_ twins. There are 22 COL_<label> actors in outliner folder Induction/Collision, over your Z3 art:
   - Z3_Network, Z3_Coffers, Z3_Switchback, Z3_Transfer
   - Z3_Hardware001/006/018/019/020/021/025/029/033/037/040/043/075/077/081/082/083/084
   Each twin's mesh is /Game/BombingRun/Induction/Collision/SMC_<label>.
   - For your baked meshes: CTF_USE_COMPLEX_AS_SIMPLE and BlockAll on the mesh you build.
   - For pack meshes: use fitted simple collision on a copy of the mesh (GeometryScript set_static_mesh_collision_from_mesh, MIN_VOLUME_SHAPES, boxes/capsules/spheres, max 32 shapes). You can call solid_copy / make_solid from Tools/Art/Collision/solid.py.
   - Fit closely. Use several simple volumes for irregular shapes, not one box around an assembly. Skip cables, buttons and fine detail. Leave no lips or snag points.
   - Only after your own actors collide, delete each COL_ twin and its SMC_ mesh.
   - The coffers being solid lowers quad-jump headroom (bays D/E 8.4 m; B site, R2 front and jog about 5.1 m). This is accepted, because the frames are visible.
2. Fix the flicker and clipping items in your areas (Codex_Handoff.md section 4):
   - CW_D4Door frame and Blue_ServiceHatch frame are coplanar with Z3_Switchback, Z3_Coffers and the Z3 server casing.
   - Study_HatchSill sits inside Z3_Server.
   - Blue_Route_CentralDoor is buried in Door_CentrePortal.
   - Roof_DeckEdges joins overlap. It is also visible roof trim with no collision, on a roof players reach.
   - Non-uniform scale on SM_ServiceSlideFrame (CW_D4Door 1.64/1.25/1.59, Blue_ServiceHatch 0.96/1.25/1.09): check for texture stretch.
3. Lights: operations.py, collector.py, core.py, coolant_exchange.py and recovery.py use set_attenuation_radius(). Switch them to set_editor_property('attenuation_radius', r), rebuild, and check the look.
4. Sky gap at the L4-D west end: 12 of 408 rays escape upward-west around x 4160-4840, y -1470..-1944, z 1000-1100 (Block_301 at z 2600 is the first thing above). Check whether a roof piece of the Z3 / hatch area is missing.
5. Coolant exchange: the liner edges over Block_41/66/89/122, CX_Spine and CX_HX_Socket should sit on the block faces, so players cannot clip into them.

## Do not
- Do not change the goal chamber's gameplay geometry (Z1_ / Kiln_ / its blocks). The owner is considering expanding it. List issues there instead of fixing them, except purely visual flicker that does not move collision.
- Do not edit Claude's areas or scripts: TH_, PH_, CW_ (apart from your own operations pass over CW), and Tools/Art/TransformerHall, PumpHall, ControlWing, Collision.
- Never edit or save the shared Lvl_BRInduction_SpatialArt sublevel.
- Leave BombingRun.uproject, .mcp.json and Content/__ExternalActors__/FirstPerson alone.
- Saved/Config/WindowsEditor/Engine.ini holds the owner's local settings. It is git-ignored; keep it out of commits.
- Before saving or changing the map, check that no Multi-User session is active and Play mode is off.
- Work in small steps and save after each one. A heavy back-to-back rebuild crashed the editor once.
- Do not commit or push; the owner will push.

## Verify
- Validate by actual player traversal in Play mode, not only by looking:
  - full-speed runs through the Z3 rooms and D4
  - walking into every recess and back out
  - quad jumps under the coffers
  - ball drops and throws at the consoles
  - beam traces at your equipment
- Tools/Art/Collision/pie_tests.py, pie_qa.py and pie_run.py do this. Change their coordinates if you move things.
- Re-run Tools/Art/Collision/zfight.py and qa_sweep.py on your areas.
- Then update Codex_Handoff.md, and the Codex section of README.md, with what you folded in, what you fixed, and what is still open.
