import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump591.txt", "w", encoding="utf-8").write("\n".join(out))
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
# ---------------- chimney
try:
    m = unreal.load_asset('/Game/Houses/Meshes/SM_Houses_5905')
    b = m.get_bounds()
    if b.box_extent.x > 750:
        dm.reset()
        AU.copy_mesh_from_static_mesh(m, dm, copt, lod)
        sel = pick(SEL.select_mesh_elements_in_box(dm, unreal.Box(unreal.Vector(-1130, 23246, 559), unreal.Vector(-1016, 23362, 1009)), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3), 'GeometryScriptMeshSelection')
        info = SEL.get_mesh_selection_info(sel); n = [x for x in info if isinstance(x, int)][-1]
        if n == 12:
            ED.delete_selected_triangles_from_mesh(dm, sel)
            o = unreal.GeometryScriptCopyMeshToAssetOptions()
            for k, v in (('enable_recompute_normals', False), ('enable_recompute_tangents', False), ('enable_remove_degenerates', False), ('replace_materials', False), ('emit_transaction', False)):
                o.set_editor_property(k, v)
            AU.copy_mesh_to_static_mesh(dm, m, o, unreal.GeometryScriptMeshWriteLOD())
            m.get_outermost().mark_package_dirty() if hasattr(m.get_outermost(), 'mark_package_dirty') else None
            log("chimney removed; extent x now %.0f" % m.get_bounds().box_extent.x)
        else: log("chimney: unexpected selection %s, skipped" % n)
    else: log("chimney already removed (extent x %.0f)" % b.box_extent.x)
except Exception:
    import traceback; log(traceback.format_exc()[-800:])
# ---------------- towers
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent); mm = c.static_mesh if c else None
        if a.get_class().get_name() == 'StaticMeshActor' and mm and mm.get_name().startswith('SM_Towers_'): meshes[mm.get_name()] = mm
    acts = None
    done = 0; bad = []
    for i, (name, m) in enumerate(sorted(meshes.items())):
        try:
            dm.reset(); AU.copy_mesh_from_static_mesh(m, dm, copt, lod)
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
            # roof hull: keep only triangles at/above the eave
            sel = pick(SEL.select_mesh_elements_in_box(dm, unreal.Box(unreal.Vector(cx-1e5, cy-1e5, zmin-100), unreal.Vector(cx+1e5, cy+1e5, z_eave-15)), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 1), 'GeometryScriptMeshSelection')
            ED.delete_selected_triangles_from_mesh(dm, sel)
            roof = pick(CO.generate_collision_from_mesh(dm, gopt), 'GeometryScriptSimpleCollision')
            cyl.reset()
            PR.append_cylinder(cyl, popt, unreal.Transform(location=unreal.Vector(cx, cy, zmin)), r, z_eave - zmin, 24, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
            walls = pick(CO.generate_collision_from_mesh(cyl, gopt), 'GeometryScriptSimpleCollision')
            comb = pick(CO.combine_simple_collision(walls, roof), 'GeometryScriptSimpleCollision')
            CO.set_simple_collision_of_static_mesh(comb, m, sopt)
            done += 1
            if done <= 6: log("%s: wall r=%.0f from ground to eave at %.0f%% height, roof hull above; shapes=%s" % (name, r, 100*(z_eave-zmin)/H, CO.get_simple_collision_shape_count(comb)))
        except Exception as e:
            bad.append((name, str(e)[:160]))
        if i % 10 == 9: unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    log("\ntowers rebuilt: %d of %d; skipped/problems: %d" % (done, len(meshes), len(bad)))
    for b in bad: log("  %s" % (b,))
    try: log("dirty packages: %d" % len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
    except Exception as e: log("dirty check err %s" % e)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
