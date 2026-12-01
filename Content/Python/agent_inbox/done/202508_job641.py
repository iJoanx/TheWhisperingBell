import unreal, math
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump641.txt", "w", encoding="utf-8").write("\n".join(out))
def v2(r): return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D']
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries
    rd = unreal.GeometryScriptMeshReadLOD(); rd.set_editor_property('lod_type', unreal.GeometryScriptLODType.RENDER_DATA)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    towers = sorted(str(a.package_name) for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.asset_name).startswith('SM_Towers_Towers'))
    res = Counter(); bad = []
    for tp in towers:
        m = unreal.load_asset(tp)
        fp = SMS.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs')
        dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rd)
        inf = 0
        for t in range(Q.get_num_triangle_i_ds(dm)):
            for ch in (2, 3):
                for p in v2(Q.get_triangle_u_vs(dm, ch, t)):
                    if not (math.isfinite(p.x) and math.isfinite(p.y)): inf += 1
        key = ('full precision ON' if fp else 'full precision OFF') + (', render data BROKEN' if inf else ', render data ok')
        res[key] += 1
        if inf and len(bad) < 10: bad.append(tp.split('/')[-1])
    log("towers %d: %s" % (len(towers), dict(res)))
    log("broken e.g.: %s" % bad)
    log("(read only)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
