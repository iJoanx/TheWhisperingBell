import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump746.txt"
L = []
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
try:
    sch = unreal.ToolsetRegistry.get_toolset_json_schema(T.BT)
    s = str(sch)
    i = s.find('"add_variable"')
    L.append("add_variable schema: " + s[i:i + 2500])
    L.append("SG vars: %s" % T.call(T.BT, "list_variables", {"blueprint": bpref("/Game/Menus/SG_TWBSettings")}))
    L.append("SG class: %s" % unreal.load_object(None, "/Game/Menus/SG_TWBSettings.SG_TWBSettings_C"))
    gr = T.graph("/Game/Menus/WB_Options", "EventGraph")
    for flt in ("SG_TWBSettings", "FlowControl|Delay", "Array|Length", "Variables|Default|"):
        r = T.call(T.BT, "find_node_types", {"graph": gr, "type_id_filter": flt, "context_pins": []})
        L.append("types %s: %s" % (flt, json.dumps(r)[:1500]))
    mg = T.graph("/Game/Menus/WB_MainMenu", "EventGraph")
    nodes = T.call(T.BT, "find_nodes", {"graph": mg, "title": ""})
    L.append("MM nodes: " + json.dumps(nodes)[:8000])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
