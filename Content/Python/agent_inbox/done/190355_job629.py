import unreal, json
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump629.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
def dec(u, v):
    h = int(round(u)); s = h // 16
    return (h - 16 * s - 1, s, round(1.0 - v, 4))
AU = unreal.GeometryScript_AssetUtils; SP = unreal.GeometryScript_MeshSpatial; Q = unreal.GeometryScript_MeshQueries
copt = unreal.GeometryScriptCopyMeshFromAssetOptions(); lod = unreal.GeometryScriptMeshReadLOD()
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    assets = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path).startswith('/Game/Houses')]
    log("meshes under /Game/Houses: %d; folders: %s" % (len(assets), Counter(str(a.package_path) for a in assets).most_common(8)))
    pref = Counter(str(a.asset_name).rsplit('_', 1)[0] for a in assets)
    log("name patterns: %s" % pref.most_common(12))
    towers, others, few = [], [], []
    for i, a in enumerate(assets):
        m = unreal.load_asset(str(a.package_name)); b = m.get_bounds()
        if SMS.get_num_uv_channels(m, 0) < 6:
            few.append((str(a.asset_name), SMS.get_num_uv_channels(m, 0))); continue
        rec = (str(a.package_name), b.origin.x - b.box_extent.x, b.origin.x + b.box_extent.x, b.origin.y - b.box_extent.y, b.origin.y + b.box_extent.y, b.origin, b.box_extent)
        (towers if 'tower' in str(a.asset_name).lower() else others).append(rec)
        if i % 400 == 399: unreal.SystemLibrary.collect_garbage()
    log("towers %d, house/block meshes %d; skipped (fewer than 6 UV channels): %d %s" % (len(towers), len(others), len(few), few[:15]))
    res = Counter(); plan = []; cache = {}; first_err = None
    for t in towers:
        o = t[5]; e = t[6]
        tm = unreal.load_asset(t[0])
        md = tm.get_static_mesh_description(0); tuv = md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        tw = dec(tuv.x, tuv.y)
        cands = [h for h in others if h[1] <= o.x <= h[2] and h[3] <= o.y <= h[4]]
        best = None
        for h in cands:
            try:
                if h[0] not in cache:
                    dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(unreal.load_asset(h[0]), dm, copt, lod)
                    bvh = pick(SP.build_bvh_for_mesh(dm), 'GeometryScriptDynamicMeshBVH')
                    cache[h[0]] = (dm, bvh)
                dm, bvh = cache[h[0]]
                r = SP.find_nearest_ray_intersection_with_mesh(dm, bvh, unreal.Vector(o.x, o.y, o.z + e.z + 5000), unreal.Vector(0, 0, -1), unreal.GeometryScriptSpatialQueryOptions())
                hit = pick(r, 'GeometryScriptRayHitResult')
                if not hit.get_editor_property('hit'): continue
                tid = hit.get_editor_property('hit_triangle_id'); z = hit.get_editor_property('hit_position').z
                uvr = Q.get_triangle_u_vs(dm, 5, tid)
                uv = [x for x in (uvr if isinstance(uvr, tuple) else (uvr,)) if type(x).__name__ == 'Vector2D'][0]
                if best is None or z > best[0]: best = (z, h[0], dec(uv.x, uv.y), (uv.x, uv.y))
            except Exception as ex:
                if not first_err: first_err = "%s: %s" % (h[0], ex)
        if len(cache) > 60: cache.clear(); unreal.SystemLibrary.collect_garbage()
        if not best:
            res['no house below'] += 1; plan.append((t[0], None, None, tw)); continue
        same = best[2] == tw
        res['matches its house' if same else 'differs from its house'] += 1
        if tw[0] < 0: res['tower has no ward'] += 1
        plan.append((t[0], best[1], best[3], tw, best[2]))
    log("result: %s" % dict(res))
    if first_err: log("first error: %s" % first_err)
    for p in plan[:15]:
        log("  %s tower=%s  under=%s %s" % (p[0].split('/')[-1], p[3], p[1].split('/')[-1] if p[1] else None, p[4] if len(p) > 4 else ''))
    json.dump(plan, open(D + "tower_plan629.json", "w"), default=str)
    log("(read only)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
