import unreal, json
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump630.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
def dec(u, v):
    h = int(round(u)); s = h // 16
    return (h - 16 * s - 1, s, round(1.0 - v, 4))
AU = unreal.GeometryScript_AssetUtils; SP = unreal.GeometryScript_MeshSpatial; Q = unreal.GeometryScript_MeshQueries
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
copt = unreal.GeometryScriptCopyMeshFromAssetOptions(); lod = unreal.GeometryScriptMeshReadLOD()
R = 3000.0          # search radius for the nearest house when nothing is straight under the tower
try:
    plan = json.load(open(D + "tower_plan629.json"))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    assets = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path) == '/Game/Houses/Meshes' and 'tower' not in str(a.asset_name).lower()]
    boxes = []
    for i, a in enumerate(assets):
        m = unreal.load_asset(str(a.package_name))
        if SMS.get_num_uv_channels(m, 0) < 6: continue
        b = m.get_bounds()
        boxes.append((str(a.package_name), b.origin.x - b.box_extent.x, b.origin.x + b.box_extent.x, b.origin.y - b.box_extent.y, b.origin.y + b.box_extent.y))
        if i % 400 == 399: unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    log("house/block meshes indexed: %d" % len(boxes))
    cache = {}
    def mesh(p):
        if p not in cache:
            if len(cache) > 40: cache.clear(); unreal.SystemLibrary.collect_garbage()
            dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(unreal.load_asset(p), dm, copt, lod)
            cache[p] = (dm, pick(SP.build_bvh_for_mesh(dm), 'GeometryScriptDynamicMeshBVH'))
        return cache[p]
    def uv_at(dm, tid):
        r = Q.get_triangle_u_vs(dm, 5, tid)
        return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D'][0]
    def nearest(o, e):
        q = unreal.Vector(o.x, o.y, o.z - e.z + 200.0)          # the tower's base
        best = None
        for p, x0, x1, y0, y1 in boxes:
            if x0 - R <= o.x <= x1 + R and y0 - R <= o.y <= y1 + R:
                dm, bvh = mesh(p)
                tp = pick(SP.find_nearest_point_on_mesh(dm, bvh, q, unreal.GeometryScriptSpatialQueryOptions()), 'GeometryScriptTrianglePoint')
                if not tp.get_editor_property('valid'): continue
                d = (tp.get_editor_property('position') - q).length()
                if best is None or d < best[0]:
                    uv = uv_at(dm, tp.get_editor_property('triangle_id'))
                    best = (d, p, (uv.x, uv.y))
        return best
    def write(m, uv):
        md = m.get_static_mesh_description(0)
        n = md.get_vertex_instance_count()
        for vi in range(n):
            md.set_vertex_instance_uv(unreal.VertexInstanceID(vi), unreal.Vector2D(uv[0], uv[1]), 5)
        m.modify()
        m.build_from_static_mesh_descriptions([md])
        return n
    res = Counter(); first = True; examples = []
    for p in plan:
        tpath, house, huv, tw = p[0], p[1], p[2], p[3]
        tm = unreal.load_asset(tpath)
        if SMS.get_num_uv_channels(tm, 0) < 6: res['skipped (UV channels)'] += 1; continue
        b = tm.get_bounds()
        how = 'house under it'
        if house:
            if tuple(dec(*huv)) == tuple(tw): res['already matching'] += 1; continue
            src = (huv[0], huv[1])
        else:
            nb = nearest(b.origin, b.box_extent)
            if not nb: res['no house within %d' % R] += 1; continue
            src = nb[2]; house = nb[1]; how = 'nearest house %.0f away' % nb[0]
        before = (SMS.get_num_uv_channels(tm, 0), SMS.get_lod_build_settings(tm, 0).get_editor_property('use_full_precision_u_vs'), SMS.get_simple_collision_count(tm) + SMS.get_convex_collision_count(tm))
        write(tm, src)
        after = (SMS.get_num_uv_channels(tm, 0), SMS.get_lod_build_settings(tm, 0).get_editor_property('use_full_precision_u_vs'), SMS.get_simple_collision_count(tm) + SMS.get_convex_collision_count(tm))
        chk = tm.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        if first:
            log("first tower %s: before %s after %s (uv channels, full precision, collision shapes); uv5 now %s" % (tpath.split('/')[-1], before, after, dec(chk.x, chk.y)))
            if before != after or abs(chk.x - src[0]) > 1e-3:
                log("verification FAILED - stopping after the first tower"); break
            first = False
        res['fixed from ' + ('house under it' if how == 'house under it' else 'nearest house')] += 1
        if len(examples) < 12: examples.append("%s: %s -> %s (%s, %s)" % (tpath.split('/')[-1], tuple(tw), dec(*src), house.split('/')[-1], how))
    log("result: %s" % dict(res))
    for x in examples: log("  " + x)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
