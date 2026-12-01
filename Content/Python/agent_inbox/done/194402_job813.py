import unreal, importlib, time
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump813.txt"
L = []
try:
    import walls_spline
    walls_spline.stop()
    ws = importlib.reload(walls_spline)
    L.append("walk height %.1f, walk centre y %.1f" % (ws._walk_height(), ws._walk_centre()))
    paths = set()
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if ws._is_wall(a):
            t = ws._path(ws._prop(a, "Tower", None))
            if t: paths.add(t)
            for o in (ws._prop(a, "TowerOverrides", []) or []):
                if ws._path(o): paths.add(ws._path(o))
    for p in sorted(paths):
        L.append("%s square=%s faces=%s" % (p.split("/")[-1], ws._is_square(p), ws._face_angles(p)))
    t0 = time.time()
    ws.rebuild_all()
    L.append("rebuilt in %.1fs" % (time.time() - t0))
    ws.start()
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
    try:
        walls_spline.start()
    except Exception:
        pass
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
