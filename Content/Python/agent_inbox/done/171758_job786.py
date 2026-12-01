import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump786.txt"
L = []
try:
    d = T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": T.ref("/Game/Menus/WB_MainMenu.WB_MainMenu")})
    L.append(d["description"])
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Menus/WB_MainMenu", "EventGraph")}))
    # who creates the main menu?
    for p in ("/Game/Maps/Menus", "/Game/Menus"):
        L.append("%s: %s" % (p, unreal.EditorAssetLibrary.list_assets(p, True, False)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
