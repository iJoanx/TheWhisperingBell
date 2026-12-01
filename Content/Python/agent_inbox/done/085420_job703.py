import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump703.txt"
L = []
try:
    lib = unreal.WorldPartitionBlueprintLibrary
    descs = [d for d in lib.get_actor_descs() if "WorldPartitionHLOD" in str(d.get_editor_property("native_class"))]
    L.append("HLOD descs %d" % len(descs))
    d = descs[0]
    for p in ("guid", "name", "label", "native_class", "actor_package", "actor_path", "is_spatially_loaded", "runtime_grid",
              "data_layers", "bounds"):
        try: L.append("  %s = %s" % (p, d.get_editor_property(p)))
        except Exception as e: L.append("  %s ? %s" % (p, e))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    loaded = [a for a in sub.get_all_level_actors() if "HLOD" in a.get_class().get_name()]
    L.append("HLOD-ish actors currently in the level list: %d %s" % (len(loaded), sorted({a.get_class().get_name() for a in loaded})))
    # try loading one actor straight from its package
    try:
        path = str(d.get_editor_property("actor_path"))
        pkg = str(d.get_editor_property("actor_package"))
        L.append("try load_object %s" % path)
        a = unreal.load_object(None, path)
        L.append("  -> %s" % a)
        if a is None:
            unreal.load_package(pkg)
            a = unreal.find_object(None, path)
            L.append("  load_package + find_object -> %s" % a)
        if a:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
            L.append("  components %d" % len(comps))
            for c in comps[:3]:
                sm = c.get_editor_property("static_mesh")
                L.append("   %s mesh=%s" % (c.get_class().get_name(), sm.get_path_name() if sm else None))
                if sm:
                    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                    L.append("     fullprec=%s" % ses.get_lod_build_settings(sm, 0).get_editor_property("use_full_precision_u_vs"))
    except Exception as e:
        import traceback; L.append("  load failed: " + traceback.format_exc())
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
