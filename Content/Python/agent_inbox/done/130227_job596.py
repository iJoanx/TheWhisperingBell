import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump596.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
AU = unreal.GeometryScript_AssetUtils; CO = unreal.GeometryScript_Collision
SEL = unreal.GeometryScript_MeshSelection; ED = unreal.GeometryScript_MeshEdits; Q = unreal.GeometryScript_MeshQueries
copt = unreal.GeometryScriptCopyMeshFromAssetOptions(); lod = unreal.GeometryScriptMeshReadLOD()
gopt = unreal.GeometryScriptCollisionFromMeshOptions()
gopt.set_editor_property('method', unreal.GeometryScriptCollisionGenerationMethod.CONVEX_HULLS)
gopt.set_editor_property('max_convex_hulls_per_mesh', 1)
for k, v in (('simplify_hulls', False), ('convex_hull_target_face_count', 1000)):
    try: gopt.set_editor_property(k, v)
    except Exception as e: log("opt %s err %s" % (k, e))
try: log("collision options: %s" % gopt.to_dict())
except Exception as e: log("opts dump err %s" % e)
sopt = unreal.GeometryScriptSetSimpleCollisionOptions()
TRI = unreal.GeometryScriptMeshSelectionType.TRIANGLES
dm = unreal.DynamicMesh()
def load(m):
    global dm
    try: dm.reset()
    except Exception: dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(m, dm, copt, lod)
    return dm
def verts_of(d):
    vl = pick(Q.get_all_vertex_positions(d, True), 'GeometryScriptVectorList')
    a = unreal.GeometryScript_List.convert_vector_list_to_array(vl)
    return list(a[0] if isinstance(a, tuple) else a)
def dp(pts, tol):
    if len(pts) < 3: return pts
    (z0, r0), (z1, r1) = pts[0], pts[-1]
    best, bi = -1, 0
    for j in range(1, len(pts) - 1):
        z, rr = pts[j]
        t = (z - z0) / (z1 - z0) if z1 != z0 else 0
        d = abs(rr - (r0 + t * (r1 - r0)))
        if d > best: best, bi = d, j
    if best <= tol: return [pts[0], pts[-1]]
    return dp(pts[:bi + 1], tol)[:-1] + dp(pts[bi:], tol)
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent); mm = c.static_mesh if c else None
        if a.get_class().get_name() == 'StaticMeshActor' and mm and mm.get_name().startswith('SM_Towers_'): meshes[mm.get_name()] = mm
    acts = None
    done = 0; bad = []; hist = {}
    for i, (name, m) in enumerate(sorted(meshes.items())):
        try:
            V = verts_of(load(m))
            xs = [v.x for v in V]; ys = [v.y for v in V]; cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2
            rings = {}
            for v in V:
                k = round(v.z, 1)
                rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
            # merge rings closer than 1 unit
            prof = []
            for z, r in sorted(rings.items()):
                if prof and z - prof[-1][0] < 1: prof[-1] = (prof[-1][0], max(prof[-1][1], r))
                else: prof.append((z, r))
            seg = dp(prof, 4.0)
            comb = None; pieces = 0
            for (za, _), (zb, _) in zip(seg[:-1], seg[1:]):
                d = load(m)
                box = unreal.Box(unreal.Vector(cx - 1e5, cy - 1e5, za - 0.5), unreal.Vector(cx + 1e5, cy + 1e5, zb + 0.5))
                sel = pick(SEL.select_mesh_elements_in_box(d, box, TRI, True, 3), 'GeometryScriptMeshSelection')   # triangles NOT fully inside the slice
                ED.delete_selected_triangles_from_mesh(d, sel)
                if Q.get_num_triangle_i_ds(d) < 2: continue
                piece = pick(CO.generate_collision_from_mesh(d, gopt), 'GeometryScriptSimpleCollision')
                comb = piece if comb is None else pick(CO.combine_simple_collision(comb, piece), 'GeometryScriptSimpleCollision')
                pieces += 1
            if comb is None: bad.append((name, 'no pieces')); continue
            CO.set_simple_collision_of_static_mesh(comb, m, sopt)
            done += 1; hist[pieces] = hist.get(pieces, 0) + 1
            if done <= 4:
                hm = unreal.DynamicMesh()
                unreal.GeometryScript_Primitives.append_simple_collision_shapes(hm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), comb, unreal.GeometryScriptSimpleCollisionTriangulationOptions())
                HV = verts_of(hm)
                def corners(P):
                    c = {}
                    for v in P: c.setdefault(round(v.z), set()).add((round(v.x), round(v.y)))
                    return {int(z - seg[0][0]): len(s_) for z, s_ in sorted(c.items())}
                log("   %s corners per height  mesh=%s  collision=%s" % (name, corners(V), corners(HV)))
                log("%s: %d rings -> %d pieces, slices at heights %s" % (name, len(prof), pieces, [round(z - seg[0][0]) for z, _ in seg]))
        except Exception as e:
            bad.append((name, str(e)[:160]))
        if i % 10 == 9: unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    log("\ntowers rebuilt: %d of %d; pieces per tower: %s; problems: %d" % (done, len(meshes), dict(sorted(hist.items())), len(bad)))
    for b in bad: log("  %s" % (b,))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
