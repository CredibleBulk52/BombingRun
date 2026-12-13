"""Extended QA for our Induction areas (editor world, no PIE, read-only). Run dump.py first.

    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/qa_sweep.py', init_globals={'CHECKS': [...]})

Checks (default: all), written to Saved/qa_sweep.json:
  duplicates  two visible components with the same mesh and the same transform (within 1 cm, 1 degree, 1 %)
  floating    a visible piece that touches nothing: every sampled vertex is more than 1.5 cm from any other visible
              mesh and from any collision block (unsupported / hovering)
  blockout    faces of visible blockout cubes that are open to a room (nothing visible within 30 cm in front) and
              carry a blockout or engine material: exposed blockout
  materials   empty slots, engine defaults (WorldGrid, DefaultMaterial, BasicShapeMaterial) and grid or prototype
              materials on visible components
  uvs         baked meshes of ours: per material, triangles whose texel scale is more than 2x off that material's
              median, or stretched more than 3:1; kit pieces placed with non-uniform scale over 1.3:1
  lights      unshadowed lights whose radius reaches visible surfaces in another area through a wall (light
              through walls), and sun and sky rays from inside our rooms that reach open sky through gaps in the
              visible geometry (hidden blockout casts no shadow, so it does not count as a wall here)
"""
import json
import math
import random
import time

import unreal as ue

CHECKS = globals().get('CHECKS') or ['duplicates', 'floating', 'blockout', 'materials', 'uvs', 'lights']
OUT = globals().get('OUT', 'C:/Dev/BombingRun/Saved/qa_sweep.json')
ZF = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/zfight.py',
                                  init_globals={'AREAS': ['__none__'], 'OUT': 'C:/Dev/BombingRun/Saved/zfight_tmp.json'})
AN = __import__('runpy').run_path('C:/Dev/BombingRun/Tools/Art/Collision/analyze.py', run_name='qa')
area, OURS = AN['area'], AN['OURS']
rows, world_mesh, overlap, actors = ZF['rows'], ZF['world_mesh'], ZF['overlap'], ZF['actors']
ALL = [r for r in json.load(open('C:/Dev/BombingRun/Saved/collision_dump.json'))
       if r['lvl'] == 'Lvl_BRInduction_BlueFidelity' and r['box']]
GS, GQ = ue.GeometryScript_MeshSpatial, ue.GeometryScript_MeshQueries
OPT = ue.GeometryScriptSpatialQueryOptions()
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
mine = [r for r in rows if area(r) in OURS]
BIG = 20000
BAD_MAT = ('worldgrid', 'defaultmaterial', 'basicshapematerial', 'grid', 'proto', 'blockout', 'checker')


def near(ra, pad=2):
    return [rb for rb in rows if rb is not ra and overlap(ra['box'], rb['box'], pad)
            and max(rb['box'][3] - rb['box'][0], rb['box'][4] - rb['box'][1]) <= BIG]


def nearest(rb, p):
    m = world_mesh(rb)
    if not m:
        return None
    r = GS.find_nearest_point_on_mesh(m[0], m[1], p, OPT)
    h = next((x for x in r if isinstance(x, ue.GeometryScriptTrianglePoint)), None)
    if not h or not h.valid:
        return None
    q = h.position
    return ((q.x - p.x) ** 2 + (q.y - p.y) ** 2 + (q.z - p.z) ** 2) ** 0.5


def ray(rb, o, d, maxd):
    m = world_mesh(rb)
    if not m:
        return None
    r = GS.find_nearest_ray_intersection_with_mesh(m[0], m[1], o, d, OPT)
    h = next((x for x in (r if isinstance(r, tuple) else [r]) if hasattr(x, 'ray_parameter')), None)
    return h.ray_parameter if h and h.hit and h.ray_parameter <= maxd else None


def seg_box(o, d, L):
    e = (o.x + d.x * L, o.y + d.y * L, o.z + d.z * L)
    return [min(o.x, e[0]), min(o.y, e[1]), min(o.z, e[2]), max(o.x, e[0]), max(o.y, e[1]), max(o.z, e[2])]


def first_hit(o, d, L, skip=None):
    sb = seg_box(o, d, L)
    best = None
    for rb in rows:
        if rb is skip or not overlap(sb, rb['box'], 1):
            continue
        if max(rb['box'][3] - rb['box'][0], rb['box'][4] - rb['box'][1]) > BIG:
            continue
        t = ray(rb, o, d, L)
        if t is not None and (best is None or t < best[0]):
            best = (t, rb['label'])
    return best


