import unreal, os, re, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump581.txt", "w", encoding="utf-8").write("\n".join(out))
GS = unreal
def first(r):
    return r[0] if isinstance(r, tuple) else r
def verts_of(dm):
    r = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True)
    vl = first(r)
    try: return list(vl.get_editor_property('list'))
    except Exception: return list(vl)
# ---------------- part 1: settings header
try:
    p = os.path.join(os.path.abspath(unreal.Paths.engine_source_dir()), r'Editor\WorldPartitionEditor\Public\WorldPartition\WorldPartitionEditorSettings.h')
    L = open(p, encoding='utf-8', errors='ignore').read().splitlines()
    for i, l in enumerate(L):
        if 'UCLASS' in l or 'UPROPERTY' in l or 'bShowHLOD' in l or 'class ' in l: log("  %d: %s" % (i+1, l.strip()[:200]))
except Exception:
    import traceback; log(traceback.format_exc()[-800:])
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
            PR.append_simple_collision_shapes(hm, popt, unreal.Transform(), coll)
            HV = verts_of(hm)
            if not HV: bad.append((name, 'no simple collision')); continue
            hz = min(v.z for v in HV)
            gap = hz - zmin
            if gap < 50:
                skipped.append((name, round(gap))); continue
            # hull radius near its bottom
            hb = [math.hypot(v.x - cx, v.y - cy) for v in HV if v.z < hz + 0.1 * (max(w.z for w in HV) - hz)]
            r_hull = max(hb) if hb else 0
            # body rings below the hull: max radius per z-ring, keep rings that are real outer wall
            rings = {}
            for v in V:
                if v.z <= hz + 1:
                    k = round(v.z)
                    rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
            rmax = max(rings.values()) if rings else r_hull
            wall = [r for r in rings.values() if r >= 0.8 * rmax]
            r_body = min(wall) if wall else r_hull
            r = min(r_hull, r_body) if r_hull > 0 else r_body
            ext = max(m.get_bounds().box_extent.x, m.get_bounds().box_extent.y)
            if not (0.3 * ext <= r <= 1.05 * ext):
                bad.append((name, 'radius out of range r=%.0f ext=%.0f hull=%.0f body=%.0f' % (r, ext, r_hull, r_body))); continue
            cyl = unreal.DynamicMesh()
            h = gap + 0.25 * (zmax - hz) if zmax > hz else gap + 50
            PR.append_cylinder(cyl, popt, unreal.Transform(location=unreal.Vector(cx, cy, zmin)), r, h, 24, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
            newc = first(CO.generate_collision_from_mesh(cyl, gopt))
            comb = first(CO.combine_simple_collision(coll, newc))
            m.modify()
            CO.set_simple_collision_of_static_mesh(comb, m, sopt)
            done += 1
            if done <= 5: log("%s: zmin=%.0f hullBottom=%.0f gap=%.0f r_hull=%.0f r_body=%.0f -> r=%.0f shapes now=%s" % (name, zmin, hz, gap, r_hull, r_body, r, CO.get_simple_collision_shape_count(comb)))
        except Exception as e:
            bad.append((name, str(e)[:200]))
    log("\ntowers: %d meshes, extended %d, already reach bottom %d, problems %d (not saved)" % (len(meshes), done, len(skipped), len(bad)))
    for b in bad[:20]: log("  problem %s" % (b,))
    log("  already fine: %s" % skipped[:20])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
