import unreal, math
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump642.txt", "w", encoding="utf-8").write("\n".join(out))
def v2(r): return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D']
AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries
try:
    for n in ('SM_Towers_Towers_07', 'SM_Towers_Towers_141'):
        m = unreal.load_asset('/Game/Houses/Meshes/' + n)
        md = m.get_static_mesh_description(0)
        for ch in range(6):
            vals = Counter()
            for vi in range(md.get_vertex_instance_count()):
                u = md.get_vertex_instance_uv(unreal.VertexInstanceID(vi), ch)
                vals[(u.x if math.isfinite(u.x) else 'INF', u.y if math.isfinite(u.y) else 'INF')] += 1
            ex = [k for k in vals if (k[0] == 'INF' or k[1] == 'INF' or abs(k[0]) > 1000 or abs(k[1]) > 1000)][:5]
            log("%s source uv%d: %d distinct; big/inf: %s" % (n, ch, len(vals), ex))
        for lt in ('RENDER_DATA',):
            rd = unreal.GeometryScriptMeshReadLOD(); rd.set_editor_property('lod_type', getattr(unreal.GeometryScriptLODType, lt))
            dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rd)
            for ch in (2, 3, 4):
                vals = set()
                for t in range(Q.get_num_triangle_i_ds(dm)):
                    for p in v2(Q.get_triangle_u_vs(dm, ch, t)):
                        if (not math.isfinite(p.x)) or (not math.isfinite(p.y)) or abs(p.x) > 1000 or abs(p.y) > 1000: vals.add((p.x, p.y))
                log("%s render uv%d big/inf: %s" % (n, ch, sorted(vals, key=str)[:5]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
