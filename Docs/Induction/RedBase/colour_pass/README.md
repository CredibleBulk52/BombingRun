# Red base colour pass: Coolant Exchange foyer and spine hallway (2026-12-13)

The user's feedback was that these two Red rooms read too blue. Blue base is unchanged.

Script: `Tools/Art/RedBase/red_cx_colour.py` (`apply()`). It touches only red twins in `RedBase/Induction/CoolantExchange/...`:
- Teal shared materials get red copies in `/Game/BombingRun/Induction/RedTeam/`, applied as per-actor overrides:
  - MI_CX_Deep → MI_CX_Deep_Red (oxblood)
  - MI_CX_Enamel → MI_CX_Enamel_Red (crimson enamel: pipes, wall bands, signs, machine housings)
  - MI_CX_Pilot → MI_CX_Pilot_Red (indicator lamps)
  - MI_TH_ScreenCyan → MI_CX_Screen_Red (monitor)
- M_CX_SightGlass_Red already existed but its coolant was still teal. Its colour is now red; the flow direction is unchanged.
- Cool-tinted lights in those rooms (cove, spine, port, dial wash, glass, instrument, HX wash and backlight) are warmed. Teal lights go to soft red-orange, and cool white lights go to warm white.

The shared originals (MI_CX_*, M_CX_SightGlass) are not edited. They also carry Codex's uncommitted changes.

Comparisons (top: before, bottom: after): cmp_hall_user.jpg (your hallway view), cmp_spine_n.jpg, cmp_foyer_in.jpg, cmp_foyer_back.jpg.

Follow-up: the switchback down to the sump (Red_Z3_Switchback, Red_Z5_Lift/Header/Outlet) had the same teal band and pipe. Those are now included (cmp_switchback.jpg, cmp_switchback_down.jpg).

Follow-up 2: the ramp from the pump hall down to the coolant exchange (`apply_ramp()`). Red copies MI_PH_TealSignal_Red, MI_PH_PipeCool_Red and MI_PH_PumpPaint_Red are applied on Red_PH_Shaft and Red_PH_Finishes. Red_PH_Finishes also carries the signal strips elsewhere in the Red pump hall, so those are red now too. The service-feed pipes now use the red pipe paint. The shaft and portal lights are warmed, and the two "L0 COOLANT EXCHANGE" labels are now red-orange. Comparison images: cmp_ramp.jpg and cmp_ramp_up.jpg. Still teal: the small side alcove to the right of the ramp top, which is outside this pass.
