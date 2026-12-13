# BlueFidelity collision handoff

**Codex pass complete in Lvl_BRInduction_BlueFidelity.** Saved and reloaded. No commit or push. The pre-pass snapshot is `Induction_Milestones/Lvl_BRInduction_Milestone_PreCodexFit`. The rebuild test copy is `Induction_Studies/Lvl_BRInduction_CollisionFit`.

[Build and QA instructions](../../../Tools/Art/CollisionFit/README.md) · [Collision channels](README.md)

**After a Control Wing rebuild** run the Operations entry point below. The underlying placement script in ControlWing stays untouched. Its raw placement alone omits the collision and light finish. The old instruction to rebuild Z3 proxy actors is retired.

```python
import runpy, unreal as u
runpy.run_path('C:/Dev/BombingRun/Tools/Art/CollisionFit/operations.py',
               init_globals={'MODE':'place'})
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
```

## Disposition

| Item | Status | Result |
|---|---|---|
| Operations collision | Fixed | All 22 visible actors use their fitted SMC_Z3 meshes directly with BlockAll. Removed 22 COL_Z3 twins. Preserve the mesh assets. The 18 kit pieces use 298 simple shapes in total. Network, Coffers, Switchback and Transfer use their concave triangles. Guards stay off. Cables, effects and minor detailing remain nonblocking. |
| Light reach | Fixed | Persistent attenuation_radius on 66 lights across Operations, core, collector, coolant and recovery. All matched the authored values after reload. The Operations wrapper also reapplies the 14 Z3 values after placement. |
| D4 and service hatch | Fixed | Private cosmetic casing seats the feet below the finish and separates the frame faces from adjoining walls. Original actor transforms, leaf boxes, triggers and opening widths remain. Existing scale differences between the two portals are intentional. Player views showed no obvious texture stretching. |
| Hatch sill and server | Fixed | Replaced buried sill skin with a cap above the casing. Kept the full threshold collision at the sealed backing and the same landing height. |
| Centre portal | Fixed | Hid the buried Blue_Route_CentralDoor decorative mesh only. Portal and gameplay collision are unchanged. |
| Goal decks and manifolds | Fixed, visual only | Separated coincident finishes, recessed the ramp stringer tops and hid the redundant Blue_GoalWalkway skin. Kept all original support collision, stairs, scoring and pit actors. |
| Roof trim | Fixed | Removed redundant runs, terminated strips at wall returns, separated joins and fitted ten simple boxes directly to the remaining strips. Top is 1.5 cm above paving. |
| Roof Block_290, 293, 294, 298 | Fixed | Disabled all four obsolete blockers. The two switch cabinets use eight fitted boxes. Exchangers use their own triangles. Open spaces now pass traces. The top flange is 8 cm below the previous box top. The visible concrete core between cabinets stays solid. |
| Court_HeatMain_N_10 | Fixed | Recessed both continuous runs behind steel guards to avoid a ledge over the hazard. All 22 sections share a colliding pipe mesh. The original slab carries the guard face. An isolated ray through the guard hit N_10 7.7 cm behind that plane. |
| CX_Spine and CX_HX_Socket | Fixed | Replaced projecting pipe and knee details with shallow ribbed covers. Aligned recovery sill, jambs, sign and adjacent ribs to the socket and Block_89. Retained the socket opening and backing blocks. Wall finishes are within 4 cm on the spine and 6 cm at recovery. |
| L4-D west sky | Checked, no defect found | Reported origins were above the ceiling on the exterior hatch approach. From inside, 1,344 upward rays from two heights hit nearby structure within 7 m. Kept the outdoor approach open. |
| Block_19 and Block_21 | Checked, retained | Back liner and central goal support still depend on these solids. A gameplay redesign and any distant scenery cleanup are deferred outside this pass. |

## Verified locally

- Rebuilt Operations on the duplicate, saved and reloaded. Confirmed 22 solid actors, zero Z3 twins and all 66 radii after reload on the working map. The proxy migration reduced the working map actor count from 1,859 to 1,837.
- Inspected player views at the openings, server, portal, goal ramp, roof machinery, trim, coolant walls and court. Rechecked 42 still-visible pairs from the two original coplanarity reports with a 0.3 cm tolerance. No sampled same-facing coplanar hits remained. Intentional joints still intersect.
- All four lower-foyer routes passed across 816 floor samples. Compared the goal suite with the milestone. All 992 route contacts and clearances matched by position. Shared edges can return either adjacent block label. The 14 objective/start records, 24 sight probes, 25 roof probes and 12 pit probes matched. All 12 exchanger solid/open rays passed.

### Single-player PIE

