import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump756.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    try:
        T.call(T.BT, "create_node", {})
    except Exception as e:
        L.append("create_node schema: %s" % str(e)[:2500])
    g = T.graph(WO, "ApplyDither") if "ApplyDither" in str(T.call(T.BT, "list_graphs", {"blueprint": T.ref(WO + ".WB_Options")})) else T.graph(WO, "EventGraph")
    for t in ("Utilities|Struct|BreakPostProcessSettings", "Class|PostProcessVolume|SetSettings", "Class|PostProcessVolume|GetSettings"):
        try:
            r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t})
            outs = [p["name"] for p in r["output_pins"]]
            ins = [p["name"] + ":" + p["type_id"] for p in r["input_pins"]]
            L.append("%s outs(%d) idxWB=%s ins=%s first=%s" % (t, len(outs), outs.index("WeightedBlendables") if "WeightedBlendables" in outs else None, ins[:5], outs[:4]))
            T.call(T.BT, "delete_node", {"node": r["node"]})
        except Exception as e:
            L.append("%s err %s" % (t, str(e)[:500]))
    # leftover probe node from job751
    for n in T.call(T.BT, "find_nodes", {"graph": T.graph(WO, "EventGraph"), "title": ""}):
        if n["refPath"].endswith("K2Node_CallFunction_96"):
            T.call(T.BT, "delete_node", {"node": n})
            L.append("deleted probe node 96")
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
