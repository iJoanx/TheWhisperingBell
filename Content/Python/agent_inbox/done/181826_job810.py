import unreal, importlib, sys, math, time
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump810.txt"
L = []
try:
    import walls_spline
    walls_spline.stop()
    ws = importlib.reload(walls_spline)
    L.append("auto align: %s" % ws.DOOR_AUTO_ALIGN)
    t0 = time.time()
    ws.rebuild_all()
    L.append("rebuilt in %.1fs" % (time.time() - t0))
    ws.start()
    # report: per wall door count and how far each door was turned
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not ws._is_wall(a):
            continue
        boxes = a.get_editor_property("DoorBoxes") or []
        cs = a.get_editor_property("DoorCenters") or []
        tg = a.get_editor_property("DoorTargets") or []
        L.append("%s doors=%d centers=%d targets=%d" % (a.get_actor_label(), len(boxes), len(cs), len(tg)))
    yaws = []
    for key, doors in ws._STATE.get("doors", {}).items():
        walk = ws._walk_height()
        for path, xf, yaw_deg, pt, d, tower, slope in doors:
            yaw = math.radians(yaw_deg); cy, sy = math.cos(yaw), math.sin(yaw)
            loc = xf.translation
            dl = (d[0] * cy + d[1] * sy, -d[0] * sy + d[1] * cy)
            rx, ry = pt[0] - loc.x, pt[1] - loc.y
            c0 = (rx * cy + ry * sy, -rx * sy + ry * cy)
            yaws.append(round(ws._auto_yaw(path, dl, c0, pt[2] - loc.z + walk), 1))
    nz = [y for y in yaws if y]
    L.append("doors turned: %d of %d; angles: %s" % (len(nz), len(yaws), sorted(nz)[:60]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
    try:
        walls_spline.start()
    except Exception:
        pass
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
