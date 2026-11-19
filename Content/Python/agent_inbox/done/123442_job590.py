import unreal, math
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump590.txt", "w", encoding="utf-8").write("\n".join(out))
def pick(r, tn):
    items = r if isinstance(r, tuple) else (r,)
    for x in items:
        if type(x).__name__ == tn: return x
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent); m = c.static_mesh if c else None
        if a.get_class().get_name() == 'StaticMeshActor' and m and 'tower' in m.get_name().lower(): meshes[m.get_name()] = m
    flagged = []
    for n, m in sorted(meshes.items()):
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        vl = pick(unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True), 'GeometryScriptVectorList')
        a_ = unreal.GeometryScript_List.convert_vector_list_to_array(vl); V = list(a_[0] if isinstance(a_, tuple) else a_)
        zmin = min(v.z for v in V); zmax = max(v.z for v in V); H = zmax - zmin
        xs = [v.x for v in V]; ys = [v.y for v in V]; cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2
        rings = {}
        for v in V:
            k = round(v.z / 5.0) * 5
            rings[k] = max(rings.get(k, 0), math.hypot(v.x - cx, v.y - cy))
        low = {z: r for z, r in rings.items() if z <= zmin + 0.6 * H}
        rmax = max(low.values())
        r80 = min(r for r in low.values() if r >= 0.8 * rmax)
        r50 = min(r for r in low.values() if r >= 0.5 * rmax)
        # profile: radius at 10 heights (max ring radius within each 10% band)
        prof = []
        for i in range(10):
            band = [r for z, r in rings.items() if zmin + i*H/10 <= z < zmin + (i+1)*H/10]
            prof.append(round(max(band)) if band else None)
        if r50 < 0.92 * r80:
            flagged.append((n, round(r80), round(r50), prof))
    log("towers where a narrower body section exists below 60%% height than the radius used: %d" % len(flagged))
    for f in flagged: log("  %s used r=%s narrower=%s profile(bottom->top)=%s" % f)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
