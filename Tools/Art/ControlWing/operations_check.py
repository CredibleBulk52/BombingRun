"""Read-only collision, objective and sightline probes, in world centimetres."""
import unreal as u
import math
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors={a.get_actor_label():a for a in ed.get_all_level_actors()}
def coord(p):
    return [round(v,2) for v in p.to_tuple()]
def primitives(a):
    return {c.get_name():[coord(c.get_world_location()),coord(c.get_world_rotation()),coord(c.get_world_scale()),
            str(c.get_collision_enabled()),str(c.get_collision_profile_name()),c.get_editor_property('generate_overlap_events'),
            c.get_scaled_sphere_radius() if isinstance(c,u.SphereComponent) else
            coord(c.get_scaled_box_extent()) if isinstance(c,u.BoxComponent) else None]
            for c in a.get_components_by_class(u.PrimitiveComponent)}
def cast(p,q,kind='line'):
    args=[world,u.Vector(*p),u.Vector(*q)]
    if kind=='pawn':args.extend([34.,96.])
    if kind=='ball':args.append(18.)
    fn={'line':u.SystemLibrary.line_trace_single_by_profile,'pawn':u.SystemLibrary.capsule_trace_single_by_profile,
        'ball':u.SystemLibrary.sphere_trace_single_by_profile}[kind]
    h=fn(*args,'Pawn',False,[],u.DrawDebugTrace.NONE,True)
    if h and h.to_tuple()[0]:
        k=h.to_tuple()
        return [k[9].get_actor_label(),coord(k[5])]
def path(points):
    checks=[]
    floors=[]
    for a,b in zip(points,points[1:]):
        checks.append(cast(a,b,'pawn'))
        n=math.ceil(math.dist(a,b)/50)
        for k in range(n+1):
            x,y,z=[av+(bv-av)*k/n for av,bv in zip(a,b)]
            floors.append(cast((x,y,z),(x,y,z-175)))
    return [checks,floors]
ROUTES = {
    'switchback_ramp_top_to_D4': [(4750, -1900), (3990, -1900), (3990, -1200), (5150, -1200)],
    'D4_through_L4D_to_L4E': [(5150, -1200), (5350, -1200), (6800, -1250), (8100, -1250)],
    'L4E_to_jog_to_portal': [(8100, -1250), (8100, -2000), (8690, -2000)],
    'B_corner_cut_pad_to_portal': [(7300, -2000), (7850, -2200), (8690, -2200)],
    'north_wall_skim_6cm_off_guards': [(5450, -940), (8250, -940)],
    'server_glass_skim_6cm': [(5350, -1556), (6000, -1556)],
    'east_wall_skim_6cm_off_R3_guard': [(8260, -1480), (8260, -940)],
    'jog_south_wall_skim': [(7850, -2460), (8690, -2460)],
    'jog_north_wall_skim': [(8340, -1540), (8690, -1540)],
    'pad_approach_from_L4E': [(7300, -1500), (7300, -2550)],
    'shaft_west_wall_skim': [(6840, -2150), (6840, -3060)],
}
JUMP_POINTS = {'bayD_mid': (6100, -1225), 'bayE_mid': (7550, -1225), 'L4D_outside_bay': (6100, -1560),
               'boundary_6800': (6800, -1250), 'L4E_south_edge': (7300, -1800), 'B_stub_site': (7850, -2200),
               'R2_front': (7550, -950), 'jog': (8300, -2000), 'server_front': (5700, -1550), 'D4_L4D_side': (5350, -1200)}


routes={k:[(x,y,499) for x,y in v] for k,v in ROUTES.items()}
routes.update(hatch=[(6030,-1730,999),(5100,-1730,999)],
              stair=[(6100,-1730,1022),(6930,-1730,561)],entry=[(4000,-1200,499),(5500,-1200,499)])
pad=actors['Blue_Pad_ShaftToRoof']
rays=[(a,b) for a,b in [((4120,-1190,570),(6740,-1200,570)),((7360,-2560,560),(9130,-1800,570)),((8100,-1970,570),(9380,-1970,580)),((5700,-1730,1040),(5190,-1730,1040)),((5600,-1100,566),(8050,-1200,570))]]
result=dict(objects={n:primitives(actors[n]) for n in ['CW_Guard_R1','CW_Guard_R2','CW_Guard_R3','CW_ServerGlassCollision','CW_D4Door','Blue_ServiceHatch','Study_ServiceStairSlope','Study_StairGuard','Study_LandingGuard','Block_165','Blue_Pad_ShaftToRoof']},
    target=coord(pad.get_editor_property('target')),height=pad.get_editor_property('arc_height'),
    routes={k:path(v) for k,v in routes.items()},
    headroom={k:cast((x,y,499),(x,y,1528),'pawn') for k,(x,y) in JUMP_POINTS.items()},
    balls=[cast(a,b,'ball') for a,b in rays],
    shaft=[cast((x,y,530),(x,y,2520),'pawn') for x in (6844,7180,7300,7440,7765) for y in (-2770,-2600,-2430)],
    edge=[cast((7630,y,z),(8100,y,z),'pawn') for y in (-2770,-2600,-2430) for z in (2060,2080,2100,2150)])
