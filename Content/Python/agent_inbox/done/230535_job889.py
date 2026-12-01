import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump889.txt"
L = []
try:
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    m = unreal.load_asset("/Game/Houses/Meshes/SM_Towers_Towers_119")
    m.modify()
    bs = sms.get_lod_build_settings(m, 0)
    bs.set_editor_property("use_full_precision_u_vs", True)
    sms.set_lod_build_settings(m, 0, bs)   # full rebuild through the normal pipeline
    L.append("rebuilt, full precision %s" % sms.get_lod_build_settings(m, 0).get_editor_property("use_full_precision_u_vs"))
    md = m.get_static_mesh_description(0)
    L.append("UV2 sample %s  UV4 max x %s  UV5 %s" % (
        md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 2),
        max(md.get_vertex_instance_uv(unreal.VertexInstanceID(i), 4).x for i in range(md.get_vertex_instance_count())),
        md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
