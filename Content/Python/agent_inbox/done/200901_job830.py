import unreal, math
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump830.txt"
L = []
try:
    import walls_spline as ws
    sel = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors() if ws._is_wall(a)]
    a = sel[0]
    L.append("selected %s" % a.get_actor_label())
    world = unreal.EditorLevelLibrary.get_editor_world()
    xf = a.get_actor_transform()
    doors = ws._STATE["doors"][a.get_path_name()]
    # live door order (TowerDoors_N) -> frames index
    count = {}
    for dd in doors:
        count[dd[5]] = count.get(dd[5], 0) + 1
    L.append("doors %d" % len(doors))
    for idx, (path, txf, yaw, pt, d, tower, slope) in enumerate(doors):
        if idx not in (8, 9, 10):
            continue
        walk = ws._walk_height()
        side_l = (-d[1], d[0])
        res = []
        for dist in (150.0, 400.0, 800.0):
            hits = []
            for k in range(-70, 71):
                o = k * 5.0
                lp = unreal.Vector(pt[0] + d[0] * dist + side_l[0] * o, pt[1] + d[1] * dist + side_l[1] * o, pt[2] + walk + slope * dist)
                wp = unreal.MathLibrary.transform_location(xf, lp)
                h = unreal.SystemLibrary.line_trace_single(world, wp + unreal.Vector(0, 0, 400), wp - unreal.Vector(0, 0, 400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                if h is None:
                    continue
                z = h.to_tuple()[4].z
                if abs(z - wp.z) < 40.0:
                    hits.append(o)
            res.append((dist, (hits[0], hits[-1], (hits[0] + hits[-1]) * 0.5) if hits else None))
        L.append("frame %d tower %d path %s yaw %.1f dir %s slope %.3f: walk band (dist: lo, hi, mid) %s" % (idx, tower, path.split("/")[-1], yaw, (round(d[0], 3), round(d[1], 3)), slope, res))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
