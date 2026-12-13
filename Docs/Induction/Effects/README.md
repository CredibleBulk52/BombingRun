# Base effects: stack smoke and antenna lightning (both bases), 2026-12-13

Main map: `/Game/BombingRun/Maps/Lvl_BRInduction_TransferCourt`.
Scripts: `Tools/Art/Effects/`. Every effect is on Blue and on Red; Red is Blue turned 180 degrees.
Shots: `shots/` (taken in play, through a free camera).

## Antenna lightning

| | |
|---|---|
| Asset | `/Game/BombingRun/Induction/Effects/NS_BR_AntennaArc` |
| Source | Epic's `NS_TeslaCoil` from the free Niagara Examples Pack (`/Game/NiagaraExamples/FX_Ribbons`) |
| Actors | `FX_AntennaArc` (Blue West tip to Blue East tip), `Red_FX_AntennaArc` |
| Rebuild | `fx_arc.py` `build()`, then `fx_place.py` `place_arcs()` |

- Every strike traces a new 3D path, using curl noise on a ribbon, with random forking branches. It also gives a light flash, sparks and a puff at the ends, so strikes never repeat.
- Tuned for the 53 m span between the masts: wider lead and branch ribbons, longer branches, stronger and lower-frequency noise, and 48 lead particles.
- Strikes are intermittent. Each 0.5 s loop fires with probability 0.38, so the gaps vary and double strikes happen now and then.
- Colour comes from `User.ArcColor`: blue (0.10, 0.32, 1.0) on Blue, red (1.0, 0.10, 0.04) on Red. The far end is `User.PositionTarget` (world space).
- Antenna tips, from traces:

| Antenna | Tip (x, y, z) |
|---|---|
| Blue West | (4780, -2615, 6432) |
| Blue East | (4812, 2700, 5169) |
| Red West | (-4780, 2615, 6432) |
| Red East | (-4812, -2700, 5169) |

- A home-built bolt (`arc_build.py`, since removed) was compared first. It never rendered reliably, and the Tesla coil looked better.
- The Fab "Simple Lightning FX" pack was not used because it is a stylised, hand-painted look.

## Stack smoke

| | |
|---|---|
| Asset | `/Game/BombingRun/Induction/Effects/NS_BR_StackSmoke` |
| Source | Epic's Niagara Fluids 3D gas template `Grid3D_Gas_Smoke`. The NiagaraFluids plugin is enabled in `BombingRun.uproject`. |
| Material | `MI_BR_StackSmoke`, a child of `M_BR_SmokeVolume` |
| Actors | `FX_StackSmoke_A/B/C`, `Red_FX_StackSmoke_A/B/C` |
| Rebuild | `fx_smoke.py` `build()`, then `fx_place.py` `place_smoke()` |

- **A real volumetric gas simulation on a 3D grid.** There are no camera-facing cards and no looping flipbook. The plume billows, shears and never repeats, and it looks solid from every side.
- **Grid.** The box is 900 x 900 x 2400 cm and the actor sits at the centre of its floor.
  - The simulation runs at 160 cells on the long axis. The render grid is upsampled 2x from that.
  - The volume renderer uses step 0.5 and full-resolution lighting.
  - The first pass ran at 128 cells with lighting at half resolution and looked blocky up close. This setup fixed that.
- **Plume size per stack.** The actor scale sets the size, because the whole simulation scales with the actor.

| Stack | Scale | Box size (m) |
|---|---|---|
| A | 1.35 | 12 x 12 x 32 |
| B | 1.35 | 12 x 12 x 32 |
| C (wider) | 1.6 | 14 x 14 x 38 |

- **Source.** The source is 3.2 m down inside each stack mouth, so the smoke wells up out of the stack. The stack walls hide the part of the volume that is inside.
  - It emits with an upward push of 320 cm/s and a 140 cm radius before scaling.
  - Hue randomising is off, and the source colour is neutral grey. The template tints each puff a random hue.
- **Look.**
  - Temperature render is set to None, so there is no black-body fire glow.
  - Density dissipation is 0.06, so the plume thins as it climbs.
  - Vorticity confinement stays off and small-scale force is 90. With either one high, the finer grid curled into stringy noodles.
- **Fake sky light (`M_BR_SmokeVolume`).** Heterogeneous volumes get no sky light. Without it, shadowed smoke rendered black, and lit smoke took on the pure deep-orange colour of the dusk sun.
  - `M_BR_SmokeVolume` is Epic's `M_3DGas_Base` with one extra term: emissive += albedo x extinction x `AmbientSky` (0.020, 0.024, 0.040).
  - Lit sides stay warm and shadowed sides go blue-grey.
  - Niagara binds `Smoke Color` onto the material at runtime, so the instance's own `Smoke Color` is not used.
- **Positions.** Stack centres and tops come from the stack bounds:

| Stack | Centre (x, y) | Top z | Actor z |
|---|---|---|---|
| A | (6200, -1700) | 3600 | 3280 |
| B | (6200, 1800) | 3300 | 2980 |
| C | (8200, 4300) | 3900 | 3580 |

- Red stacks are the same with x and y negated.
- `Blue_Stack_D/E` at (9800, +/-2500) are short plant cylinders and have no smoke.

## Cost (one ProfileGPU frame, editor PIE, this machine)

- Simulating all six smoke grids: about 3.0 ms GPU in total (`NiagaraGpuComputeDispatch`).
- Drawing the visible volumes: about 0.8 ms (`HeterogeneousVolumes`, about 0.2 ms each).
- The lightning is CPU ribbons and sprites, and its cost is negligible.
- Frame timing in editor PIE is capped, so the on/off comparison with `fx_perf.py` showed no difference.
- Cheaper fallback if needed:
  - Lower `RES` in `fx_smoke.py` (each step down cuts simulation cost by roughly the cube of the ratio).
  - Or drop `ATTR_MULT` to 1. That brings back some blockiness up close.

## Unresolved / to check

- Not tested in multiplayer or a packaged build. The fluids simulation is GPU-only and cosmetic, and each client runs its own, so plumes differ between players. That is harmless.
- A low sun shadow from the base towers can cut a straight light/dark line across a plume. This is correct lighting, but it is visible from some angles.
- The effects have no collision, by design. Smoke and arcs are cosmetic and don't block players, the ball or projectiles.
