import unreal, math
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump825.txt"
DIR = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox"
L = []
try:
    import walls_spline as ws
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.EditorLevelLibrary.get_editor_world()
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("TMP_DoorShot"):
            eas.destroy_actor(a)
    walls = {a.get_actor_label(): a for a in eas.get_all_level_actors() if ws._is_wall(a)}
    import builtins
    builtins._DOOR_RTS = []
    for label, idx in (("BP_WallSpline9", 0), ("BP_WallSpline", 0), ("BP_WallSpline16", 1)):
        a = walls[label]
        xf = a.get_actor_transform()
        path, txf, yaw, pt, d, tower, slope = ws._STATE["doors"][a.get_path_name()][idx]
        walk = ws._walk_height()
        tgt = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0], pt[1], pt[2] + walk + 170.0))
        cam_l = unreal.MathLibrary.transform_location(xf, unreal.Vector(pt[0] + d[0] * 1400.0, pt[1] + d[1] * 1400.0, pt[2] + walk + slope * 1400.0 + 260.0))
        rot = unreal.MathLibrary.find_look_at_rotation(cam_l, tgt)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam_l, rot)
        cap.set_actor_label("TMP_DoorShotCap")
        cc = cap.capture_component2d
        cc.set_editor_property("fov_angle", 50.0)
        rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        cc.set_editor_property("texture_target", rt)
        cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR)
        cc.set_editor_property("capture_every_frame", True)
        cc.capture_scene()
        builtins._DOOR_RTS.append((label, rt, cap))
        L.append("capture %s" % label)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
