import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump636.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s" % tn)
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries
    # 1. tower 140: restore its new UV5 in the source
    m = unreal.load_asset('/Game/Houses/Meshes/SM_Towers_Towers_140')
    md = m.get_static_mesh_description(0)
    for vi in range(md.get_vertex_instance_count()):
        md.set_vertex_instance_uv(unreal.VertexInstanceID(vi), unreal.Vector2D(2.0, 0.91), 5)
    m.modify(); m.build_from_static_mesh_descriptions([md])
    # 2. forced real rebuild of every tower (toggle full precision off and on)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    towers = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path) == '/Game/Houses/Meshes' and str(a.asset_name).startswith('SM_Towers_Towers')]
    rd = unreal.GeometryScriptMeshReadLOD()
    try: rd.set_editor_property('lod_type', unreal.GeometryScriptLODType.RENDER_DATA)
    except Exception as e: log("render-data read option: %s" % e)
    res = Counter(); bad = []
    for i, a in enumerate(towers):
        tm = unreal.load_asset(str(a.package_name)); tm.modify()
        for flag in (False, True):
            bs = SMS.get_lod_build_settings(tm, 0); bs.set_editor_property('use_full_precision_u_vs', flag)
            SMS.set_lod_build_settings(tm, 0, bs)
        src = tm.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(tm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rd)
        r = Q.get_triangle_u_vs(dm, 5, 0); uvr = [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D'][0]
        ok = abs(uvr.x - src.x) < 1e-3 and abs(uvr.y - src.y) < 1e-3
        res['render data matches source' if ok else 'MISMATCH'] += 1
        if not ok and len(bad) < 8: bad.append((str(a.asset_name), (src.x, src.y), (uvr.x, uvr.y)))
        if i % 30 == 29: unreal.SystemLibrary.collect_garbage()
    log("towers: %d  %s" % (len(towers), dict(res)))
    for b in bad: log("  mismatch %s source %s render %s" % b)
    u = unreal.load_asset('/Game/Houses/Meshes/SM_Towers_Towers_140').get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
    log("140 uv5 now %s, full precision %s (not saved)" % ((u.x, u.y), SMS.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
