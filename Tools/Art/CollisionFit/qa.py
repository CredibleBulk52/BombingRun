"""Local PIE regression probes for BlueFidelity. Run a single group per call.
Start a standalone match before testing. These change only transient game state.
"""
import runpy
from pathlib import Path
import unreal as u

here=Path(__file__).resolve().parent
def art(name):
    return runpy.run_path(str(here.parent/(name+'.py')))

t=art('Collision/pie_tests')
q=art('Collision/pie_qa')
ops=art('CollisionFit/operations')

async def test(call_tool,name):
    gw,p,c=t['pie']()
    assert gw.get_name() in (ops['LIVE'].split('/')[-1],ops['LAB'].split('/')[-1])
    assert p.has_authority() and len(u.GameplayStatics.get_all_actors_of_class(gw,u.Pawn))==1
    return await groups[name](call_tool)

async def walk(call_tool):
    import asyncio
    gw,p,c=t['pie']()
    mv=p.get_component_by_class(u.CharacterMovementComponent)
    speed=mv.get_editor_property('max_walk_speed')
    try:
        mv.set_editor_property('max_walk_speed',240.)
        result=await t['bays'](call_tool,['CW_R1','CW_R2','CW_R3'])
    finally:
        mv.set_editor_property('max_walk_speed',speed)
    return result

async def runs(call_tool):
    q['RUNS'].clear()
    q['RUNS'].update({
        'spine':((7550,2120,0),-90,5.35),
        'recovery':((6900,310,0),180,1.7),
        'switch':((9245,-1220,2000),90,3.2),
        'exchanger':((11995,-2700,2000),90,1.8),
        'hatchStair':((4900,-1730,900),0,3.15),
        'D4':((4300,-1200,400),0,4.4)
    })
    return await q['runs'](call_tool)

async def jumps(call_tool):
    q['JUMPS'].clear()
    q['JUMPS'].update({
        'bayD':(6100,-1225,400),
        'bayE':(7550,-1225,400),
        'switch':(9245,0,2000)
    })
    return await q['jumps'](call_tool)

async def fire(call_tool):
    import asyncio
    gw,p,c=t['pie']()
    out={}
    for n,x,y,z,yaw in [('desk',5800,-1250,400,90),('console',7900,-1190,400,0),('cabinet',9120,0,2000,0),('vessel',11700,-2099,2000,0)]:
        q['_start'](p,c,x,y,z,yaw)
        await asyncio.sleep(0.65)
        await t['hold'](call_tool,'LeftMouseButton',.06)
        await asyncio.sleep(.04)
        out[n]=[(a.get_actor_location()+a.get_actor_up_vector()*a.get_actor_scale3d().z*50).to_tuple() for a in u.GameplayStatics.get_all_actors_of_class(gw,u.Actor) if 'BRBeamEffect' in a.get_name()]
        await asyncio.sleep(.5)
    return out

async def balls(call_tool):
    import asyncio
    gw,p,c=t['pie']()
    p.set_actor_location(u.Vector(9000,3200,2100),False,True)
    ball=next(a for a in u.GameplayStatics.get_all_actors_of_class(gw,u.Actor) if a.get_class().get_name().startswith('BRBall'))
    mv=ball.get_component_by_class(u.ProjectileMovementComponent)
    shots=t['BALL_SHOTS'][12:15]+[t['BALL_SHOTS'][-2],('hatch',(4810,-1730,1050),(1600,0,150)),('vessel',(11700,-2099,2201),(1500,0,126)),('cabinet',(8910,0,2170),(1250,0,160)),('desk',(5800,-1300,563),(0,1400,140))]
    out={}
    for n,start,vel in shots:
        ball.set_actor_location(u.Vector(*start),False,True)
        mv.set_updated_component(ball.root_component)
        mv.set_editor_property('velocity',u.Vector(vel[0],vel[1],vel[2] or -60))
        mv.activate(True)
        path=[]
        for i in range(34):
            await asyncio.sleep(.05 if i<20 else .18)
            path.append(tuple(round(v) for v in ball.get_actor_location().to_tuple()))
        out[n]=[list(map(min,zip(*path))),list(map(max,zip(*path))),path[-1],t['floor_under'](gw,*path[-1])]
    return out

async def beams(call_tool):
    q['BEAMS'].clear()
    q['BEAMS'].update({
        'R1':((5800,-1250,560),(5800,-820,560)),
        'R2':((7550,-1250,620),(7550,-820,620)),
        'R3':((7900,-1190,570),(8320,-1190,570)),
        'exchanger':((11700,-2099,2201),(12200,-2099,2201)),
        'switch':((9120,0,2160),(9350,0,2160)),
        'under':((12000,-2099,2081),(12200,-2099,2081)),
        'edge':((6796,-2760,2200),(6796,-2760,2000)),
        'spine':((7550,1050,164),(7800,1050,164)),
        'socket':((6350,250,164),(6350,600,164)),
        'chase':((4450,3650,-330),(4450,3465,-330))
    })
    q['DISCS'].clear()
    q['DISCS'].update({k:(s,tuple(2*(v-u) for u,v in zip(s,e))) for k,(s,e) in q['BEAMS'].items()})
    return [q['beams'](),q['discs_sweep']()]

async def edges(call_tool):
    import asyncio
    gw,p,c=t['pie']()
    out={}
    for n,(x,y,z,yaw,duration) in {
        'wallSpine':(7758,2070,0,-90,4.35),
        'wallSocket':(6930,559,0,180,1.77),
        'overTrim':(7150,-1800,2000,-90,1.1),
        'alongTrim':(6756,-3190,2000,90,1.9),
        'flange':(12200,-2099,2450,180,.7),
        'chaseDrop':(3000,3230,0,90,.69)
    }.items():
        q['_start'](p,c,x,y,z,yaw)
        await asyncio.sleep(.66)
        start=p.get_actor_location().to_tuple()
        await t['hold'](call_tool,'W',duration)
        await asyncio.sleep(1.55 if n=='chaseDrop' else .45)
        out[n]=[start,t['pie']()[1].get_actor_location().to_tuple()]
    return out

groups={fn.__name__:fn for fn in (walk,runs,jumps,fire,balls,beams,edges)}
