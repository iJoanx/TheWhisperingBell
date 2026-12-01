import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump785.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
WBR = T.ref(MM + ".WB_MainMenu")
BASE = MM + ".WB_MainMenu:WidgetTree."
try:
    L.append("before:\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MM, "RevealMenu")}))
    w = unreal.load_object(None, BASE + "ScaleBoxLogo")
    L.append("logo vis=%s opacity=%s" % (w.get_editor_property("visibility"), w.get_editor_property("render_opacity")))
    T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WBR, "widget": T.ref(BASE + "ScaleBoxLogo"), "bIsVariable": True})
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WBR})
    g = unreal.load_object(None, T.graph(MM, "RevealMenu")["refPath"])
    for n in BT_.find_nodes(g):
        if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT_.delete_node(n)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MM, "RevealMenu"), "code": """(fn RevealMenu ()
  (Widget|SetVisibility (Variables|WB_MainMenu|GetScaleBoxLogo) "SelfHitTestInvisible"))"""})
    T.call(T.BT, "compile_blueprint", {"blueprint": WBR})
    L.append("status %s" % unreal.load_asset(MM).get_editor_property("status"))
    L.append("after:\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MM, "RevealMenu")}))
    g = unreal.load_object(None, T.graph(MM, "RevealMenu")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        L.append("%s %s" % (ni.type_id, [(p.name, p.value, len(p.connected_pins)) for p in ni.input_pins]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
