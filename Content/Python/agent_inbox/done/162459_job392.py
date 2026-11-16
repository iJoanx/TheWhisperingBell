import unreal, json, time
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ, GU = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_UVs
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
def tri(uvs):
    r = unreal.GeometryScriptUVTriangle()
    for k, q in zip(('uv0', 'uv1', 'uv2'), uvs): r.set_editor_property(k, q)
    return r
t0 = time.time()
try:
    barn = json.load(open(D + "barn_houses391.json"))
    opts = unreal.GeometryScriptCopyMeshToAssetOptions()
    for p, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False)):
        try: opts.set_editor_property(p, v)
        except Exception: pass
    done, faces, log = 0, 0, []
    for n in barn:
        sm = unreal.load_asset('/Game/Houses/Meshes/' + n)
        dm = unreal.DynamicMesh()
        GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        k = 0
        for t in range(GQ.get_num_triangle_i_ds(dm)):
            u1 = tuv(dm, 1, t)
            if len(u1) != 3 or abs((1 - u1[0].y) - 8) > 0.5: continue
            u0 = tuv(dm, 0, t)
            GU.set_mesh_triangle_u_vs(dm, 1, t, tri([unreal.Vector2D(q.x, 1.0 - 9.0) for q in u1]), False)     # class 8 -> 9 (BarnRoof)
            GU.set_mesh_triangle_u_vs(dm, 0, t, tri([unreal.Vector2D(q.x * 0.5, q.y) for q in u0]), False)     # gable u 0..2 -> 0..1
            k += 1
        if k:
            GA.copy_mesh_to_static_mesh(dm, sm, opts, unreal.GeometryScriptMeshWriteLOD())
            done += 1; faces += k
        if len(log) < 3: log.append("%s: %d gable triangles" % (n, k))
    # check one
    sm = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_4308')
    dm = unreal.DynamicMesh()
    GA.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    chk = []
    for t in range(GQ.get_num_triangle_i_ds(dm)):
        u1 = tuv(dm, 1, t)
        if u1 and abs((1 - u1[0].y) - 9) < 0.5: chk.append([(round(q.x, 2), round(q.y, 2)) for q in tuv(dm, 0, t)])
    out.append("patched %d barn houses (%d gable triangles) in %.0fs" % (done, faces, time.time() - t0))
    out += log
    out.append("SM_Houses_4308 class-9 faces now: %d, uv0 %s" % (len(chk), chk[:3]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump392.txt", "w").write("\n".join(out))
