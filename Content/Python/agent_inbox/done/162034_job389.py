import unreal, collections, math
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    names = sorted(str(x.asset_name) for x in ar.get_assets_by_path('/Game/Houses/Meshes', recursive=True) if str(x.asset_name).startswith('SM_Houses'))
    stats = collections.defaultdict(lambda: collections.Counter())
    rng = collections.defaultdict(lambda: [1e9, -1e9, 1e9, -1e9])
    found = 0
    examples = []
    for n in names[::25]:
        sm = unreal.load_asset('/Game/Houses/Meshes/' + n)
        dm = unreal.DynamicMesh()
        GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        has9 = False
        for t in range(GQ.get_num_triangle_i_ds(dm)):
            u1 = tuv(dm, 1, t); u2 = tuv(dm, 2, t)
            if not u1 or not u2: continue
            cls = 1 - u1[0].y; sp = u1[0].x; rows = u2[0].x; pk = 1 - u2[0].y
            c = int(round(cls))
            stats[c]['n'] += 1
            r = rng[c]
            r[0] = min(r[0], sp); r[1] = max(r[1], sp); r[2] = min(r[2], rows); r[3] = max(r[3], rows)
            # what the packed value decodes to
            one = math.floor((math.floor(pk + 0.5) + 0.5) / 100000.0)
            packed = math.floor(cls + 0.5) + 16 * one + 32 * math.floor(sp + 0.5) + 4096 * math.floor(rows + 0.5)
            rr = math.floor(packed / 4096.0); pr = packed - rr * 4096; spd = math.floor(pr / 32.0); pr -= spd * 32; od = math.floor(pr / 16.0); cd = pr - od * 16
            if cd != c: stats[c]['decode_wrong'] += 1
            if c == 9: has9 = True
        if has9 and len(examples) < 5: examples.append(n)
    for c in sorted(stats): out.append("class %d: %s, special %.2f..%.2f, rows %.2f..%.2f" % (c, dict(stats[c]), *rng[c]))
    out.append("houses with class 9 faces (sampled): %s" % examples)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump389.txt", "w", encoding="utf-8").write("\n".join(out))
