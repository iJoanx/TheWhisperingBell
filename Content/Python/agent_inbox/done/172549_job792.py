import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump792.txt"
L = []
try:
    g = T.graph("/Game/Menus/WB_MainMenu", "EventGraph")
    for f in ("|Sin", "WorldPartitionSubsystem", "StreamingCompleted", "Truncate", "Floor"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:12]))
    for t in ("Streaming|IsAllStreamingCompleted", "Streaming|IsStreamingCompleted", "Progress|SetPercent"):
        try:
            r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t})
            L.append("pins %s in=%s out=%s" % (t, [(p["name"], p["type_id"], p["value"]) for p in r["input_pins"]], [(p["name"], p["type_id"]) for p in r["output_pins"]]))
            T.call(T.BT, "delete_node", {"node": r["node"]})
        except Exception as e:
            L.append("pins %s err %s" % (t, str(e)[:300]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
