# Induction game ball (2026-12-13)

**Effect:** NS_FireBall_3 from the EnergyBalls pack (molten lava core, crackling ring), picked by the user from
`ball_audition_sheet.jpg`. The other pack balls are kept for other maps.

| Asset | What it is |
|---|---|
| `/Game/BombingRun/Art/FX/Ball/NS_BR_FireBall3` | the loose ball, plain copy of the pack effect (scale 0.37) |
| `/Game/BombingRun/Art/FX/Ball/NS_BR_FireBall3_Aura` | the carrier aura: same effect, recoloured by team |

Rebuild both with `Tools/Art/Ball/ball_assets.py` (`build`). The aura has three user parameters:
`User.TeamTint` (team colour; ring, flames, sparks, light take its brightness times this colour), `User.TintGain` (2.2)
and `User.LavaEmissive` (bound to the molten shell's material glow, set to team colour x 20). The dark ember emitters
(Sparks, Glow001) are left as they are.

**Carrying:** on pickup the ball hides (its effect component is removed) and the aura is attached to the carrier,
coloured by `BRTeam::GetColor`. The carrier does not see their own aura (`bHideAuraFromCarrier`). On throw, death or a
score the aura goes and the ball's effect is made fresh.

**Size:** ball radius 34 cm (was 28; 68 cm across). Goal scoring zone 140 -> 134 cm so first-touch reach stays
168 cm; the clean-through window inside the rim shrinks from 132 to 126 cm (about 9% less area). Pickup reach +6 cm.

**Checked in PIE (`Tools/Art/Ball/ball_qa.py`):** pickup, red and blue aura, throw, throw-in from 39 m and 5 m (3 points
each), run-in (7 points), drop on death, return home below kill Z, and the teleport disc camera (its own glowing top is
hidden only from the thrower's disc view, so it no longer fills the screen looking down). See `ball_qa_sheet.jpg`.
Not yet checked with two networked players.
