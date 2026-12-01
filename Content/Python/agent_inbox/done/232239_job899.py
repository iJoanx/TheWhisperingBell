import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump899.txt"
L = []
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def stats(m):
    md = m.get_static_mesh_description(0)
    out = []
    for ch in range(sms.get_num_uv_channels(m, 0)):
        vals = {}
        for i in range(md.get_vertex_instance_count()):
            u = md.get_vertex_instance_uv(unreal.VertexInstanceID(i), ch)
            k = (round(u.x, 4), round(u.y, 4)); vals[k] = vals.get(k, 0) + 1
        out.append(sorted(vals.items()))
    return out
try:
    m = unreal.load_asset("/Game/Houses/Meshes/SM_Houses_5998")
    L.append("after reimport full precision %s" % sms.get_lod_build_settings(m, 0).get_editor_property("use_full_precision_u_vs"))
    before = stats(m)
    L.append("UV5 before %s" % before[5])
    hu = unreal.load_asset("/Game/Houses/Meshes/SM_Houses_Irregular_871").get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5); L.append("SM_Houses_Irregular_871 UV5 %r %r" % (hu.x, hu.y))
    md = m.get_static_mesh_description(0)
    for i in range(md.get_vertex_instance_count()):
        u = md.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5)
        md.set_vertex_instance_uv(unreal.VertexInstanceID(i), unreal.Vector2D(hu.x, hu.y), 5)
    m.modify()
    try:
        m.build_from_static_mesh_descriptions([md], False, False)   # no fast build: normal pipeline
        L.append("built (fast_build off)")
    except Exception as e:
        L.append("3-arg build failed (%s), using toggle rebuild" % e)
        m.build_from_static_mesh_descriptions([md])
    # force a genuine full rebuild with full-precision UVs: toggle the setting off and on
    bs = sms.get_lod_build_settings(m, 0)
    bs.set_editor_property("use_full_precision_u_vs", False); sms.set_lod_build_settings(m, 0, bs)
    bs.set_editor_property("use_full_precision_u_vs", True); sms.set_lod_build_settings(m, 0, bs)
    L.append("full precision now %s" % sms.get_lod_build_settings(m, 0).get_editor_property("use_full_precision_u_vs"))
    after = stats(m)
    for ch in range(len(before)):
        L.append("UV%d %s" % (ch, "unchanged" if before[ch] == after[ch] else "CHANGED %s -> %s" % (before[ch][:4], after[ch][:4])))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
