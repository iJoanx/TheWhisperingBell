import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump765.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
try:
    g = T.graph(MM, "EventGraph")
    for f in ("FromName", "Button_", "ScaleBox", "MenuVerticalBox", "Variables|WB_MainMenu"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:40]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
