# Barn-gable patch, one batch per job; queues the next batch itself when it finishes.
import unreal, json, time, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
BATCH = 40
state_f = D + "barn_state.json"
st = json.load(open(state_f)) if os.path.exists(state_f) else {"next": 0, "patched": 0, "skipped": 0, "faces": 0}
GA, GQ, GU = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_UVs
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
def tri(uvs):
    r = unreal.GeometryScriptUVTriangle()
    for k, q in zip(('uv0', 'uv1', 'uv2'), uvs): r.set_editor_property(k, q)
    return r
barn = json.load(open(D + "barn_houses391.json"))
opts = unreal.GeometryScriptCopyMeshToAssetOptions()
for p, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False)):
    try: opts.set_editor_property(p, v)
    except Exception: pass
t0 = time.time()
err = None
try:
    for n in barn[st["next"]:st["next"] + BATCH]:
        sm = unreal.load_asset('/Game/Houses/Meshes/' + n)
        dm = unreal.DynamicMesh()
        GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        k = 0
        for t in range(GQ.get_num_triangle_i_ds(dm)):
            u1 = tuv(dm, 1, t)
            if len(u1) != 3 or abs((1 - u1[0].y) - 8) > 0.5: continue
            u0 = tuv(dm, 0, t)
            GU.set_mesh_triangle_u_vs(dm, 1, t, tri([unreal.Vector2D(q.x, 1.0 - 9.0) for q in u1]), False)
            GU.set_mesh_triangle_u_vs(dm, 0, t, tri([unreal.Vector2D(q.x * 0.5, q.y) for q in u0]), False)
            k += 1
        if k:
            GA.copy_mesh_to_static_mesh(dm, sm, opts, unreal.GeometryScriptMeshWriteLOD())
            st["patched"] += 1; st["faces"] += k
        else:
            st["skipped"] += 1
        del dm
except Exception:
    import traceback; err = traceback.format_exc()[-1200:]
st["next"] = min(st["next"] + BATCH, len(barn))
json.dump(st, open(state_f, "w"))
try: unreal.SystemLibrary.collect_garbage()
except Exception: pass
line = "%s batch done in %.1fs: %d/%d processed, %d patched, %d already done, %d gable tris%s" % (
    time.strftime('%H:%M:%S'), time.time() - t0, st["next"], len(barn), st["patched"], st["skipped"], st["faces"], (" ERROR " + err) if err else "")
open(D + "barn_progress.txt", "a").write(line + "\n")
if not err and st["next"] < len(barn) and not os.path.exists(D + "barn_STOP"):
    src = open(__file__).read() if '__file__' in globals() and os.path.exists(__file__) else None
    if src is None: src = open(D + "barn_batch_src.py").read()
    open(D + "jobbarn_%03d.py" % (st["next"] // BATCH), "w").write(src)
