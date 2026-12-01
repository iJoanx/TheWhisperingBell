import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump684.txt"
w = unreal.EditorLevelLibrary.get_editor_world()
unreal.log("JOB684 BEGIN")
for c in ["obj list class=WorldPartitionRuntimeSpatialHash", "obj list class=WorldPartitionRuntimeHashSet",
          "obj list class=RuntimePartitionLHGrid", "obj list class=RuntimePartition"]:
    unreal.SystemLibrary.execute_console_command(w, c)
wp = "/Game/Levels/PersistentLevel_WP.PersistentLevel_WP:PersistentLevel.WorldSettings.WorldPartition_0"
unreal.SystemLibrary.execute_console_command(w, "obj dump " + wp)
unreal.log("JOB684 END")
open(OUT, "w").write("ran")
