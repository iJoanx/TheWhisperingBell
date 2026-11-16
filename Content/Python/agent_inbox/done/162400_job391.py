import unreal, json, time
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
t0 = time.time()
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    names = sorted(str(x.asset_name) for x in ar.get_assets_by_path('/Game/Houses/Meshes', recursive=True) if str(x.asset_name).startswith('SM_Houses'))
    barn, plain_examples, gabled = [], [], 0
    for i, n in enumerate(names):
        sm = unreal.load_asset('/Game/Houses/Meshes/' + n)
        dm = unreal.DynamicMesh()
        GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        has8 = kink = False
        vs = set()
        for t in range(GQ.get_num_triangle_i_ds(dm)):
            u1 = tuv(dm, 1, t)
            if not u1 or abs((1 - u1[0].y) - 8) > 0.5: continue
            has8 = True
            for q in tuv(dm, 0, t):
                vs.add(round(q.y, 2))
                if 0.05 < q.y < 0.95: kink = True
        if has8:
            gabled += 1
            if kink: barn.append(n)
            elif len(plain_examples) < 3: plain_examples.append((n, sorted(vs)))
        if i % 500 == 0:
            open(D + "dump391.txt", "w").write("progress %d/%d, %.0fs, barn so far %d" % (i, len(names), time.time() - t0, len(barn)))
    json.dump(barn, open(D + "barn_houses391.json", "w"))
    out.append("scanned %d houses in %.0fs: %d have gables, %d are barn (kinked gable)" % (len(names), time.time() - t0, gabled, len(barn)))
    out.append("barn examples: %s" % barn[:12])
    out.append("plain gable examples (their gable v values): %s" % plain_examples)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump391.txt", "w").write("\n".join(out))
