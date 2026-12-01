import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump864.txt"
L = []
try:
    world = unreal.EditorLevelLibrary.get_editor_world()
    L.append("world %s" % world.get_path_name())
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for n in ("DL_Sewers", "DL_Sky", "DL_Mountain", "DL_Walls", "DL_Sea", "DL_Streets"):
        p = "/Game/Houses/DataLayers/%s" % n
        a = unreal.load_asset(p)
        line = "%s asset type=%s" % (n, a.get_editor_property("data_layer_type") if a else None)
        inst = dles.get_data_layer_instance(a) if a else None
        if inst:
            for prop in ("initial_runtime_state", "is_runtime", "b_is_initially_visible", "data_layer_asset"):
                try:
                    v = inst.get_editor_property(prop)
                    line += " %s=%s" % (prop, v.get_path_name() if hasattr(v, "get_path_name") else v)
                except Exception:
                    pass
            for fn in ("is_runtime", "get_type", "is_client_only", "is_initially_visible", "get_parent"):
                try:
                    v = getattr(inst, fn)()
                    line += " %s()=%s" % (fn, v.get_name() if hasattr(v, "get_name") else v)
                except Exception:
                    pass
            line += " outer=%s" % inst.get_outer().get_path_name()
        else:
            line += " NO INSTANCE"
        L.append(line)
    # world partition settings
    ws = world.get_world_settings()
    try:
        wp = ws.get_editor_property("world_partition")
        L.append("world partition %s streaming=%s" % (wp, wp.get_editor_property("enable_streaming") if wp else None))
    except Exception as e:
        L.append("wp err %s" % e)
    # all data layer instances that exist
    try:
        insts = dles.get_all_data_layers()
        L.append("all instances: %s" % [(i.get_name(), (i.get_editor_property("data_layer_asset").get_path_name() if i.get_editor_property("data_layer_asset") else None)) for i in insts][:60])
    except Exception as e:
        L.append("all err %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
