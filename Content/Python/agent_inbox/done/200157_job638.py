import unreal, json, math
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump638.txt", "w", encoding="utf-8").write("\n".join(out))
AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries; UVS = unreal.GeometryScript_UVs
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def v2(r): return [x for x in (r if isinstance(r, tuple) else (r,)) if type(x).__name__ == 'Vector2D']
def rdlod(t):
    r = unreal.GeometryScriptMeshReadLOD(); r.set_editor_property('lod_type', getattr(unreal.GeometryScriptLODType, t)); return r
def read(m, t):
    dm = unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), rdlod(t)); return dm
def dec(u, v):
    h = int(round(u)); s = h // 16
    return [h - 16 * s - 1, s, round(1.0 - v, 4)]
def check(m, target):
    dm = read(m, 'RENDER_DATA'); bad = 0
    for t in range(Q.get_num_triangle_i_ds(dm)):
        u2 = v2(Q.get_triangle_u_vs(dm, 2, t)); u5 = v2(Q.get_triangle_u_vs(dm, 5, t))
        if any((not math.isfinite(p.y)) or (abs(p.y) > 1.5 and abs(abs(p.y) - 99999.0) > 0.01) for p in u2): bad += 1
        if any(abs(p.x - target[0]) > 1e-4 or abs(p.y - target[1]) > 1e-4 for p in u5): bad += 1
    return bad
try:
    plan = {p[0]: p for p in json.load(open(D + "tower_plan629.json"))}
    names = sorted(plan, key=lambda p: (0 if p.endswith('_140') else 1, p))
    o = unreal.GeometryScriptCopyMeshToAssetOptions()
    for k, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False), ('emit_transaction', False)):
        o.set_editor_property(k, v)
    res = Counter(); ex = []
    for i, tp in enumerate(names):
        m = unreal.load_asset(tp)
        orig = plan[tp][3]
        cands = []
        md = m.get_static_mesh_description(0); a = md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5); cands.append((a.x, a.y))
        for t in ('RENDER_DATA', 'SOURCE_MODEL'):
            u = v2(Q.get_triangle_u_vs(read(m, t), 5, 0)); cands.append((u[0].x, u[0].y))
        new = [c for c in cands if math.isfinite(c[0]) and math.isfinite(c[1]) and dec(*c) != list(orig)]
        target = (round(new[0][0]), new[0][1]) if new else (float(orig[0] + 1 + 16 * orig[1]), round(1.0 - orig[2], 4))
        target = (float(target[0]), float(target[1]))
        dm = read(m, 'SOURCE_MODEL')
        for t in range(Q.get_num_triangle_i_ds(dm)):
            tri = unreal.GeometryScriptUVTriangle()
            for k in ('uv0', 'uv1', 'uv2'): tri.set_editor_property(k, unreal.Vector2D(*target))
            UVS.set_mesh_triangle_u_vs(dm, 5, t, tri)
        m.modify()
        AU.copy_mesh_to_static_mesh(dm, m, o, unreal.GeometryScriptMeshWriteLOD())
        bs = SMS.get_lod_build_settings(m, 0)
        if not bs.get_editor_property('use_full_precision_u_vs'):
            bs.set_editor_property('use_full_precision_u_vs', True); SMS.set_lod_build_settings(m, 0, bs)
        bad = check(m, target)
        res['ok' if bad == 0 else 'STILL BAD'] += 1
        res['house value' if new else 'original value'] += 1
        if len(ex) < 6 or bad: ex.append("%s -> %s (%s) bad=%d" % (tp.split('/')[-1], dec(*target), 'new' if new else 'orig', bad))
        if i == 0 and bad:
            log("first tower (140) still bad - stopping"); break
        if i % 20 == 19: unreal.SystemLibrary.collect_garbage()
    log("towers: %s" % dict(res))
    for x in ex[:20]: log("  " + x)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