# ---- duplicates ------------------------------------------------------------------------------------------------
def duplicates():
    out = []
    for i, ra in enumerate(mine):
        ca = ZF['comp_of'](ra)
        if not ca:
            continue
        ta = ca.get_world_transform()
        for rb in rows[:]:
            if rb is ra or rb.get('mesh') != ra.get('mesh') or not overlap(ra['box'], rb['box'], 1):
                continue
            if (rb['label'], ra['label']) in [(x['a'], x['b']) for x in out]:
                continue
            cb = ZF['comp_of'](rb)
            if not cb:
                continue
            tb = cb.get_world_transform()
            dp = (ta.translation - tb.translation).length()
            ra_, rb_ = ta.rotation.rotator(), tb.rotation.rotator()
            dr = max(abs(ra_.roll - rb_.roll), abs(ra_.pitch - rb_.pitch), abs(ra_.yaw - rb_.yaw))
            ds = max(abs(ta.scale3d.x - tb.scale3d.x), abs(ta.scale3d.y - tb.scale3d.y), abs(ta.scale3d.z - tb.scale3d.z))
            if dp < 1 and dr < 1 and ds < 0.01:
                out.append(dict(a=ra['label'], b=rb['label'], mesh=ra['mesh'].split('/')[-1], area_b=area(rb)))
    return out


# ---- floating --------------------------------------------------------------------------------------------------
def floating():
    blocks = [r for r in ALL if r.get('mesh', '').endswith('/Cube') and r['aco'] and not r['ce'].startswith('NO_COLL')]
    out = []
    for ra in mine:
        m = world_mesh(ra)
        if not m:
            continue
        dm, _, n = m
        nb = near(ra, 3)
        nbb = [b for b in blocks if b['label'] != ra['label'] and overlap(ra['box'], b['box'], 3)]
        random.seed(5)
        best = 1e9
        for t in random.sample(range(n), min(n, 400)):
            ok, v1, v2, v3 = GQ.get_triangle_positions(dm, t)
            if not ok:
                continue
            for v in (v1, v2, v3):
                for b in nbb:      # a collision block counts as support (walls and floors are blocks)
                    bx = b['box']
                    dx = max(bx[0] - v.x, 0, v.x - bx[3])
                    dy = max(bx[1] - v.y, 0, v.y - bx[4])
                    dz = max(bx[2] - v.z, 0, v.z - bx[5])
                    best = min(best, (dx * dx + dy * dy + dz * dz) ** 0.5)
                if best <= 1.5:
                    break
            if best <= 1.5:
                break
            for rb in nb:
                d = nearest(rb, v1)
                if d is not None:
                    best = min(best, d)
                if best <= 1.5:
                    break
            if best <= 1.5:
                break
        if best > 1.5:
            b = ra['box']
            out.append(dict(label=ra['label'], area=area(ra), gap_cm=round(best, 1) if best < 1e8 else None,
                            mesh=ra['mesh'].split('/')[-1], at=[round((b[0] + b[3]) / 2), round((b[1] + b[4]) / 2), round(b[2])]))
    return out


# ---- exposed blockout ------------------------------------------------------------------------------------------
def blockout():
    out = []
    for ra in [r for r in rows if r['mesh'].endswith('/Cube') and area(r) in OURS]:
        b = ra['box']
        mats = ra.get('mats') or []
        bad = [m for m in mats if not m or any(k in m.lower() for k in BAD_MAT)]
        exposed = 0
        tested = 0
        examples = []
        for ax in range(3):
            for s in (-1, 1):
                for k in range(6):
                    u, w = random.random(), random.random()
                    p = [0, 0, 0]
                    for i in range(3):
                        p[i] = b[i] + (b[i + 3] - b[i]) * (u if i == (ax + 1) % 3 else w if i == (ax + 2) % 3 else (0 if s < 0 else 1))
                    n = [0, 0, 0]
                    n[ax] = s
                    o = ue.Vector(p[0] + n[0] * 0.5, p[1] + n[1] * 0.5, p[2] + n[2] * 0.5)
                    if any(all(c['box'][i] < (o.x, o.y, o.z)[i] < c['box'][i + 3] for i in range(3)) for c in ALL
                           if c is not ra and c.get('mesh', '').endswith('/Cube') and c['aco']):
                        continue          # face buried against another block
                    tested += 1
                    h = first_hit(o, ue.Vector(*n), 30, skip=ra)
                    if h is None:
                        exposed += 1
                        if len(examples) < 2:
                            examples.append([round(v) for v in p])
        if exposed and bad:
            out.append(dict(label=ra['label'], area=area(ra), mats=mats, exposed=exposed, tested=tested, at=examples))
    return out


# ---- materials -------------------------------------------------------------------------------------------------
def materials():
    out = []
    for r in [r for r in ALL if r['vis'] and area(r) in OURS and r['cls'].endswith('StaticMeshComponent')]:
        mats = r.get('mats') or []
        bad = [m for m in mats if not m or any(k in m.lower() for k in BAD_MAT)]
        if bad or not mats:
            out.append(dict(label=r['label'], comp=r['comp'], area=area(r), mesh=(r.get('mesh') or '').split('/')[-1],
                            bad=bad or ['(no materials)']))
    return out


