import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
SMES = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
ANGLE = 60.0     # faces meeting at less than this are shaded smoothly; sharper edges (wall/cap, roof top/underside) stay hard
try:
    N = [getattr(unreal, k) for k in dir(unreal) if k.startswith('GeometryScript') and hasattr(getattr(unreal, k), 'compute_split_normals')][0]
    so = unreal.GeometryScriptSplitNormalsOptions()
    so.set_editor_property('split_by_opening_angle', True)
    so.set_editor_property('opening_angle_deg', ANGLE)
    try: so.set_editor_property('split_by_face_group', False)
    except Exception: pass
    co = unreal.GeometryScriptCalculateNormalsOptions()
    opts = unreal.GeometryScriptCopyMeshToAssetOptions()
    for p, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', True), ('enable_remove_degenerates', False), ('replace_materials', False)):
        try: opts.set_editor_property(p, v)
        except Exception as e: out.append("opt %s %s" % (p, str(e)[:80]))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    names = sorted(str(x.asset_name) for x in ar.get_assets_by_path('/Game/Houses/Meshes', recursive=True) if str(x.asset_name).startswith('SM_Towers'))
    done = 0
    for n in names:
        sm = unreal.load_asset('/Game/Houses/Meshes/' + n)
        bs = SMES.get_lod_build_settings(sm, 0)
        if bs.get_editor_property('recompute_normals'):
            bs.set_editor_property('recompute_normals', False); SMES.set_lod_build_settings(sm, 0, bs)
        dm = unreal.DynamicMesh()
        GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        t0 = GQ.get_num_triangle_i_ds(dm)
        N.compute_split_normals(dm, so, co)
        GA.copy_mesh_to_static_mesh(dm, sm, opts, unreal.GeometryScriptMeshWriteLOD())
        done += 1
    out.append("smoothed %d tower meshes (opening angle %.0f deg)" % (done, ANGLE))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump376.txt", "w").write("\n".join(out))
