# Switches every loaded World Partition HLOD mesh to full-precision UVs and rebuilds it.
# Unreal's mesh merge hard-codes half-precision UVs, which breaks M_Houses_Master's UV codes (> 65504).
# Run after every HLOD build (Tools > Execute Python Script), then Save All.
import unreal

def run(log=print):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD)
    done, already, failed, seen = 0, 0, [], set()
    with unreal.ScopedSlowTask(len(actors), "HLOD full-precision UVs") as task:
        task.make_dialog(True)
        for a in actors:
            if task.should_cancel(): break
            task.enter_progress_frame(1)
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                m = c.static_mesh
                if not m or m.get_path_name() in seen: continue
                seen.add(m.get_path_name())
                try:
                    n = sms.get_lod_count(m)
                    if all(sms.get_lod_build_settings(m, i).get_editor_property('use_full_precision_u_vs') for i in range(n)):
                        already += 1; continue
                    m.modify()
                    for i in range(n):
                        bs = sms.get_lod_build_settings(m, i)
                        bs.set_editor_property('use_full_precision_u_vs', True)
                        sms.set_lod_build_settings(m, i, bs)   # triggers rebuild
                    done += 1
                except Exception as e:
                    failed.append("%s: %s" % (m.get_name(), e))
    log("HLOD actors: %d, meshes switched: %d, already full precision: %d, failed: %d" % (len(actors), done, already, len(failed)))
    for f in failed[:20]: log("  " + f)
    return done

if __name__ == "__main__":
    run()
