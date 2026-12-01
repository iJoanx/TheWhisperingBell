import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump654.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    Q = unreal.GeometryScript_MeshQueries
    log("verts %d tris %d" % (Q.get_vertex_count(dm), Q.get_num_triangle_i_ds(dm)))
    for fn in ("get_is_closed_mesh", "get_num_open_border_edges", "get_num_open_border_loops", "get_is_dense_mesh", "get_num_connected_components"):
        try:
            r = getattr(Q, fn)(dm); log("%s = %s" % (fn, r))
        except Exception as ex: log("%s ? %s" % (fn, str(ex)[:80]))
    # where are the open edges? walk the triangles' edges
    tri_ids = Q.get_all_triangle_i_ds(dm)
    tri_ids = tri_ids[0] if isinstance(tri_ids, tuple) else tri_ids
    from collections import Counter
    cnt = Counter(); pos = {}
    for t in tri_ids.list if hasattr(tri_ids, "list") else tri_ids:
        r = Q.get_triangle_indices(dm, t)
        tri = r[0] if isinstance(r, tuple) else r
        vs = [tri.a, tri.b, tri.c]
        for i in range(3):
            a, b = vs[i], vs[(i + 1) % 3]
            cnt[(min(a, b), max(a, b))] += 1
    open_e = [e for e, n in cnt.items() if n == 1]
    nm = [e for e, n in cnt.items() if n > 2]
    log("open (border) edges %d, edges with >2 triangles %d" % (len(open_e), len(nm)))
    zs = []
    for a, b in open_e:
        pa = Q.get_vertex_position(dm, a); pa = pa[0] if isinstance(pa, tuple) else pa
        pb = Q.get_vertex_position(dm, b); pb = pb[0] if isinstance(pb, tuple) else pb
        zs.append(((pa.x + pb.x) / 2, (pa.y + pb.y) / 2, (pa.z + pb.z) / 2))
    if zs:
        zz = sorted(z for _, _, z in zs)
        log("open edge z (cm): min %.0f  p25 %.0f  median %.0f  p75 %.0f  max %.0f" % (zz[0], zz[len(zz)//4], zz[len(zz)//2], zz[3*len(zz)//4], zz[-1]))
        # bucket by z (5 m)
        b = Counter(int(z // 500) * 5 for z in zz)
        log("open edges per 5 m of height: %s" % dict(sorted(b.items())))
    bb = Q.get_mesh_bounding_box(dm)
    log("bounds z %.0f .. %.0f cm" % (bb.min.z, bb.max.z))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
