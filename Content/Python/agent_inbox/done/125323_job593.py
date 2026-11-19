import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump593.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
try:
    for name in ('SM_Towers_Towers_06', 'SM_Towers_Towers_00', 'SM_Towers_Towers_01'):
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        a = [x for x in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(x.asset_name) == name][0]
        m = unreal.load_asset(str(a.package_name))
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        vl = pick(unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True), 'GeometryScriptVectorList')
        a_ = unreal.GeometryScript_List.convert_vector_list_to_array(vl); V = list(a_[0] if isinstance(a_, tuple) else a_)
        zmin = min(v.z for v in V)
        xs = [v.x for v in V]; ys = [v.y for v in V]; cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2
        rings = {}
        for v in V:
            k = round(v.z / 5.0) * 5
            rr = math.hypot(v.x - cx, v.y - cy)
            lo, hi, n = rings.get(k, (1e9, 0, 0))
            rings[k] = (min(lo, rr), max(hi, rr), n + 1)
        log("%s (%d verts): z-above-ground : min..max radius (count)" % (name, len(V)))
        log("   " + "  ".join("%d:%d..%d(%d)" % (z - zmin, lo, hi, n) for z, (lo, hi, n) in sorted(rings.items())))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
