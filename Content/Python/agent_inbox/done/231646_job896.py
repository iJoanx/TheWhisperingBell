import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump896.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    found = {}
    for nm in ("SM_Towers_Towers_122", "SM_Houses_6633", "SM_Towers_Towers_119", "SM_Houses_5998"):
        f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], recursive_paths=True, package_paths=["/Game"])
        hits = [a for a in ar.get_assets(f) if str(a.asset_name) == nm]
        L.append("%s -> %s" % (nm, [str(a.package_name) for a in hits]))
        if hits:
            found[nm] = unreal.load_asset(str(hits[0].package_name))
    sml = unreal.StaticMeshEditorSubsystem() if hasattr(unreal, "StaticMeshEditorSubsystem") else None
    for nm, m in found.items():
        L.append("==== %s" % nm)
        L.append("lods %d  uv channels %d" % (unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_count(m), unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(m, 0)))
        L.append("materials %s" % [(s.material_slot_name, s.material_interface.get_path_name() if s.material_interface else None) for s in m.static_materials])
        L.append("nanite %s" % m.get_editor_property("nanite_settings").enabled)
        try:
            sr = m.get_source_models()[0].build_settings
            L.append("full_precision_uvs %s  high_prec_tangent %s" % (sr.use_full_precision_u_vs, sr.use_high_precision_tangent_basis))
        except Exception as e:
            L.append("build settings err %s" % e)
        md = m.get_static_mesh_description(0)
        nvi = md.get_vertex_instance_count()
        L.append("vertex instances %d" % nvi)
        nuv = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(m, 0)
        for ch in range(nuv):
            vals = {}
            for i in range(nvi):
                uv = md.get_vertex_instance_uv(unreal.VertexInstanceID(i), ch)
                k = (round(uv.x, 4), round(uv.y, 4))
                vals[k] = vals.get(k, 0) + 1
            xs = [k[0] for k in vals]; ys = [k[1] for k in vals]
            top = sorted(vals.items(), key=lambda kv: -kv[1])[:8]
            L.append("UV%d unique %d  x[%.4f..%.4f] y[%.4f..%.4f] top %s" % (ch, len(vals), min(xs), max(xs), min(ys), max(ys), top))
        try:
            cols = {}
            for i in range(nvi):
                c = md.get_vertex_instance_color(unreal.VertexInstanceID(i))
                k = (round(c.r, 3), round(c.g, 3), round(c.b, 3), round(c.a, 3))
                cols[k] = cols.get(k, 0) + 1
            L.append("vertex colors unique %d top %s" % (len(cols), sorted(cols.items(), key=lambda kv: -kv[1])[:6]))
        except Exception as e:
            L.append("vcol err %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
