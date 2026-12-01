import unreal
import twbt2 as T
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump791.txt"
L = []
try:
    g = unreal.load_object(None, T.graph("/Game/Menus/WB_MainMenu", "OpenSettings")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if "Break" in ni.type_id or ni.type_id.endswith("Subtract") or "-" in ni.type_id or "Operator" in ni.type_id:
            L.append("%s %s outs=%s" % (n.get_name(), ni.type_id, [(p.name, [c.node.get_name() for c in p.connected_pins]) for p in ni.output_pins]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
