import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump637.txt", "w", encoding="utf-8").write("\n".join(out))
AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries
def v2(r):
    return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D']
try:
    for n in ('SM_Towers_Towers_141', 'SM_Towers_Towers_140'):
        m = unreal.load_asset('/Game/Houses/Meshes/' + n)
        for lt in ('SOURCE_MODEL', 'RENDER_DATA'):
            rd = unreal.GeometryScriptMeshReadLOD(); rd.set_editor_property('lod_type', getattr(unreal.GeometryScriptLODType, lt))
            dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rd)
            nt = Q.get_num_triangle_i_ds(dm)
            faces = Counter(); raw = Counter()
            for t in range(nt):
                uv = [v2(Q.get_triangle_u_vs(dm, ch, t)) for ch in range(6)]
                if not all(len(u) == 3 for u in uv): faces['no uvs'] += 1; continue
                cls = [round(1.0 - p.y, 2) for p in uv[1]]
                rows = [round(p.x, 2) for p in uv[2]]
                pk = [round(1.0 - p.y) for p in uv[2]]
                h5 = [(round(p.x, 2), round(p.y, 2)) for p in uv[5]]
                key = ("cls", tuple(sorted(set(cls))), "rows", tuple(sorted(set(rows))), "pk", tuple(sorted(set(pk))), "uv5", tuple(sorted(set(h5))))
                faces[key] += 1
                raw[("uv1", tuple(sorted(set((round(p.x, 2), round(p.y, 2)) for p in uv[1]))))] += 1
            log("%s %s: %d triangles" % (n, lt, nt))
            for k, c in faces.most_common(12): log("   %4d %s" % (c, k))
            for k, c in raw.most_common(6): log("   raw %4d %s" % (c, k))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
