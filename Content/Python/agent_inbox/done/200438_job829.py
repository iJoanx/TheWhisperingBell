import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump829.txt"
L = []
try:
    for p in ("/Game/Input/IMC_Default", "/Game/Input/IMC_MouseLook", "/Game/ThirdPerson/Input/IMC_Default"):
        imc = unreal.load_asset(p)
        for prop in ("default_key_mappings", "mappings"):
            try:
                v = imc.get_editor_property(prop)
                if hasattr(v, "get_editor_property"):
                    v = v.get_editor_property("mappings")
                L.append("%s.%s: %s" % (p, prop, ["%s=%s" % (m.get_editor_property("action").get_name() if m.get_editor_property("action") else None, m.get_editor_property("key").get_editor_property("key_name")) for m in v]))
            except Exception as e:
                L.append("%s.%s err %s" % (p, prop, str(e)[:120]))
    L.append(T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": T.ref("/Game/Menus/WB_Pause.WB_Pause")})["description"])
    pc = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
    g = unreal.load_object(None, T.graph(pc, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if n.get_class().get_name() in ("K2Node_Event", "K2Node_InputKey", "K2Node_EnhancedInputAction"):
            outs = [(p.name, len(p.connected_pins)) for p in ni.output_pins if p.type_id == "Exec"]
            L.append("PC event %s [%s] %s" % (n.get_name(), ni.type_id, outs))
    # which IMC does the PC add?
    d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(pc, "EventGraph")})
    i = d.find("AddMappingContext")
    L.append("IMC add: %s" % d[max(0, i - 300):i + 300])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
