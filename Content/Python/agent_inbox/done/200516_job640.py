import unreal, json, math
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump640.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
def v2(r): return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D']
def dec(u, v):
    h = int(round(u)); s = h // 16
    return [h - 16 * s - 1, s, round(1.0 - v, 4)]
AU = unreal.GeometryScript_AssetUtils; SP = unreal.GeometryScript_MeshSpatial; Q = unreal.GeometryScript_MeshQueries; UVS = unreal.GeometryScript_UVs
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def rdlod(t):
    r = unreal.GeometryScriptMeshReadLOD(); r.set_editor_property('lod_type', getattr(unreal.GeometryScriptLODType, t)); return r
def read(m, t):
    dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rdlod(t)); return dm
def uvsig(dm):
    s = []
    for t in range(Q.get_num_triangle_i_ds(dm)):
        for ch in range(5):
            s += [(round(p.x, 3), round(p.y, 3)) for p in v2(Q.get_triangle_u_vs(dm, ch, t))]
    return s
R = 3000.0
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    allm = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path) == '/Game/Houses/Meshes']
    towers = [str(a.package_name) for a in allm if str(a.asset_name).startswith('SM_Towers_Towers')]
    boxes = []
    for i, a in enumerate(allm):
        if 'tower' in str(a.asset_name).lower(): continue
        m = unreal.load_asset(str(a.package_name))
        if SMS.get_num_uv_channels(m, 0) < 6: continue
        b = m.get_bounds()
        boxes.append((str(a.package_name), b.origin.x - b.box_extent.x, b.origin.x + b.box_extent.x, b.origin.y - b.box_extent.y, b.origin.y + b.box_extent.y))
        if i % 400 == 399: unreal.SystemLibrary.collect_garbage()
    cache = {}
    def mesh(p):
        if p not in cache:
            if len(cache) > 40: cache.clear(); unreal.SystemLibrary.collect_garbage()
            dm = read(unreal.load_asset(p), 'SOURCE_MODEL')
            cache[p] = (dm, pick(SP.build_bvh_for_mesh(dm), 'GeometryScriptDynamicMeshBVH'))
        return cache[p]
    targets = {}; res = Counter()
    for tp in towers:
        tm = unreal.load_asset(tp)
        if SMS.get_num_uv_channels(tm, 0) < 6: res['skipped'] += 1; continue
        b = tm.get_bounds(); o = b.origin; e = b.box_extent
        best = None; how = None
        for p, x0, x1, y0, y1 in boxes:                       # 1) straight down through the centre
            if x0 <= o.x <= x1 and y0 <= o.y <= y1:
                dm, bvh = mesh(p)
                hit = pick(SP.find_nearest_ray_intersection_with_mesh(dm, bvh, unreal.Vector(o.x, o.y, o.z + e.z + 5000), unreal.Vector(0, 0, -1), unreal.GeometryScriptSpatialQueryOptions()), 'GeometryScriptRayHitResult')
                if hit.get_editor_property('hit'):
                    z = hit.get_editor_property('hit_position').z
                    if best is None or z > best[0]:
                        uv = v2(Q.get_triangle_u_vs(dm, 5, hit.get_editor_property('hit_triangle_id')))[0]
                        best = (z, (uv.x, uv.y)); how = 'under'
        if best is None:                                      # 2) nearest house surface to the tower's base
            q = unreal.Vector(o.x, o.y, o.z - e.z + 200.0); bd = None
            for p, x0, x1, y0, y1 in boxes:
                if x0 - R <= o.x <= x1 + R and y0 - R <= o.y <= y1 + R:
                    dm, bvh = mesh(p)
                    tpt = pick(SP.find_nearest_point_on_mesh(dm, bvh, q, unreal.GeometryScriptSpatialQueryOptions()), 'GeometryScriptTrianglePoint')
                    if not tpt.get_editor_property('valid'): continue
                    d = (tpt.get_editor_property('position') - q).length()
                    if bd is None or d < bd:
                        bd = d; uv = v2(Q.get_triangle_u_vs(dm, 5, tpt.get_editor_property('triangle_id')))[0]
                        best = (d, (uv.x, uv.y)); how = 'nearest'
        cur = tm.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        if best is None: res['no house near'] += 1; continue
        same = dec(cur.x, cur.y) == dec(*best[1])
        res[('already right' if same else 'needs change') + ' (' + how + ')'] += 1
        if not same: targets[tp] = [best[1][0], best[1][1], dec(cur.x, cur.y), dec(*best[1])]
    json.dump(targets, open(D + "tower_targets640.json", "w"))
    log("towers %d: %s" % (len(towers), dict(res)))
    # ---- test on tower 140 only
    tp = '/Game/Houses/Meshes/SM_Towers_Towers_140'
    if tp in targets:
        tgt = targets[tp]; m = unreal.load_asset(tp)
        before = uvsig(read(m, 'RENDER_DATA'))
        dm = read(m, 'SOURCE_MODEL')
        for t in range(Q.get_num_triangle_i_ds(dm)):
            tri = unreal.GeometryScriptUVTriangle()
            for k in ('uv0', 'uv1', 'uv2'): tri.set_editor_property(k, unreal.Vector2D(tgt[0], tgt[1]))
            UVS.set_mesh_triangle_u_vs(dm, 5, t, tri)
        o2 = unreal.GeometryScriptCopyMeshToAssetOptions()
        for k, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False), ('emit_transaction', False)):
            o2.set_editor_property(k, v)
        m.modify(); AU.copy_mesh_to_static_mesh(dm, m, o2, unreal.GeometryScriptMeshWriteLOD())
        try: unreal.AssetCompilingManager.get().finish_all_compilation()
        except Exception: pass
        rdm = read(m, 'RENDER_DATA')
        after = uvsig(rdm)
        u5 = v2(Q.get_triangle_u_vs(rdm, 5, 0))[0]
        inf = sum(1 for x in after if not (math.isfinite(x[0]) and math.isfinite(x[1])))
        log("140: %s -> %s ; UV0-4 unchanged in render data: %s ; infinities: %d ; render UV5 now %s ; full precision %s (not saved)" % (tgt[2], tgt[3], before == after, inf, dec(u5.x, u5.y), SMS.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs')))
    else:
        log("140 needs no change")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
