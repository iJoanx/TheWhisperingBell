import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump595.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
def verts_of(d):
    vl = pick(unreal.GeometryScript_MeshQueries.get_all_vertex_positions(d, True), 'GeometryScriptVectorList')
    a = unreal.GeometryScript_List.convert_vector_list_to_array(vl); return list(a[0] if isinstance(a, tuple) else a)
def prof(V, cx, cy, z0):
    rings = {}
    for v in V:
        k = int(round(v.z - z0))
        rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
    return "  ".join("%d:%d" % (z, r) for z, r in sorted(rings.items()))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    allm = {str(x.asset_name): str(x.package_name) for x in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(x.asset_name).startswith('SM_Towers_Towers_0')}
    for name in ('SM_Towers_Towers_00', 'SM_Towers_Towers_06'):
        m = unreal.load_asset(allm[name])
        dm = unreal.DynamicMesh(); unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        V = verts_of(dm); xs = [v.x for v in V]; ys = [v.y for v in V]; cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2; z0 = min(v.z for v in V)
        coll = pick(unreal.GeometryScript_Collision.get_simple_collision_from_static_mesh(m), 'GeometryScriptSimpleCollision')
        n = unreal.GeometryScript_Collision.get_simple_collision_shape_count(coll)
        hm = unreal.DynamicMesh()
        unreal.GeometryScript_Primitives.append_simple_collision_shapes(hm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), coll, unreal.GeometryScriptSimpleCollisionTriangulationOptions())
        HV = verts_of(hm)
        log("%s  shapes=%s" % (name, n))
        log("  visible mesh  height:radius  %s" % prof(V, cx, cy, z0))
        log("  collision     height:radius  %s" % prof(HV, cx, cy, z0))
        bs = m.get_editor_property('body_setup')
        try: log("  collision trace flag: %s" % bs.get_editor_property('collision_trace_flag'))
        except Exception: pass
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
