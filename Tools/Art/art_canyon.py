"""Hand-placed art for the entrance canyon (both bases).

Run inside the Unreal editor with Lvl_BRGreybox open. It puts everything into the art level
Lvl_BRGreybox_Art (made on first run), which the layout builder links but never rewrites.
Running it again replaces only the actors labelled ART_Canyon_*.

Coordinates are the BLUE base as built in the world (already stretched). The red base gets the
same pieces turned 180 degrees around the centre.

Canyon facts (from Saved/BRArenaLayout.csv): floor Z 0, open corridor X 2300..4000, Y -300..300.
South wall face Y -300, 9 m tall. North wall face Y +300, 4 m tall (a walkable platform on top).
Central door at X 4000: opening Y -300..300, Z 0..700. The builder hides the blocks in
X 2300..4000, Y -500..500, Z 0..900, so the art here IS the visible wall.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import art_common
importlib.reload(art_common)
from art_common import CLIFF, MECH, begin, finish, place, light, glow

begin('Canyon')

X0, X1 = 2300.0, 4000.0
RUN = X1 - X0
MOD = RUN / 4.0                 # four wall modules along the canyon
SX = MOD / 479.0

# --- south wall: two rows of chunky Cliff Base wall blocks, 9 m in all ---
lower = ['SM_wall_02', 'SM_wall_04', 'SM_wall_02', 'SM_wall_04']
upper = ['SM_wall_04', 'SM_wall_03', 'SM_wall_04', 'SM_wall_02']
for i in range(4):
    x = X0 + i * MOD
    place('SouthLow_%d' % i, CLIFF + 'Walls/' + lower[i], (x, -400, 0), 0, (SX, 1, 1.125))
    place('SouthHigh_%d' % i, CLIFF + 'Walls/' + upper[i], (x, -400, 450), 0, (SX, 1, 1.125))

# --- north wall: one row, 4 m, turned to face the canyon ---
north = ['SM_wall_04', 'SM_wall_02', 'SM_wall_03', 'SM_wall_04']
for i in range(4):
    x = X0 + (i + 1) * MOD      # turned 180, the pivot end is on the far side
    place('North_%d' % i, CLIFF + 'Walls/' + north[i], (x, 400, 0), 180, (SX, 1, 1.0))

# --- tall columns where the wall modules meet break up the long run ---
for i, x in enumerate([X0 + MOD, X0 + 3 * MOD]):
    place('Column_%d' % i, CLIFF + 'Details/SM_detail_02', (x, -300, 0), 0, (1, 1, 1.38))

# --- a big pipe run along the top of the south wall, against the sky ---
place('TopPipe', CLIFF + 'Pipes/SM_pipe_10', ((X0 + X1) / 2, -440, 900), 0, (RUN / 1570.0, 1, 1), collide=False)

# --- a crane arm hanging off the upper south wall ---
place('CraneArm', MECH + 'PROP/MACHINE/SM_MECHA_ARM_01', (X0 + 2.5 * MOD, -300, 880), 0, (1.6, 1.6, 1.6), collide=False)

# --- the central door: posts and a heavy lintel ---
for i, y in enumerate([-280, 280]):
    place('DoorPost_%d' % i, MECH + 'SRTUCTURE/DOOR_FRAME/SM_FEAME_03', (3970, y, 0), 90 if y < 0 else -90, (1.2, 1, 1.8), collide=False)
place('DoorLintel', MECH + 'SRTUCTURE/DOOR_FRAME/SM_FRAME_05', (3960, 0, 735), 90, (0.8, 1, 1.2), collide=False)

# --- floor: detailed plates down the middle ---
for ix in range(6):
    for iy in range(2):
        place('Floor_%d_%d' % (ix, iy), MECH + 'SRTUCTURE/FLOOR/SM_FLOOR_09',
              (X0 + 150 + ix * 300, -150 + iy * 300, -22), 0, (1, 1, 1), collide=False)

# --- molten glow channels along both wall bases, and warm light ---
glow('ChannelS', ((X0 + X1) / 2, -285, 3), (RUN, 18, 6))
glow('ChannelN', ((X0 + X1) / 2, 285, 3), (RUN, 18, 6))
for i, x in enumerate([2650, 3150, 3700]):
    light('Warm_%d' % i, (x, 0, 300), 5000.0, 900.0)

finish()
