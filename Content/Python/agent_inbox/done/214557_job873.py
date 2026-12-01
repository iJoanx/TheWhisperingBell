import unreal, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump873.txt"
L = []
try:
    g = T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "SetSewerLayer")
    for f in ("DataLayerSubsystem", "DataLayerManager|", "RuntimeState"):
        L.append("%s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t]))
    for t in ("WorldSubsystems|GetDataLayerSubsystem", "DataLayers|SetDataLayerInstanceRuntimeState", "DataLayers|GetDataLayerInstanceFromAsset"):
        try:
            r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t})
            L.append("pins %s in=%s out=%s" % (t, [(p["name"], p["type_id"]) for p in r["input_pins"]], [(p["name"], p["type_id"]) for p in r["output_pins"]]))
            T.call(T.BT, "delete_node", {"node": r["node"]})
        except Exception as e:
            L.append("pins %s err %s" % (t, str(e)[:200]))
    # does the editor world have a manager, and what does the PIE world look like if running
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if hasattr(unreal.EditorLevelLibrary, "get_pie_worlds") else []:
        L.append("PIE world %s" % w.get_path_name())
    try:
        mgr = unreal.DataLayerManager.get_data_layer_manager(unreal.EditorLevelLibrary.get_editor_world())
        L.append("editor manager %s" % mgr)
    except Exception as e:
        L.append("editor manager err %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
