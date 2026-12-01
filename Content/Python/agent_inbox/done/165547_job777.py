import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump777.txt"
L = []
try:
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Menus/WB_Pause", "EventGraph")}))
    g = unreal.load_object(None, T.graph("/Game/Menus/WB_Options", "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if "SetVisibility" in ni.type_id:
            L.append("SetVisibility pins: %s" % [(p.name, p.value) for p in ni.input_pins])
    gg = T.graph("/Game/Menus/WB_Options", "EventGraph")
    for f in ("Slider|SetValue", "Float|Round", "SetValue"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": gg, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:12]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
