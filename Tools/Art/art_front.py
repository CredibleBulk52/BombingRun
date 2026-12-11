"""Hand-placed art for the base fronts: the tower complex you see from midfield, and the skyline.

Run inside the Unreal editor with Lvl_BRGreybox open (see art_common.py). Blue base coordinates as
built; every piece is copied to the red base turned 180 degrees.

Layout facts (Saved/BRArenaLayout.csv, blue base):
  south tower  X 2800..4000, Y -3200..-2100, Z 0..3400 (hollow, the entry building runs into its west side up to Z 900)
  north tower  X 2800..4000, Y  2100..3300, Z 0..3000 (solid)
  gantry       X 3000..3800, Y -2100..2100, Z 2600..2800 (between the towers, over the entrance)
  base front   face X 4000; doors below Z 1200 (central door, upper door, mid hall door)

These pieces change the shapes, not only the look: they collide. The wall cladding adds 1 m of
thickness to the outside of the towers, the corner turrets round off the outer corners, and the
crowns raise the tower tops.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import art_common
importlib.reload(art_common)
from art_common import CLIFF, begin, finish, place, light, glow, clad

begin('Front')

WALL = CLIFF + 'Walls/SM_wall_01'          # 1 m thick, detailed face, red light strips at the base
COLUMN = CLIFF + 'Details/SM_detail_02'
TURRET = CLIFF + 'Circular_module/SM_circular_module_01'
TURRET_LOW = CLIFF + 'Circular_module/SM_circular_module_03'
PIPE = CLIFF + 'Pipes/SM_pipe_10'

# --- tower cladding: every outward face, in 4 m storeys ---
clad('SouthTower_S', '-Y', -3200, 2800, 4000, 0, 3400, [WALL])
clad('SouthTower_W', '-X', 2800, -3200, -2100, 900, 3400, [WALL])
clad('NorthTower_W', '-X', 2800, 2100, 3300, 0, 3000, [WALL])
clad('NorthTower_N', '+Y', 3300, 2800, 4000, 0, 3000, [WALL])

# --- round turrets on the two outer front corners: the towers stop reading as boxes ---
place('Turret_S', TURRET, (2800, -3200, 0), 45, (1.25, 1.25, 1.2))
place('Turret_N', TURRET, (2800, 3300, 0), -45, (1.25, 1.25, 1.05))
# shorter turrets on the back corners facing the side of the map
place('TurretBack_S', TURRET_LOW, (4000, -3200, 0), -45, (1.0, 1.0, 1.3))

# --- crowns: the tower tops step in and up instead of ending flat ---
place('Crown_S', CLIFF + 'Square/SM_square_module_02', (3400, -2650, 3400), 90, (1.0, 1.0, 0.9))
place('Mast_S', CLIFF + 'Antenna/SM_antenna_04', (3400, -2650, 3400 + 0.9 * 773), 0, (1, 1, 1), collide=False)
place('Crown_N', CLIFF + 'Circular_module/SM_circular_module_04', (3400, 2700, 3000), 0, (1.4, 2.2, 1.0))
place('Mast_N', CLIFF + 'Antenna/SM_antenna_01', (3400, 2700, 3000 + 682), 0, (0.8, 0.8, 0.8), collide=False)

# --- the gantry between the towers: pipes under both edges and a team-colour light strip ---
for i, x in enumerate([2940, 3860]):
    for j, y in enumerate([-1050, 1050]):
        place('GantryPipe_%d_%d' % (i, j), PIPE, (x, y, 2360), 90, (2100 / 1570.0, 1, 1), collide=False)
glow('GantryStrip_W', (2995, 0, 2700), (8, 4200, 18), team=True)
glow('GantryStrip_E', (3805, 0, 2700), (8, 4200, 18), team=True)

# --- the base front above the doors: a band of wall with columns at every third joint ---
clad('FrontBand', '-X', 4000, -2100, 2100, 1200, 2000, [WALL])
for k, y in enumerate([-2100 + 4200 / 9 * j for j in (3, 6)]):
    place('FrontColumn_%d' % k, COLUMN, (3995, y, 1200), 90, (1.2, 1.2, 800 / 654.0))

# team-colour light washing up the tower fronts from the ground
light('TowerWash_S', (2500, -2650, 250), 9000.0, 1800.0, team=True)
light('TowerWash_N', (2500, 2700, 250), 9000.0, 1800.0, team=True)

# --- skyline: big foundry towers rising out of the haze far behind the base (no collision) ---
SKY = [
    ('Sky_0', CLIFF + 'Large_module/SM_large_module_01', (17000, -9000, -5000), 20, 3.2),
    ('Sky_1', CLIFF + 'Large_module/SM_large_module_02', (21000, -2500, -6000), -10, 3.8),
    ('Sky_2', CLIFF + 'Large_module/SM_large_module_01', (18500, 5000, -5500), 35, 3.0),
    ('Sky_3', CLIFF + 'Large_module/SM_large_module_02', (25000, 10000, -6000), 5, 4.2),
    ('Sky_4', CLIFF + 'Circular_module/SM_circular_module_01', (15500, 1500, -4500), 60, 3.0),
]
for name, path, loc, yaw, s in SKY:
    place(name, path, loc, yaw, (s, s, s), collide=False)

finish()
