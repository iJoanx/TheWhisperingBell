import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump717.txt"
L = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    by = {a.get_actor_label(): a for a in acts}
    for lab in ("Actor2", "Actor3", "Actor4", "WeatherManager", "Cloud", "BP_DayNightCycle"):
        a = by.get(lab)
        if not a:
            L.append("%s not loaded" % lab); continue
        att = a.get_attached_actors() if hasattr(a, "get_attached_actors") else []
        comps = a.get_components_by_class(unreal.ActorComponent)
        L.append("%s class=%s tags=%s attached=%d comps=%s folder=%s" % (lab, a.get_class().get_path_name(), [str(t) for t in a.tags], len(att),
                 [c.get_class().get_name() for c in comps][:12], a.get_folder_path()))
        for x in att[:10]:
            L.append("    child %s (%s) tags=%s" % (x.get_actor_label(), x.get_class().get_name(), [str(t) for t in x.tags]))
        for c in comps:
            if isinstance(c, (unreal.StaticMeshComponent,)):
                sm = c.static_mesh
                L.append("    mesh comp %s -> %s" % (c.get_name(), sm.get_path_name() if sm else None))
            try:
                if c.get_class().get_name() in ("LevelInstanceComponent", "ChildActorComponent"):
                    L.append("    %s %s" % (c.get_class().get_name(), c.get_editor_property("child_actor_class") if c.get_class().get_name() == "ChildActorComponent" else ""))
            except Exception:
                pass
    L.append("BlueprintEditorLibrary: " + ", ".join(x for x in dir(unreal.BlueprintEditorLibrary) if not x.startswith("_")))
    for nm in dir(unreal):
        if ("K2" in nm or "GraphNode" in nm or "EdGraph" in nm) and ("Library" in nm or "Subsystem" in nm or "Factory" in nm):
            L.append("api: " + nm)
    L.append("DataLayerAsset editable props: data_layer_type writable? ")
    a = unreal.load_asset("/Game/Levels/DataLayers/EDL_Walls")
    try:
        L.append("  type=%s" % a.get_editor_property("data_layer_type"))
    except Exception as e:
        L.append("  %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
