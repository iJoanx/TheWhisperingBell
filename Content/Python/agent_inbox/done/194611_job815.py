import unreal, math, importlib
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump815.txt"
L = []
try:
    import walls_spline as ws
    world = unreal.EditorLevelLibrary.get_editor_world()
    offs = []
    count = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not ws._is_wall(a):
            continue
        xf = a.get_actor_transform()
        doors = ws._STATE.get("doors", {}).get(a.get_path_name(), [])
        for path, txf, yaw, pt, d, tower, slope in doors[:6]:
            # 250 cm out from the door along the wall, sweep across it
            base = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0] + d[0] * 450.0, pt[1] + d[1] * 450.0, pt[2]))
            side = unreal.MathLibrary.transform_direction(xf, unreal.Vector(-d[1], d[0], 0.0))
            walk_z = base.z + ws._walk_height() + slope * 450.0
            ys = []
            prof = []
            for k in range(-60, 61):
                o = k * 5.0
                s = base + side * o + unreal.Vector(0, 0, 3000.0)
                e = base + side * o - unreal.Vector(0, 0, 500.0)
                hit = unreal.SystemLibrary.line_trace_single(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                if hit is None:
                    continue
                hr = hit.to_tuple() if hasattr(hit, "to_tuple") else None
                z = hr[4].z if hr else None
                if z is None:
                    continue
                prof.append((o, round(z - walk_z)))
                if abs(z - walk_z) < 60.0:
                    ys.append(o)
            if ys:
                offs.append((ys[0] + ys[-1]) * 0.5)
                if count < 4:
                    L.append("%s door: walk band %.0f..%.0f (mid %.0f); profile %s" % (a.get_actor_label(), ys[0], ys[-1], (ys[0] + ys[-1]) * 0.5, prof[::6]))
                count += 1
    L.append("doors measured %d; mid offsets: %s" % (len(offs), sorted(round(x) for x in offs)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
