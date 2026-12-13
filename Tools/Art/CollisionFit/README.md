# Blue base collision and fit

[Results](../../../Docs/Induction/Collision/Codex_Handoff.md) and [channel table](../../../Docs/Induction/Collision/README.md)

Work in the CollisionFit study before applying changes to BlueFidelity. Stop PIE and Multi-User and make the persistent level current.

## Operations rebuild

Run this entry point after any Control Wing rebuild. It wraps the original placement, installs collision directly on 22 visible meshes, restores 14 Z3 lights and reapplies the frame finish. The older placement alone omits those steps. Keep the fitted `Induction/Collision/SMC_Z3_*` assets. Do not recreate proxy actors.

```python
import runpy, unreal as u
root = 'C:/Dev/BombingRun/Tools/Art/CollisionFit/'
result = runpy.run_path(root+'operations.py', init_globals={'MODE':'place'})['result']
print(result)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
```

For migration without respawning art, use `runpy.run_path(root+'operations.py')['finish']()`. It checks transforms, materials and shape counts before removing any twins. Use `reach()` for all 66 lights and `reach(verify=True)` to check after reload.

## Other rebuilds

After a court, coolant, roof or goal rebuild, reapply the corresponding group with saved private meshes. Run one group and save at a time.

```python
stage = runpy.run_path(root+'stage.py')
stage['apply']('roof')  # or 'goal', 'frames', 'court', 'coolant'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
```

Use `stage['make'](actor_label)` only to create a missing private asset from original geometry in the study. It refuses existing outputs. Inputs are CW_D4Door, Study_HatchSill, Roof_DeckEdges, Roof_Exchangers, Roof_Switchgear, Z1_Decks, Z1_Manifolds, CX_Spine, CX_HX_Recovery, CX_Walls, Court_Channel_N, Court_Channel_S and Court_HeatMain_N_10. The last mesh serves both pipe runs. The door input supplies the cosmetic casing for both openings.

## Verification

- Run `python -B Tools/Art/CollisionFit/check.py` from the project root. The baseline pins 41 original actors and source/package hashes. Reconcile drift before regenerating.
- Run `stage['probe'](u, u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world())` for 12 roof rays and run the LowerFoyer route check.
- In standalone PIE, start with a live pawn and the beam equipped. Use four jumps for the headroom comparison. Run one group per async editor call. The tests move the pawn and ball and apply input. Stop PIE after testing.

```python
qa = runpy.run_path('C:/Dev/BombingRun/Tools/Art/CollisionFit/qa.py')
result = await qa['test'](call_tool, 'walk')
```

Groups are `walk`, `runs`, `jumps`, `fire`, `balls`, `beams` and `edges`. Fire records live beam endpoints. Beams compares complex traces and disc sphere sweeps. Edges includes a deliberate drop into the court hazard. Each balls row reports sampled minimum, maximum, final position and support height in cm.
