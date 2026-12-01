import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump696.txt"
L = []
def stats(vals):
    if not vals: return "none"
    xs = [v[0] for v in vals]; ys = [v[1] for v in vals]
    return "u %.2f..%.2f  v %.2f..%.2f  (n=%d)" % (min(xs), max(xs), min(ys), max(ys), len(vals))
try:
    for p in ["/Game/Houses/Meshes/SM_Towers_Field_00", "/Game/Houses/Meshes/SM_Towers_Field_03",
              "/Game/Houses/Meshes/SM_Towers_Towers_00", "/Game/Houses/Meshes/SM_Towers_Towers_05"]:
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            L.append(p + " missing"); continue
        sm = unreal.load_asset(p)
        md = sm.get_static_mesh_description(0)
        nch = md.get_num_uv_element_channels() if hasattr(md, "get_num_uv_element_channels") else 6
        # roof = triangles whose normal points up a lot and that sit in the top part of the mesh
        b = sm.get_bounding_box()
        zmin, zmax = b.min.z, b.max.z
        roof = {c: [] for c in range(6)}
        wall = {c: [] for c in range(6)}
        n_tri = md.get_triangle_count()
        step = max(1, n_tri // 400)
        for ti in range(0, n_tri, step):
            tid = unreal.TriangleID(ti)
            vis = md.get_triangle_vertex_instances(tid)
            pts = [md.get_vertex_position(md.get_vertex_instance_vertex(vi)) for vi in vis]
            e1 = pts[1] - pts[0]; e2 = pts[2] - pts[0]
            n = e1.cross(e2); ln = n.length()
            if ln < 1e-6: continue
            nz = n.z / ln
            cz = (pts[0].z + pts[1].z + pts[2].z) / 3
            target = roof if (abs(nz) > 0.3 and cz > zmin + 0.6 * (zmax - zmin)) else (wall if abs(nz) < 0.2 else None)
            if target is None: continue
            for c in range(6):
                for vi in vis:
                    try:
                        uv = md.get_vertex_instance_uv(vi, c)
                        target[c].append((uv.x, uv.y))
                    except Exception:
                        pass
        L.append("%s  tris=%d z %.0f..%.0f" % (p.split("/")[-1], n_tri, zmin, zmax))
        for c in range(6):
            L.append("   roof UV%d %s" % (c, stats(roof[c])))
        for c in range(3):
            L.append("   wall UV%d %s" % (c, stats(wall[c])))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
