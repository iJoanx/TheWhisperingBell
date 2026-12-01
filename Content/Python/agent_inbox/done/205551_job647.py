import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump647.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    AU = unreal.GeometryScript_AssetUtils; Q = unreal.GeometryScript_MeshQueries
    DEC = unreal.GeometryScript_MeshDecomposition
    CMP = unreal.GeometryScript_MeshComparison
    acts = EAS.get_all_level_actors()
    def mesh_of(a):
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        return c.get_editor_property('static_mesh') if c else None
    def dyn(sm):
        dm = unreal.DynamicMesh()
        AU.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        return dm
    statues = [a for a in acts if a.get_actor_label().startswith("WS_GodCatcher") and mesh_of(a)]
    sdm = [(a.get_actor_label(), dyn(mesh_of(a)), a.get_actor_transform()) for a in statues]
    for blk in ("SM_Houses_Block0629", "SM_Houses_Block1370", "SM_Houses_Block1482", "SM_Houses_Block1528"):
        a = next((x for x in acts if x.get_actor_label() == blk), None)
        if a is None: log(blk + " actor not found"); continue
        T = a.get_actor_transform()
        dm = dyn(mesh_of(a))
        parts = DEC.split_mesh_by_components(dm, unreal.DynamicMeshPool())
        parts = next(x for x in parts if isinstance(x, (list, tuple, unreal.Array))) if isinstance(parts, tuple) else parts
        log("== %s  parts=%d  actor_loc=%s scale=%s" % (blk, len(parts), T.translation, T.scale3d))
        for i, p in enumerate(parts):
            bb = Q.get_mesh_bounding_box(p)
            mn = T.transform_location(bb.min); mx = T.transform_location(bb.max)
            x0, x1 = sorted((mn.x, mx.x)); y0, y1 = sorted((mn.y, mx.y)); z0, z1 = sorted((mn.z, mx.z))
            nt = Q.get_num_triangle_i_ds(p)
            hit = []
            if blk.endswith("0629"):
                for nm, s, st in sdm:
                    r = CMP.is_intersecting_mesh(p, T, s, st)
                    r = r[0] if isinstance(r, tuple) else r
                    if r: hit.append(nm)
            # blender metres: x/100, -y/100
            log("  #%d tris=%d  blender x %.1f..%.1f  y %.1f..%.1f  z(UE m) %.1f..%.1f %s" % (i, nt, x0/100, x1/100, -y1/100, -y0/100, z0/100, z1/100, ("HITS " + ",".join(hit)) if hit else ""))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
