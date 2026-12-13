"""Run once via Unreal Python for offline scan fitting."""
import unreal as u,json
from pathlib import Path
db=u.get_editor_subsystem(u.EditorAssetSubsystem)
def export(s):
    m=u.load_asset(s)
    dm=u.DynamicMesh()
    u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,dm,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    out=[]
    for i in range(dm.get_triangle_count()):
        ok,p,q,r=u.GeometryScript_MeshQueries.get_triangle_positions(dm,i)
        a,b,c,ok2=u.GeometryScript_MeshQueries.get_triangle_u_vs(dm,0,i)
        assert ok and ok2
        out.append([[*v.to_tuple(),*uv.to_tuple()] for v,uv in [(p,a),(q,b),(r,c)]])
    return out
parts={s.split('.')[-1]:export(s) for s in db.list_assets('/Game/Fab/Megascans/3D') if 'StaticMeshes' in s and ('qkofQ' in s or 'qjycI' in s)}
folder=Path(__file__).resolve().parents[3]/'Saved/VolcanicPlayback'
folder.mkdir(exist_ok=True,parents=True)
with (folder/'cliffs.json').open('w') as f:json.dump(parts,f)
