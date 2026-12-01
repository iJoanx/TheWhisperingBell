import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump902.txt"
L = []
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    # data layer instances and states
    for nm in ("DL_Streets", "DL_Sewers", "DL_Sky", "DL_Mountain", "DL_Sea", "DL_Walls"):
        for p in ("/Game/Houses/DataLayers/%s" % nm, "/Game/Levels/DataLayers/%s" % nm):
            a = unreal.load_asset(p)
            if not a: continue
            inst = dles.get_data_layer_instance(a)
            if inst:
                L.append("%s (%s): type %s initial %s  loaded-in-editor %s" % (nm, p, a.get_editor_property("data_layer_type") if hasattr(a, "get_editor_property") else "?", inst.get_editor_property("initial_runtime_state"), inst.is_loaded_in_editor() if hasattr(inst, "is_loaded_in_editor") else "?"))
    # street component material overrides
    st = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor) if "street" in a.get_actor_label().lower()]
    if st:
        c = st[0].static_mesh_component
        L.append("street component materials: %s" % [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())])
        so, sext = st[0].get_actor_bounds(False)
        L.append("street[0] at %s" % so)
    # HLODs grouped by suffix + data layers
    groups = {}
    near = []
    for h in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD):
        lab = h.get_actor_label()
        suf = lab.rsplit("_", 1)[-1] if "_d" in lab.rsplit("/", 1)[-1] else "(none)"
        if not suf.startswith("d"): suf = "(none)"
        layer = lab.split("/")[0]
        dls = "?"
        for fn in ("get_data_layer_instances",):
            try: dls = [d.get_data_layer_short_name() for d in getattr(h, fn)()]
            except Exception: pass
        if dls == "?":
            try: dls = [str(x) for x in h.get_editor_property("data_layer_assets")]
            except Exception: pass
        k = (layer, suf, str(dls))
        groups[k] = groups.get(k, 0) + 1
        if st:
            o, e = h.get_actor_bounds(False)
            if abs(o.x - so.x) < e.x + 1 and abs(o.y - so.y) < e.y + 1:
                mats = set()
                for c in h.get_components_by_class(unreal.StaticMeshComponent):
                    for i in range(c.get_num_materials()):
                        m = c.get_material(i); mats.add(m.get_name() if m else None)
                near.append("%s  mats %s" % (lab, sorted(mats, key=str)[:6]))
    for k, v in sorted(groups.items()):
        L.append("HLOD layer %s suffix %s dataLayers %s : %d" % (k + (v,)))
    L.append("HLODs over street[0]:")
    L += ["  " + x for x in near]
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
