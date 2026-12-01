import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump728.txt"
L = []
try:
    g = T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "ApplySewerView")
    for flt in ("DataLayer", "Data Layer"):
        r = T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": flt, "context_pins": []})
        L.append("== %s" % flt)
        for x in (r or []):
            L.append("  " + (json.dumps(x) if not isinstance(x, str) else x)[:300])
    for tid in ("DataLayers|SetDataLayerInstanceRuntimeState", "DataLayers|GetDataLayerInstanceFromAsset", "DataLayers|GetDataLayerManager"):
        try:
            r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": tid})
            L.append("pins %s: %s" % (tid, json.dumps(r)[:1500]))
        except Exception as e:
            L.append("pins %s: %s" % (tid, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
