import unreal, collections
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
def tpos(dm, t): return [x for x in GQ.get_triangle_positions(dm, t) if isinstance(x, unreal.Vector)]
try:
    sm = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_4308')
    dm = unreal.DynamicMesh()
    GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    n = GQ.get_num_triangle_i_ds(dm)
    out.append("SM_Houses_4308: %d tris" % n)
    for t in range(n):
        p = tpos(dm, t); u0 = tuv(dm, 0, t); u1 = tuv(dm, 1, t)
        a, b, c = p
        nx = (b.y - a.y) * (c.z - a.z) - (b.z - a.z) * (c.y - a.y)
        ny = (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z)
        nz = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        L = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1
        out.append("t%-3d class %.2f special %.1f  n=(%.2f,%.2f,%.2f)  z %.0f..%.0f  uv0 %s" % (t, 1 - u1[0].y, u1[0].x, nx / L, ny / L, nz / L,
                   min(q.z for q in p), max(q.z for q in p), [(round(q.x, 2), round(q.y, 2)) for q in u0]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump390.txt", "w", encoding="utf-8").write("\n".join(out))
