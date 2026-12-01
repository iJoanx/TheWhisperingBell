import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump764.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
GM = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
try:
    bp = unreal.load_asset("/Game/Menus/WB_Options")
    T.call(T.BT, "compile_blueprint", {"blueprint": T.ref("/Game/Menus/WB_Options.WB_Options")})
    L.append("WB_Options status after compile: %s" % bp.get_editor_property("status"))
    for path, gname in ((MM, "EventGraph"), (GM, "EventGraph")):
        g = T.graph(path, gname)
        for f in ("WBOptions", "GetWidgetfromName", "AnyKey"):
            L.append("%s types %s: %s" % (path.split("/")[-1], f, T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []})[:30]))
    L.append("GM dsl:\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph(GM, "EventGraph")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
