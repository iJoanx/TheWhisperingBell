import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump751.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    g = T.graph(WO, "EventGraph")
    L.append("types: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "GetSettings", "context_pins": []}))
    for t in ("Settings|GetSettings",):
        try:
            L.append("pins %s: %s" % (t, json.dumps(T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t}))[:2000]))
        except Exception as e:
            L.append("pins err %s" % str(e)[:1500])
    for n in T.call(T.BT, "find_nodes", {"graph": g, "title": "Get Settings"}):
        node = unreal.load_object(None, n["refPath"])
        L.append("node %s %s" % (n["refPath"], node.get_class().get_name()))
        try:
            L.append("  fn: %s" % node.get_editor_property("function_reference"))
        except Exception as e:
            L.append("  %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
