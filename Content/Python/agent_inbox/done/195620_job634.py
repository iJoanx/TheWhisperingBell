import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump634.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    AU = unreal.GeometryScript_AssetUtils
    m = unreal.load_asset('/Game/Houses/Meshes/SM_Towers_Towers_140')
    before = (SMS.get_num_uv_channels(m, 0), SMS.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs'), SMS.get_convex_collision_count(m))
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    o = unreal.GeometryScriptCopyMeshToAssetOptions()
    for k, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False), ('emit_transaction', False)):
        o.set_editor_property(k, v)
    m.modify()
    AU.copy_mesh_to_static_mesh(dm, m, o, unreal.GeometryScriptMeshWriteLOD())
    after = (SMS.get_num_uv_channels(m, 0), SMS.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs'), SMS.get_convex_collision_count(m))
    uv = m.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
    log("140 rewritten: before %s after %s (uv channels, full precision, convex collision); uv5 %s (not saved)" % (before, after, (uv.x, uv.y)))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
