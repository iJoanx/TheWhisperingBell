import unreal, math, builtins
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump831.txt"
L = []
try:
    import walls_spline as ws
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.EditorLevelLibrary.get_editor_world()
    a = [x for x in eas.get_all_level_actors() if x.get_actor_label() == "BP_WallSpline9"][0]
    xf = a.get_actor_transform()
    doors = ws._STATE["doors"][a.get_path_name()]
    count = {}
    for dd in doors:
        count[dd[5]] = count.get(dd[5], 0) + 1
    live = [k for k, dd in enumerate(doors) if count[dd[5]] > 1]
    L.append("live frames: %s" % live)
    centers = a.get_editor_property("DoorCenters")
    builtins._DOOR_RTS = []
    for n in (8, 9):
        k = live[n]
        path, txf, yaw, pt, d, tower, slope = doors[k]
        c = centers[n]
        cam_l = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0] + d[0] * 1500.0, pt[1] + d[1] * 1500.0, pt[2] + ws._walk_height() + slope * 1500.0 + 300.0))
        rot = unreal.MathLibrary.find_look_at_rotation(cam_l, c)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam_l, rot)
        cap.set_actor_label("TMP_DoorShotCap")
        cc = cap.capture_component2d
        cc.set_editor_property("fov_angle", 55.0)
        rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        cc.set_editor_property("texture_target", rt)
        cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR)
        cc.set_editor_property("capture_every_frame", True)
        builtins._DOOR_RTS.append(("door%d" % n, rt, cap))
        L.append("TowerDoors_%d = frame %d, tower %d, centre %s, wall dir %s" % (n, k, tower, c, d))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
