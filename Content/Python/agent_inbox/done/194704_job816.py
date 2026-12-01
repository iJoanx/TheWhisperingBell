import unreal, math
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump816.txt"
L = []
try:
    import walls_spline as ws
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    walls = {a.get_actor_label(): a for a in eas.get_all_level_actors() if ws._is_wall(a)}
    shots = []
    for label, idx in (("BP_WallSpline9", 0), ("BP_WallSpline", 0), ("BP_WallSpline16", 1)):
        a = walls[label]
        xf = a.get_actor_transform()
        doors = ws._STATE["doors"][a.get_path_name()]
        path, txf, yaw, pt, d, tower, slope = doors[idx]
        walk = ws._walk_height()
        tgt = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0], pt[1], pt[2] + walk + 170.0))
        cam_l = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0] + d[0] * 1400.0, pt[1] + d[1] * 1400.0, pt[2] + walk + slope * 1400.0 + 260.0))
        rot = unreal.MathLibrary.find_look_at_rotation(cam_l, tgt)
        cam = eas.spawn_actor_from_class(unreal.CameraActor, cam_l, rot)
        cam.set_actor_label("TMP_DoorShotCam")
        cam.camera_component.set_editor_property("field_of_view", 50.0)
        fn = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\doorshot_%s.png" % label
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, fn, cam)
        shots.append(fn)
    L.append("shots requested: %s" % shots)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
