import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump795.txt"
L = []
LD = "/Game/Menus/WB_Loading"
try:
    r = T.ref(LD + ".WB_Loading")
    L.append("vars %s" % T.call(T.BT, "list_variables", {"blueprint": r}))
    L.append("graphs %s" % T.call(T.BT, "list_graphs", {"blueprint": r}))
    g = T.graph(LD, "EventGraph")
    L.append("types: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "Elapsed", "context_pins": []}))
    L.append("types bar: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "WB_Loading", "context_pins": []}))
    L.append(T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": r})["description"][:1500])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