- Walked into and backed out of R1, R2 and R3 at 240 cm/s. Ran through D4, across the hatch and down the stairs, along both coolant walls, past both roof equipment types, up the goal ramp and along the roof returns. Crossed the shaft lip and stepped off the upper exchanger. A test drop cleared the court pipes.
- Four-jump tests reached approximately 8.38 and 8.39 m in bays D and E, consistent with the pre-migration coffer limit of about 8.41 m. Both landed on the same floor. Roof test reached 10.22 m and landed on the deck.
- Dropped the live ball in each recess. The ball rested on R1's desk, just above the floor at R2 during sampling and on the low R3 base. Throws opened D4 and the hatch. The desk, cabinet and exchanger returned the ball. No change to pump rack behavior.
- Fired the equipped beam at the desk, R3 console, switchgear and exchanger. Observed the four beam endpoints on the surfaces. Ten supplementary beam traces and disc sphere sweeps agreed on the hit actors or open air, including the gap below the exchanger. Disc checks used sweeps only.

### Deferred verification

Run a host and remote client together for door prediction and replication with the ball and a live disc, simultaneous recess entry, contested pickup on the desk, beam cover under latency and roof rebounds. No remote-client gameplay result is claimed. The original shell, pad, door logic and pump hall were outside this pass.


## From Claude, after the long-core expansion (2026-12-13)

Changes that touch your areas or that a rebuild of yours should keep:

- **Gallery soffit over CORE / 02.** Old blockout Block_244 (x 9400..9600, y -900..900, z 1100..2300) had its bottom face at z 1100, exactly coplanar with the Z1_Observation gallery soffit. This caused sawtooth flicker. The pair predates the expansion. `Tools/Art/Collision/core_overlap_fix.py` now hides Block_244's mesh, keeping its collision unchanged. In its place it draws `VIS_Block_244`, a no-collision copy with its bottom raised 2 cm, in folder Induction/Collision/Visual. Re-run that script after any rebuild that respawns Block_244 or the Z1 shell. `UNDO=True` reverts it. If you'd rather fix it in your own build, for example by dropping the soffit 2 cm, remove Block_244 from its `FIX` list.
- **Still open in your areas, not changed by me:**
  - LC_transfer interpenetrates Block_244 by 12 cm at x 9588..9600. These are back faces, so they don't flicker.
  - CX_Pier (SM_CX_Pier, x 6299..6601, y -504..504, z 0..1013) shows no pawn collision of its own. Check whether that's intended.
  - Kiln_Rotor01..03 and 14..16 sit inside Kiln_Crown.
  - Z1_Plant034 is inside LC_structure.
- **Centre door and Gate 01 frames.** Both frames flickered at the foot of each jamb. Door_CentrePortal's 150 cm jambs were buried in the SpatialArt canyon walls and showed through their recesses, so the frame is now rebuilt as header and sill only: the canyon walls and door posts already frame that opening. Its header soffit is 2 cm below the SpatialArt lintel it used to share a plane with. Door_Gate01Portal's jambs were flush with Block_177 (y 900) and the PH blockout (y 1900), and its navy jamb plinths shared the jambs' inner faces; the jambs now stand 1.5 cm inside the opening and the plinths 1 cm proud. Both are built by `doorways.py` (`centre_portal()`, `gate01_portal()`); the earlier y-scale entries in `zfight_fix.py` are gone. Neither frame has collision of its own, so the openings are unchanged.

- **R / 02 pillar sign (CX_Pier, both faces).** The sign's dark backing plate shared its outer face with the outer faces of the concrete fork legs (x 6301 and 6599), so both ends of the sign flickered grey. In `Tools/Art/LowerFoyer/coolant_exchange.py` `pier()`, the backing now stands 1 cm proud of the legs and the teal plate 1 cm proud of the backing. I added `bake(only=[...])` so a single group can be rebaked; only SM_CX_Pier was rebaked. It is visual only (the pier has no collision) and the level was not changed.
- **Coolant foyer sweep (same day).** A scan of every coolant-exchange mesh for faces of different materials in the same plane and facing the same way found four more visible pairs, and I separated them in `coolant_exchange.py`:
  - floor: the teal inlay strip top is now 1.6, under the steel track that crosses it at x 6780;
  - treatment: the Sea wall panel starts on top of the steel kerb at z 66, so it no longer shares the kerb's ends;
  - spine: the teal side pipes stop 1 cm inside the steel end plates, so their caps no longer share the plates' faces;
  - canopy: the graphite end beams top out at 899, 2 cm under the rib soffit.

  The SM_CX_Floor, Treatment, Spine and Canopy meshes were rebaked; the level did not change. What the scan still lists is rib and wall end caps at the hall ends (x 5600 and 7200), which butt into the walls, and bottom faces resting on the floor. Those aren't visible, so I left them.
