import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump888.txt"
L = []
try:
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for p in ("/Game/Houses/Meshes/SM_Towers_Towers_119", "/Game/Houses/Meshes/SM_Houses_5998"):
        m = unreal.load_asset(p)
        bs = sms.get_lod_build_settings(m, 0)
        L.append("==== %s" % p.split("/")[-1])
        L.append("build: " + ", ".join("%s=%s" % (k, bs.get_editor_property(k)) for k in ("use_full_precision_u_vs", "use_high_precision_tangent_basis", "recompute_normals", "recompute_tangents", "remove_degenerates", "use_mikk_t_space", "generate_lightmap_u_vs", "src_lightmap_index", "dst_lightmap_index")))
        md = m.get_static_mesh_description(0)
        nvi = md.get_vertex_instance_count()
        L.append("vertex instances %d  uv channels %d" % (nvi, sms.get_num_uv_channels(m, 0)))
        for ch in range(sms.get_num_uv_channels(m, 0)):
            vals = {}
            for i in range(nvi):
                uv = md.get_vertex_instance_uv(unreal.VertexInstanceID(i), ch)
                k = (round(uv.x, 4), round(uv.y, 4))
                vals[k] = vals.get(k, 0) + 1
            xs = [k[0] for k in vals]; ys = [k[1] for k in vals]
            L.append("UV%d unique %d  x[%.4f..%.4f] y[%.4f..%.4f] top %s" % (ch, len(vals), min(xs), max(xs), min(ys), max(ys), sorted(vals.items(), key=lambda kv: -kv[1])[:8]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
