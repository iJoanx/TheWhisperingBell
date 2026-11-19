import unreal, os, re, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump589.txt", "w", encoding="utf-8").write("\n".join(out))
GS = unreal
def pick(r, typename):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == typename: return x
    raise RuntimeError("no %s in %s" % (typename, [type(x).__name__ for x in items]))
def first(r):
    return pick(r, 'GeometryScriptSimpleCollision')
def verts_of(dm):
    r = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True)
    vl = pick(r, 'GeometryScriptVectorList'); a = unreal.GeometryScript_List.convert_vector_list_to_array(vl); return list(a[0] if isinstance(a, tuple) else a)
# ---------------- part 3: tower collision
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        if a.get_class().get_name() != 'StaticMeshActor': continue
        c = a.static_mesh_component; m = c.static_mesh if c else None
        if m and 'tower' in m.get_name().lower(): meshes[m.get_path_name()] = m
    AU = unreal.GeometryScript_AssetUtils; CO = unreal.GeometryScript_Collision; PR = unreal.GeometryScript_Primitives
    copt = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    popt = unreal.GeometryScriptPrimitiveOptions()
    gopt = unreal.GeometryScriptCollisionFromMeshOptions()
    try: gopt.set_editor_property('method', unreal.GeometryScriptCollisionGenerationMethod.CONVEX_HULLS)
    except Exception as e: log("method err %s" % e)
    try: gopt.set_editor_property('max_convex_hulls_per_mesh', 1)
    except Exception as e: log("maxhull err %s" % e)
    sopt = unreal.GeometryScriptSetSimpleCollisionOptions()
    done = 0; skipped = []; bad = []
    for p, m in sorted(meshes.items()):
        name = m.get_name()
        try:
            dm = unreal.DynamicMesh()
            AU.copy_mesh_from_static_mesh(m, dm, copt, lod)
            V = verts_of(dm)
            if not V: bad.append((name, 'no verts')); continue
            zmin = min(v.z for v in V); zmax = max(v.z for v in V)
            xs = [v.x for v in V]; ys = [v.y for v in V]
            cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
            coll = first(CO.get_simple_collision_from_static_mesh(m))
            hm = unreal.DynamicMesh()
            PR.append_simple_collision_shapes(hm, popt, unreal.Transform(), coll, unreal.GeometryScriptSimpleCollisionTriangulationOptions())
            HV = verts_of(hm)
            if not HV: bad.append((name, 'no simple collision')); continue
            hz = min(v.z for v in HV)
            gap = hz - zmin
            rings = {}
            for v in V:
                k = round(v.z / 5.0) * 5
                rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
            rmax = max(rings.values())
            big = {z: r for z, r in rings.items() if r >= 0.8 * rmax}
            z_top = max(big)
            r = min(big.values())
            # hull radius near the bottom of the tower (from hull vertices in the lowest 15% of height)
            hlow = [math.hypot(v.x - cx, v.y - cy) for v in HV if v.z < zmin + 0.15 * (zmax - zmin)]
            r_hull_low = max(hlow) if hlow else 0
            ext = max(m.get_bounds().box_extent.x, m.get_bounds().box_extent.y)
            if not (0.3 * ext <= r <= 1.05 * ext):
                bad.append((name, 'radius out of range r=%.0f ext=%.0f' % (r, ext))); continue
            if r_hull_low >= 0.97 * r:
                skipped.append((name, 'hull ok r_hull_low=%.0f r=%.0f' % (r_hull_low, r))); continue
            h = z_top - zmin
            cyl = unreal.DynamicMesh()
            PR.append_cylinder(cyl, popt, unreal.Transform(location=unreal.Vector(cx, cy, zmin)), r, h, 24, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
            newc = first(CO.generate_collision_from_mesh(cyl, gopt))
            comb = first(CO.combine_simple_collision(coll, newc))
            m.modify()
            CO.set_simple_collision_of_static_mesh(comb, m, sopt)
            done += 1
            if done <= 8: log("%s: height=%.0f hull radius near bottom=%.0f -> cylinder r=%.0f up to %.0f, shapes now=%s" % (name, zmax - zmin, r_hull_low, r, h, CO.get_simple_collision_shape_count(comb)))
        except Exception as e:
            bad.append((name, str(e)[:200]))
    log("\ntowers: %d meshes, extended %d, hull already wide enough %d, problems %d (not saved)" % (len(meshes), done, len(skipped), len(bad)))
    for b in bad[:20]: log("  problem %s" % (b,))
    log("  already fine: %s" % skipped[:20])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
try:
    hm_ = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_5905')
    ref = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_2614') or None
    sms_ = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    log("house 5905 uv channels: %s ; reference house: %s" % (sms_.get_num_uv_channels(hm_, 0), sms_.get_num_uv_channels(ref, 0) if ref else 'n/a'))
except Exception as e: log("uv check err %s" % e)
