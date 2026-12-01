import unreal, json
import twbt2 as T
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump865.txt"
L = []
try:
    B._BlueprintCache._graph_node_types.clear()
    g = T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "SetSewerLayer")
    for f in ("DataLayer", "WorldPartitionSubsystem"):
        L.append("%s: %s" % (f, T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []})))
    for t in ("WorldPartition|GetDataLayerManager",):
        r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t})
        L.append("pins %s in=%s out=%s" % (t, [(p["name"], p["type_id"]) for p in r["input_pins"]], [(p["name"], p["type_id"]) for p in r["output_pins"]]))
        T.call(T.BT, "delete_node", {"node": r["node"]})
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
