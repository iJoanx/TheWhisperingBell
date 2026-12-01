import unreal, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump874.txt"
L = []
try:
    for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"):
        r = T.ref(bp + "." + bp.split("/")[-1])
        gl = [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]
        L.append("==== %s graphs %s vars %s" % (bp.split("/")[-1], gl, T.call(T.BT, "list_variables", {"blueprint": r})))
        for gn in gl:
            if gn == "UserConstructionScript":
                continue
            L.append("--- %s\n%s" % (gn, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, gn)})))
    g = T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "EventGraph")
    for f in ("DataLayerSubsystem", "RuntimeState"):
        L.append("%s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t and "Enum" not in t]))
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for n in ("DL_Sewers", "DL_Sky", "DL_Mountain", "DL_Sea", "DL_Walls"):
        inst = dles.get_data_layer_instance(unreal.load_asset("/Game/Houses/DataLayers/" + n))
        L.append("%s initial %s" % (n, inst.get_editor_property("initial_runtime_state")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
