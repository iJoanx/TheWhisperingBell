import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump592.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
    raise RuntimeError("no %s in %s" % (tn, [type(x).__name__ for x in items]))
AU = unreal.GeometryScript_AssetUtils; CO = unreal.GeometryScript_Collision; PR = unreal.GeometryScript_Primitives
SEL = unreal.GeometryScript_MeshSelection; ED = unreal.GeometryScript_MeshEdits; Q = unreal.GeometryScript_MeshQueries
def verts_of(dm):
    vl = pick(Q.get_all_vertex_positions(dm, True), 'GeometryScriptVectorList')
    a = unreal.GeometryScript_List.convert_vector_list_to_array(vl)
    return list(a[0] if isinstance(a, tuple) else a)
copt = unreal.GeometryScriptCopyMeshFromAssetOptions(); lod = unreal.GeometryScriptMeshReadLOD()
popt = unreal.GeometryScriptPrimitiveOptions()
gopt = unreal.GeometryScriptCollisionFromMeshOptions()
gopt.set_editor_property('method', unreal.GeometryScriptCollisionGenerationMethod.CONVEX_HULLS)
gopt.set_editor_property('max_convex_hulls_per_mesh', 1)
sopt = unreal.GeometryScriptSetSimpleCollisionOptions()
dm = unreal.DynamicMesh(); cyl = unreal.DynamicMesh()
def fresh(x):
    try: x.reset(); return x
    except Exception: return unreal.DynamicMesh()
# ---------------- towers
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent); mm = c.static_mesh if c else None
        if a.get_class().get_name() == 'StaticMeshActor' and mm and mm.get_name().startswith('SM_Towers_'): meshes[mm.get_name()] = mm
    acts = None
    done = 0; bad = []; curved = 0
    for i, (name, m) in enumerate(sorted(meshes.items())):
        try:
            dm = fresh(dm); AU.copy_mesh_from_static_mesh(m, dm, copt, lod)
            V = verts_of(dm)
            zmin = min(v.z for v in V); zmax = max(v.z for v in V); H = zmax - zmin
            xs = [v.x for v in V]; ys = [v.y for v in V]; cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2
            rings = {}
            for v in V:
                k = round(v.z / 5.0) * 5
                rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
            V = None
            upper = {z: r for z, r in rings.items() if z >= zmin + 0.4 * H}
            z_eave = max(upper, key=lambda z: (upper[z], -z))      # widest ring in the upper part = roof overhang
            body = {z: r for z, r in rings.items() if z < z_eave - 10}
            rb = max(body.values())
            r = min(x for x in body.values() if x >= 0.8 * rb)
            ext = max(m.get_bounds().box_extent.x, m.get_bounds().box_extent.y)
            if not (0.3 * ext <= r <= 1.05 * ext) or z_eave - zmin < 0.3 * H:
                bad.append((name, 'odd shape r=%.0f ext=%.0f eave=%.0f%%' % (r, ext, 100*(z_eave-zmin)/H))); continue
            # roof profile (z, r) from the eave up, simplified (Douglas-Peucker, 4 cm)
            prof = sorted((z, r_) for z, r_ in rings.items() if z >= z_eave)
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
            prof = dp(prof, 4.0)
            roof = None
            for (za, ra), (zb, rb_) in zip(prof[:-1], prof[1:]):
                if zb - za < 1: continue
                fr = fresh(unreal.DynamicMesh())
                PR.append_cone(fr, popt, unreal.Transform(location=unreal.Vector(cx, cy, za)), max(ra, 0.5), max(rb_, 0.5), zb - za, 24, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
                piece = pick(CO.generate_collision_from_mesh(fr, gopt), 'GeometryScriptSimpleCollision')
                roof = piece if roof is None else pick(CO.combine_simple_collision(roof, piece), 'GeometryScriptSimpleCollision')
            cyl = fresh(cyl)
            PR.append_cylinder(cyl, popt, unreal.Transform(location=unreal.Vector(cx, cy, zmin)), r, z_eave - zmin, 24, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
            walls = pick(CO.generate_collision_from_mesh(cyl, gopt), 'GeometryScriptSimpleCollision')
            comb = pick(CO.combine_simple_collision(walls, roof), 'GeometryScriptSimpleCollision')
            CO.set_simple_collision_of_static_mesh(comb, m, sopt)
            done += 1
            curved += 1 if len(prof) > 2 else 0
            if done <= 6 or len(prof) > 2: log("%s: wall r=%.0f to %.0f%% height, roof slices=%d; shapes=%s" % (name, r, 100*(z_eave-zmin)/H, len(prof)-1, CO.get_simple_collision_shape_count(comb)))
        except Exception as e:
            bad.append((name, str(e)[:160]))
        if i % 10 == 9: unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    log("\ncurved roofs (more than 1 slice): %d" % curved)
    log("towers rebuilt: %d of %d; skipped/problems: %d" % (done, len(meshes), len(bad)))
    for b in bad: log("  %s" % (b,))
    try: log("dirty packages: %d" % len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
    except Exception as e: log("dirty check err %s" % e)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
