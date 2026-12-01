import unreal, builtins
DIR = r"C:\\Users\\Admin\\Documents\\Unreal Projects\\TheWhisperingBell\\Content\\Python\\agent_inbox"
world = unreal.EditorLevelLibrary.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = []
for label, rt, cap in getattr(builtins, "_DOOR_RTS", []):
    cap.capture_component2d.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, DIR, "doorshot2_%s.png" % label)
    eas.destroy_actor(cap)
    out.append(label)
open(DIR + "\\dump819.txt", "w").write(str(out))
