import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump685.txt"
w = unreal.EditorLevelLibrary.get_editor_world()
base = "/Game/Levels/PersistentLevel_WP.PersistentLevel_WP:PersistentLevel.WorldSettings.WorldPartition_0.WorldPartitionRuntimeHashSet_0"
unreal.log("JOB685 BEGIN")
for o in [base, base + ".RuntimePartitionLHGrid_0", base + ".RuntimePartitionLHGrid_1", base + ".RuntimePartitionLHGrid_2",
          base + ".RuntimePartitionPersistent_1",
          "/Game/Levels/PersistentLevel_HLODLayer_Merged.PersistentLevel_HLODLayer_Merged:HLODBuilderMeshMergeSettings_1",
          "/Game/Levels/PersistentLevel_HLODLayer_Instanced.PersistentLevel_HLODLayer_Instanced:HLODBuilderMeshMergeSettings_0"]:
    unreal.SystemLibrary.execute_console_command(w, "obj dump " + o)
unreal.log("JOB685 END")
open(OUT, "w").write("ran")
