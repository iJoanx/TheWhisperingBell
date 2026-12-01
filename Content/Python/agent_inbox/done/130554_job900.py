import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump900.txt"
L = []
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    keys = ("floor", "ground", "street", "plaza", "road", "pave", "cobble", "terrain", "landscape")
    groups = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        lab = a.get_actor_label()
        meshes = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh: meshes.append(c.static_mesh.get_name())
        txt = (lab + " " + " ".join(meshes[:3]) + " " + a.get_class().get_name()).lower()
        if not any(k in txt for k in keys): continue
        try: inc = a.get_editor_property("enable_auto_lod_generation")
        except Exception: inc = "?"
        try:
            hl = a.get_editor_property("hlod_layer"); hl = hl.get_name() if hl else None
        except Exception: hl = "?"
        try: sl = a.get_editor_property("is_spatially_loaded")
        except Exception: sl = "?"
        try: dls = [d.get_name() for d in a.get_data_layer_assets()]
        except Exception: dls = "?"
        k = (a.get_class().get_name(), str(inc), str(hl), str(sl), str(dls))
        g = groups.setdefault(k, [])
        g.append(lab + (" [" + meshes[0] + "]" if meshes else ""))
    for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        L.append("class=%s includeInHLOD=%s hlodLayer=%s spatiallyLoaded=%s dataLayers=%s  count=%d  e.g. %s" % (k + (len(v), v[:4])))
    # also: which HLOD layers exist and are used by the world default
    try:
        ws = world.get_world_settings()
        wp = ws.get_editor_property("world_partition")
        L.append("default HLOD layer: %s" % wp.get_editor_property("default_hlod_layer"))
    except Exception as e:
        L.append("default hlod layer err %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
