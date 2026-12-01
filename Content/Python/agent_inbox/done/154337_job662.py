import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.log("=== CLAUDE DF STATS BEGIN ===")
unreal.SystemLibrary.execute_console_command(world, "r.DistanceFields.LogAtlasStats 1")
open(D + "dump662.txt", "w").write("ran r.DistanceFields.LogAtlasStats 1")
