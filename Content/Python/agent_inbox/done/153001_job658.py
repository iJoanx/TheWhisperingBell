import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump658.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    Q = unreal.GeometryScript_MeshQueries
    nt = Q.get_num_triangle_i_ds(dm)
    cnt = Counter(); P = {}
    def pos(v):
        if v not in P:
            r = Q.get_vertex_position(dm, v); P[v] = r[0] if isinstance(r, tuple) else r
        return P[v]
    for t in range(nt):
        r = Q.get_triangle_indices(dm, t)
        tri = r[0] if isinstance(r, tuple) else r
        vs = [tri.x, tri.y, tri.z] if hasattr(tri, "x") else [tri.a, tri.b, tri.c]
        # weld by position (the asset may split vertices at UV seams)
        ks = [tuple(round(c, 1) for c in (pos(v).x, pos(v).y, pos(v).z)) for v in vs]
        for i in range(3):
            a, b = ks[i], ks[(i + 1) % 3]
            if a != b: cnt[(min(a, b), max(a, b))] += 1
    hist = Counter(cnt.values())
    log("triangles %d; edges by number of triangles using them: %s" % (nt, dict(sorted(hist.items()))))
    bad = [e for e, n in cnt.items() if n > 2]
    if bad:
        zs = sorted((a[2] + b[2]) / 2 for a, b in bad)
        log("edges shared by >2 triangles (internal walls): %d, height %.0f .. %.0f m" % (len(bad), zs[0] / 100, zs[-1] / 100))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
