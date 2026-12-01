import unreal
import twbt2 as T
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump839.txt"
L = []
try:
    GM = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(GM, "EventGraph")}))
    g = unreal.load_object(None, T.graph(GM, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if "MouseCursor" in ni.type_id:
            L.append("cursor node pins: %s" % [(p.name, p.value, len(p.connected_pins)) for p in ni.input_pins])
    d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Menus/WB_Pause", "EventGraph")})
    L.append(d[d.find("EventConstruct") - 10:][:1800])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
