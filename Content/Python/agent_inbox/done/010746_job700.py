import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump700.txt"
L = []
try:
    p = "/Game/Houses/Meshes/SM_Houses_Field_1818"
    sm = unreal.load_asset(p)
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    bs = ses.get_lod_build_settings(sm, 0)
    for k in ["use_full_precision_u_vs", "use_high_precision_tangent_basis", "remove_degenerates", "recompute_normals",
              "recompute_tangents", "use_mikk_t_space", "generate_lightmap_u_vs", "compute_weighted_normals"]:
        try: L.append("build %s = %s" % (k, bs.get_editor_property(k)))
        except Exception: pass
    L.append("uv channels %d, lods %d, nanite %s" % (ses.get_num_uv_channels(sm, 0), ses.get_lod_count(sm),
             sm.get_editor_property("nanite_settings").get_editor_property("enabled")))
    md = sm.get_static_mesh_description(0)
    n = md.get_triangle_count()
    mixed = {3: 0, 4: 0}; examples = []
    big = 0
    for ti in range(n):
        vis = md.get_triangle_vertex_instances(unreal.TriangleID(ti))
        for ch in (3, 4):
            uvs = [md.get_vertex_instance_uv(vi, ch) for vi in vis]
            if any(abs(u.x - uvs[0].x) > 1e-3 or abs(u.y - uvs[0].y) > 1e-3 for u in uvs):
                mixed[ch] += 1
                if len(examples) < 8:
                    examples.append("tri %d ch%d %s" % (ti, ch, [(round(u.x, 3), round(u.y, 3)) for u in uvs]))
            if max(abs(u.x) for u in uvs) > 2048 or max(abs(u.y) for u in uvs) > 2048:
                big += 1
    L.append("triangles %d; with differing corners: UV3 %d, UV4 %d; triangles with |UV3/4| > 2048: %d" % (n, mixed[3], mixed[4], big))
    L += examples
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
