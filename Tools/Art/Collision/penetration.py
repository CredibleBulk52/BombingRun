"""Does the player capsule sink into visible geometry where collision stopped it?

Takes the places where the Play-mode walks were stopped by equipment (Saved/pie_qa_bays.json 'end_in') and the run end
points, and measures the distance from the capsule (radius 34, half height 96, feet on the floor) to the nearest visible
triangle of every mesh around it. A visible surface closer than the radius means the capsule partly penetrates it.
Writes Saved/penetration.json.
"""
import json
import runpy

import unreal as ue

QA = runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/qa_sweep.py',
                    init_globals={'CHECKS': [], 'OUT': 'C:/Dev/BombingRun/Saved/qa_tmp.json'})
rows, world_mesh, overlap, area = QA['rows'], QA['world_mesh'], QA['overlap'], QA['area']
GS = ue.GeometryScript_MeshSpatial
OPT = ue.GeometryScriptSpatialQueryOptions()
R, HH = 34.0, 96.0
NONSOLID = ('Spark', 'Glow', 'Floor', 'FloorDetail', 'Aperture', 'Light', 'Text', 'Label', 'Decal')

pts = {}
bays = json.load(open('C:/Dev/BombingRun/Saved/pie_qa_bays.json'))
for k, v in bays.items():
    pts['bay:' + k] = v['end_in']
out = {}
for name, c in pts.items():
    cx, cy, cz = c                       # actor (capsule centre) position
    box = [cx - R - 5, cy - R - 5, cz - HH, cx + R + 5, cy + R + 5, cz + HH]
    worst = []
    for r in rows:
        if not overlap(box, r['box'], 0) or any(t in r['label'] for t in NONSOLID):
            continue
        m = world_mesh(r)
        if not m:
            continue
        dm, bvh = m[0], m[1]
        best = None
        for z in (cz - HH + R + 2, cz, cz + HH - R):       # three spheres along the capsule axis
            p = ue.Vector(cx, cy, z)
            tp = next((x for x in GS.find_nearest_point_on_mesh(dm, bvh, p, OPT)
                       if isinstance(x, ue.GeometryScriptTrianglePoint)), None)
            if tp is None:
                continue
            d = (tp.position - p).length()
            if best is None or d < best[0]:
                best = (d, [round(tp.position.x), round(tp.position.y), round(tp.position.z)])
        if best and best[0] < R - 1.0:
            worst.append(dict(mesh_actor=r['label'], area=area(r), dist=round(best[0], 1),
                              into=round(R - best[0], 1), at=best[1]))
    out[name] = dict(capsule=c, penetrates=sorted(worst, key=lambda w: -w['into']))
json.dump(out, open('C:/Dev/BombingRun/Saved/penetration.json', 'w'), indent=1)
result = {k: v['penetrates'][:3] for k, v in out.items() if v['penetrates']}
