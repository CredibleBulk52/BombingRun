"""Camera set for the second fidelity pass (matched before/after views under Docs/Induction/PumpHall/fidelity2)."""
V = {
    'B1': ('B1_west_link_from_hall', (6300, 1750, 570), (0, 90)),
    'B2': ('B2_west_link_from_pumphall', (6300, 3350, 570), (0, -90)),
    'B3': ('B3_east_link_from_hall', (8400, 1750, 570), (0, 90)),
    'B4': ('B4_east_link_from_pumphall', (8400, 3350, 570), (0, -90)),
    'C1': ('C1_pumphall_from_D3', (5450, 4000, 570), (0, 0)),
    'C2': ('C2_pumphall_reverse_to_D3', (10150, 4000, 570), (0, 180)),
    'C3': ('C3_pumphall_mid_east', (7000, 4000, 570), (0, 0)),
    'C4': ('C4_pumphall_mid_west', (8600, 4000, 570), (0, 180)),
    'C5': ('C5_side_entry', (9050, 4300, 570), (0, -90)),
    'D1': ('D1_pumps_close', (6500, 4050, 600), (-2, 60)),
    'D2': ('D2_exchanger_close', (8050, 4000, 600), (-2, 90)),
    'D3': ('D3_valves_close', (9600, 4000, 600), (-2, 80)),
    'R1': ('R1_ramp_from_pumphall', (7550, 4350, 620), (-14, -90)),
    'R2': ('R2_ramp_mid_descent', (7550, 3350, 520), (-10, -90)),
    'R3': ('R3_ramp_from_lower_spine', (7550, 2150, 170), (8, 90)),
    'T1': ('T1_transformer_T1', (6300, 1320, 570), (8, -90)),
    'T2': ('T2_transformer_T2', (7725, 1320, 570), (8, -90)),
}
# extra after-only views of new work
EXTRA = {
    'N1': ('N1_south_wall_portals', (7550, 4350, 600), (6, -120)),
    'N2': ('N2_west_link_bays', (6050, 2300, 560), (0, 60)),
    'N3': ('N3_spares_niche', (9800, 3800, 560), (-12, -90)),
    'N4': ('N4_ramp_foot_lintel', (7550, 2950, 340), (-6, -90)),
    'N5': ('N5_maintenance_niche', (7050, 3800, 560), (-12, -90)),
}
