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
routes={'bridge':[(12100,0,500),(11600,0,500),(11200,0,500),(10800,0,500)],
        'west':[(9050,3460,500),(9050,-2000,500),(8550,-2000,500)],
        'mouth':[(8630,-1340,-395),(9070,-1340,-395),(9070,1450,-395)],
        'east':[(12075,-2980,500),(12075,3050,500)]}
for s in [-1,1]:
    routes['gallery'+str(s)]=[(9050,s*3050,500),(12100,s*3050,500)]
    routes['ramp'+str(s)]=[(9460,s*2350,-308),(11170,s*2350,502),(11400,s*2350,502)]
    routes['lower'+str(s)]=[(9080,0,-395),(9080,2900*s,-395),(12000,2900*s,-395),(12000,0,-395)]
    routes['landing'+str(s)]=[(11430,s*3080,501),(11430,s*2190,501)]
    routes['opening'+str(s)]=[(9050,s*790,501),(9490,s*790,501)]
sight=[(x,y,570) for x in (8990,9520) for y in (-790,-350,0,350,790)]
sight.extend((x,s*y,570) for s in (-1,1) for x,y in [(9720,3040),(10400,3020),(11300,2280),(11500,2700),(12100,1280),(12100,560)])
sight.extend([(12110,0,566),(10830,0,570)])
result={'objects':{n:primitives(actors[n]) for n in ['Blue_Goal','Blue_GoalRoomPit','Blue_GoalWalkway','Blue_GoalRoomStairs_A','Blue_GoalRoomStairs_B','Blue_Route_RoofHole']+['Blue_Start_'+str(i) for i in range(8)]},
        'paths':{k:path(v) for k,v in routes.items()},
        'sight':[[p,cast(p,(11200,0,800)),cast(p,(11200,0,800),'ball')] for p in sight],
        'roof':[cast((x,y,2350),(x,y,520),'pawn') for x in (10455,10790,11200,11580,11840) for y in (-940,-470,0,470,940)],
        'pit':[cast((x,y,-700),(x,y,-1500)) for x in (9550,10300,10900,11600) for y in (-1700,0,1700)]}
