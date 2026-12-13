# Thermal conduits

BlueFidelity and the Conduits study use two replacements on existing actors, LC_heat and Kiln_Basin. The pre-pass level is Induction_Milestones/Lvl_BRInduction_Milestone_PreConduits. Neither the LongCore meshes nor the shared Kiln shaders are modified.

The long and short banks use the same parametric collar and one opaque unlit material. The red and green warp channels and fine noise come from T_Kiln_Flow, with marble detail from FreeStylizedLaserBeamVFX. The shader ignores the fracture channel. Each half-run carries three phased windings and faster pressure pulses into its center tap. View-dependent offsets separate the central current from the surface. Refraction stays inside the tube silhouette.

## Replay

Run from Unreal Python with PIE stopped in the expanded study or BlueFidelity. Apply one bank per invocation after any LongCore surface rebuild. Each call saves the current level. Pass restore=True to apply to put back the original asset for that bank.

```python
import runpy
b = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Conduits/build.py')
b['apply']('heat')  # Then 'basin'
# After reopening the map
b['verify']()
```

Only for a fresh asset bake, work in Induction_Studies/Lvl_BRInduction_Conduits. Call shader() then bake('heat') and bake('basin') separately. Use update=True only for intentional changes to shared Conduits assets. No tick logic, dynamic lights or extra actors are required.

## Lethal zone

All new vertices sit below the -1000 cm hazard boundary. Feed_ sections and Melt have collision disabled so the pit handles loose balls, discs and player deaths. The surrounding structure keeps its original section collision. The mesh build refreshes physics after setting those flags.

- After reload, 90 clearance traces passed. Sampled grating and machinery impacts matched the pre-pass level.
- Single-player PIE covered gallery movement, player death and respawn, six directed loose-ball resets and two lost discs. The tests positioned live projectiles above selected targets and set their downward velocities.
- Local two-player PIE confirmed carried, loose and home states on the host and client for one drop per bank. Remote latency and contested play remain untested.
