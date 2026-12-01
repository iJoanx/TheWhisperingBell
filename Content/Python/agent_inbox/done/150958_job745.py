import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump745.txt"
L = []
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
try:
    gr = T.graph("/Game/Menus/WB_Options", "EventGraph")
    for flt in ("SaveGame", "CastToSG_TWB", "DitherIndex", "GetLength", "Delay", "SetVisibility", "WB_MainMenu", "Percent", "Modulo"):
        r = T.call(T.BT, "find_node_types", {"graph": gr, "type_id_filter": flt, "context_pins": []})
        L.append("types %s: %s" % (flt, json.dumps(r)[:1500]))
    try:
        L.append("describe: " + str(unreal.ToolsetRegistry.describe_tool(T.BT, "add_variable"))[:3000])
    except Exception as e:
        L.append("describe err %s" % e)
    for n in dir(unreal.ToolsetRegistry):
        if not n.startswith("_"):
            L.append("TR." + n)
    mg = T.graph("/Game/Menus/WB_MainMenu", "EventGraph")
    nodes = T.call(T.BT, "find_nodes", {"graph": mg})
    L.append("MM nodes: " + json.dumps(nodes)[:6000])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
