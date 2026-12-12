# Column scan of gameplay collision: downward and upward ray chains give every top and bottom face.
import unreal as ue, json, time
w = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
X0, X1, Y0, Y1, STEP = globals().get('BOX', (5000, 12800, -5600, 5600, 50))
ZT, ZB = 6000, -2700
SL = ue.SystemLibrary
OT = [ue.ObjectTypeQuery.OBJECT_TYPE_QUERY1, ue.ObjectTypeQuery.OBJECT_TYPE_QUERY2]  # WorldStatic, WorldDynamic
def chain(x, y, down):
    out = []
    ign = []
    s = ue.Vector(x, y, ZT if down else ZB); e = ue.Vector(x, y, ZB if down else ZT)
    for _ in range(16):
        hit = SL.line_trace_single_for_objects(w, s, e, OT, False, ign, ue.DrawDebugTrace.NONE, True)
        if hit is None: break
        t = hit.to_tuple()
        if not t[0]: break
        loc, nrm, actor = t[4], t[7], t[9]
        lab = actor.get_actor_label() if actor else ''
        out.append((round(loc.z, 1), round(nrm.z, 2), lab))
        ign.append(actor)
    return out
t0 = time.time()
cols = {}
labels = {}
def lid(l):
    if l not in labels: labels[l] = len(labels)
    return labels[l]
x = X0
while x <= X1:
    y = Y0
    while y <= Y1:
        d = chain(x + .1, y + .1, True); u = chain(x + .1, y + .1, False)
        cols['%d,%d' % (x, y)] = [[z, n, lid(l)] for z, n, l in d], [[z, n, lid(l)] for z, n, l in u]
        y += STEP
    x += STEP
json.dump(dict(step=STEP, box=[X0, X1, Y0, Y1], labels=list(labels), cols=cols, secs=time.time() - t0),
          open(globals().get('OUTF', r'C:/Dev/BombingRun/Saved/interior_scan.json'), 'w'))
