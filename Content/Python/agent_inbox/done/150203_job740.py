import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump740.txt"
HOPE = "/Game/ThirdPerson/Blueprints/CBP_PC_Hope"
L = []
try:
    gr = T.graph(HOPE, "Get Teleport Trace")
    for flt in ("Distance(Vector)", "Utilities|Operators|", "SelectFloat", "Math|Float|Select", "Utilities|Select", "GetPlayerCameraManager", "Transformation|GetActorLocation", "Math|Float|", "Utilities|Operators|Select"):
        r = T.call(T.BT, "find_node_types", {"graph": gr, "type_id_filter": flt, "context_pins": []})
        L.append("types %s: %s" % (flt, [x for x in r][:40]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