# ---- texture scale and orientation -----------------------------------------------------------------------------
def uvs():
    MF = ue.GeometryScript_Materials
    out = []
    for r in mine:
        c = ZF['comp_of'](r)
        if not c:
            continue
        s = c.get_world_transform().scale3d
        sc = sorted([abs(s.x), abs(s.y), abs(s.z)])
        if not r['mesh'].startswith('/Game/BombingRun/'):
            if sc[0] > 0 and sc[2] / sc[0] > 1.3:
                out.append(dict(label=r['label'], kind='kit non-uniform scale', scale=[round(s.x, 2), round(s.y, 2), round(s.z, 2)]))
            continue
        m = world_mesh(r)
        if not m:
            continue
        dm, _, n = m
        per = {}
        for t in range(n):
            ok, a, b, cc = GQ.get_triangle_positions(dm, t)
            if not ok:
                continue
            res = GQ.get_triangle_u_vs(dm, 0, t)
            if not res or not res[-1]:
                continue
            ua, ub, uc = res[0], res[1], res[2]
            e1 = (b.x - a.x, b.y - a.y, b.z - a.z)
            e2 = (cc.x - a.x, cc.y - a.y, cc.z - a.z)
            cr = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            wa = 0.5 * (cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2) ** 0.5
            u1, u2 = (ub.x - ua.x, ub.y - ua.y), (uc.x - ua.x, uc.y - ua.y)
            uva = 0.5 * abs(u1[0] * u2[1] - u1[1] * u2[0])
            if wa < 4:            # tiny bolts and bevels
                continue
            mid = MF.get_triangle_material_id(dm, t)
            mid = mid[0] if isinstance(mid, tuple) else mid
            # texel scale: UV units per metre; stretch: ratio of the UV gradient lengths along the two edges
            dens = (uva / wa) ** 0.5 * 100 if uva > 0 else 0
            l1w = sum(x * x for x in e1) ** 0.5
            l2w = sum(x * x for x in e2) ** 0.5
            l1u = (u1[0] ** 2 + u1[1] ** 2) ** 0.5 / max(l1w, 1e-6)
            l2u = (u2[0] ** 2 + u2[1] ** 2) ** 0.5 / max(l2w, 1e-6)
            stretch = max(l1u, l2u) / max(min(l1u, l2u), 1e-9) if min(l1u, l2u) > 0 else 99
            per.setdefault(mid, []).append((dens, stretch, wa, (round(a.x), round(a.y), round(a.z))))
        for mid, lst in per.items():
            ds = sorted(x[0] for x in lst)
            med = ds[len(ds) // 2]
            off = [x for x in lst if med > 0 and (x[0] > 2 * med or x[0] < med / 2)]
            st = [x for x in lst if x[1] > 3]
            area_off = sum(x[2] for x in off) / max(sum(x[2] for x in lst), 1)
            area_st = sum(x[2] for x in st) / max(sum(x[2] for x in lst), 1)
            if area_off > 0.05 or area_st > 0.05:
                mats = c.get_materials()
                out.append(dict(label=r['label'], kind='baked uv', material=mats[mid].get_name() if mid < len(mats) and mats[mid] else mid,
                                median_uv_per_m=round(med, 2), share_scale_off=round(area_off, 3), share_stretched=round(area_st, 3),
                                example=(off or st)[0][3]))
    return out


# ---- light leaks -----------------------------------------------------------------------------------------------
ROOMS = {   # sample boxes inside our rooms (x0, x1, y0, y1, z0, z1)
    'Transformer Hall': (5400, 8550, 950, 1850, 450, 1150),
    'Links L4-B': (5850, 6750, 2000, 3450, 450, 1000),
    'Links L4-B east': (8250, 8550, 2000, 3450, 450, 1000),
    'Pump Hall': (5350, 10250, 3550, 4450, 450, 1150),
    'Ramp to L0': (7350, 7750, 2550, 3450, 450, 900),
    'Control Wing / Z3': (4000, 8500, -2000, -1000, 450, 1150),
}


def _E(lc, p, q, n):
    """Light from local light lc at p onto a surface point q with normal n (cd/m2-like, inverse square, UE window)."""
    d = q - p
    dist = d.length()
    R = lc.get_editor_property('attenuation_radius')
    if dist >= R or dist < 1:
        return 0.0
    cos = -(d.x * n.x + d.y * n.y + d.z * n.z) / dist
    if cos <= 0:
        return 0.0
    return lc.get_editor_property('intensity') * cos / (dist / 100) ** 2 * max(0.0, 1 - (dist / R) ** 4) ** 2


def _blocked(p, q, ign):
    h = ue.SystemLibrary.line_trace_single(world, p, q, ue.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                           ue.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return bool(t and t[0])


def lights():
    """Through-wall leaks: for every unshadowed light of ours, sample surfaces of other areas inside its radius that
    face the light AND face into open space (nothing within 150 cm in front: a room surface, not the back of a wall),
    where a solid stands between the light and the point. Compare our light there with the other room's own lights
    (unoccluded ones only)."""
    out = dict(through_walls=[], sky=[])
    allL = [a for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
            if a.get_component_by_class(ue.LocalLightComponent)]
    def ar_of(a):
        p = a.get_actor_location()
        return area(dict(folder=str(a.get_folder_path()), box=[p.x, p.y, p.z, p.x, p.y, p.z]))
    random.seed(4)
    for a in allL:
        lc = a.get_component_by_class(ue.LocalLightComponent)
        if not lc.is_visible() or ar_of(a) not in OURS or lc.get_editor_property('cast_shadows'):
            continue
        p = a.get_actor_location()
        R = lc.get_editor_property('attenuation_radius')
        lb = [p.x - R, p.y - R, p.z - R, p.x + R, p.y + R, p.z + R]
        worst = None
        for rb in rows:
            if area(rb) in OURS or not overlap(lb, rb['box'], 0) or max(rb['box'][3] - rb['box'][0], rb['box'][4] - rb['box'][1]) > BIG:
                continue
            m = world_mesh(rb)
            if not m:
                continue
            dm, _, n = m
            for t in random.sample(range(n), min(n, 60)):
                ok, v1, v2, v3 = GQ.get_triangle_positions(dm, t)
                if not ok:
                    continue
                q = ue.Vector((v1.x + v2.x + v3.x) / 3, (v1.y + v2.y + v3.y) / 3, (v1.z + v2.z + v3.z) / 3)
                nn = ZF['unit'](GQ.get_triangle_face_normal(dm, t)[0])
                e = _E(lc, p, q, nn)
                if e < 0.05:
                    continue
                o = q + nn * 1.0
                if first_hit(o, nn, 150) is not None or _blocked(o, o + nn * 150, []):
                    continue                     # faces into a wall: nobody sees it
                if not _blocked(p, o, [a]):
                    continue                     # in plain view of our light: real light, not a leak
                own = 0.0
                for b in allL:
                    bl = b.get_component_by_class(ue.LocalLightComponent)
                    if b is a or not bl.is_visible() or ar_of(b) in OURS:
                        continue
                    bp = b.get_actor_location()
                    if (bp - q).length() < bl.get_editor_property('attenuation_radius') and not _blocked(bp, o, [b]):
                        own += _E(bl, bp, q, nn)
                rec = dict(surface=rb['label'], area=area(rb), at=[round(q.x), round(q.y), round(q.z)],
                           ours=round(e, 2), own=round(own, 2), ratio=round(e / own, 2) if own > 0 else None)
                if worst is None or e / max(own, 0.01) > worst['ours'] / max(worst['own'], 0.01):
                    worst = rec
        if worst:
            out['through_walls'].append(dict(light=a.get_actor_label(), area=ar_of(a), radius=round(R), worst=worst))
    sun = next((a for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
                if isinstance(a, ue.DirectionalLight)), None)
    dirs = []
    if sun:
        f = sun.get_actor_forward_vector()
        dirs.append(('sun', ue.Vector(-f.x, -f.y, -f.z)))
    for k in range(8):
        az = k * math.pi / 4
        for el in (50, 80):
            e = math.radians(el)
            dirs.append(('sky', ue.Vector(math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e))))
    random.seed(9)
    for room, (x0, x1, y0, y1, z0, z1) in ROOMS.items():
        leaks = []
        for i in range(24):
            o = ue.Vector(random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1))
            for kind, d in dirs:
                if first_hit(o, d, 8000) is None:
                    leaks.append(dict(kind=kind, at=[round(o.x), round(o.y), round(o.z)], dir=[round(d.x, 2), round(d.y, 2), round(d.z, 2)]))
        out['sky'].append(dict(room=room, rays=24 * len(dirs), escaped=len(leaks), examples=leaks[:4]))
    return out


t0 = time.time()
res = {}
for c in CHECKS:
    try:
        res[c] = globals()[c]()
    except Exception as ex:
        import traceback
        res[c] = dict(error=traceback.format_exc()[-800:])
res['secs'] = round(time.time() - t0, 1)
json.dump(res, open(OUT, 'w'), indent=1)
result = {k: (len(v) if isinstance(v, list) else v if not isinstance(v, dict) else
              {kk: (len(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()}) for k, v in res.items()}
