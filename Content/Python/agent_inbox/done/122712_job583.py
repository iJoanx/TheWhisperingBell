import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump583.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
try:
    m = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_5905')
    AU = unreal.GeometryScript_AssetUtils; SEL = unreal.GeometryScript_MeshSelection; ED = unreal.GeometryScript_MeshBasicEdit
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    log("before: %s" % unreal.GeometryScript_MeshQueries.get_mesh_info_string(dm))
    box = unreal.Box(unreal.Vector(-1130, 23246, 559), unreal.Vector(-1016, 23362, 1009))
    r = SEL.select_mesh_elements_in_box(dm, box, unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
    sel = pick(r, 'GeometryScriptMeshSelection')
    info = SEL.get_mesh_selection_info(sel)
    log("selection info: %s" % (info,))
    n = [x for x in (info if isinstance(info, tuple) else (info,)) if isinstance(x, int)]
    if n and n[-1] == 12:
        ED.delete_selected_triangles_from_mesh(dm, sel)
        log("after: %s" % unreal.GeometryScript_MeshQueries.get_mesh_info_string(dm))
        opts = unreal.GeometryScriptCopyMeshToAssetOptions()
        for k, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False), ('emit_transaction', True)):
            try: opts.set_editor_property(k, v)
            except Exception as e: log("opt %s: %s" % (k, e))
        m.modify()
        res = AU.copy_mesh_to_static_mesh(dm, m, opts, unreal.GeometryScriptMeshWriteLOD())
        log("copy back: %s" % (res,))
        sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        log("full precision uvs still: %s" % sms.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs'))
        b = m.get_bounds(); log("new bounds o=%s e=%s (not saved)" % (b.origin, b.box_extent))
    else:
        log("unexpected triangle count, nothing changed")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
