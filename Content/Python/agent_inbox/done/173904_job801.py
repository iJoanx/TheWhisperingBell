import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump801.txt"
L = []
GM = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
try:
    B._BlueprintCache._graph_node_types.clear(); B._BlueprintCache._macros.clear()
    g = T.graph(GM, "EventGraph")
    types = T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "SetInputMode", "context_pins": []})
    L.append("types %s" % types)
    gm_only = [t for t in types if "GameOnly" in t][0]
    code = """(event EventBeginPlay
  (bind pc (Game|GetPlayerController 0))
  (%s pc false)
  (|SetbShowMouseCursor false pc)
  (bind ld (UserInterface|CreateWidget "/Game/Menus/WB_Loading.WB_Loading_C"))
  (UserInterface|Viewport|AddtoViewport ld 100)
  (Utilities|FlowControl|Delay 0.5)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|LoadDither _opt)
  (Class|WBOptions|ApplyAll _opt))""" % gm_only
    for n in BT_.find_nodes(unreal.load_object(None, g["refPath"])):
        if n.get_class().get_name() not in ("K2Node_Event",):
            BT_.delete_node(n)
    try:
        T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code})
    except Exception as e:
        L.append("first try failed: %s" % str(e)[:400])
        for n in BT_.find_nodes(unreal.load_object(None, g["refPath"])):
            if n.get_class().get_name() not in ("K2Node_Event",):
                BT_.delete_node(n)
        cur = [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "ShowMouseCursor", "context_pins": []})]
        L.append("cursor types %s" % cur)
        setc = [t for t in cur if t.endswith("SetbShowMouseCursor") or t.endswith("SetShowMouseCursor")]
        code2 = code.replace("(|SetbShowMouseCursor false pc)", "(%s false pc)" % setc[0] if setc else "")
        T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code2})
    T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(GM + ".BP_ThirdPersonGameMode")})
    L.append("status %s" % unreal.load_asset(GM).get_editor_property("status"))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": g}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
